/* The XY2-100 controller's core, protocol v2 (../../PROTOCOL.md): portable C99 with no Pico SDK calls, so the same
 * file runs on the RP2350 and in the host tests (../test/).
 *
 * What is here: the packet layer (COBS, CRC-32), the commands and their NAKs, the limits block, the list checks at
 * LIST_END (refuse, never clamp), the list executor (one 10 us frame at a time: position, gate cells and power in the
 * same frame), the correction table, the XY2-100 encoding and the 20-cell word packing for the PIO.
 *
 * What is not here: pins, PIO, DMA, USB, flash and timers. The platform (../pico/) samples the inputs, calls these
 * functions, and implements the xy2_plat_* hooks at the bottom.
 *
 * Threading on the RP2350: core 0 calls xy2_handle_frame() and xy2_poll(); core 1 calls xy2_next_frame(). Core 0
 * asks core 1 to start, stop or move through the req_* fields (single-word writes, read once a frame by core 1);
 * core 1 owns the executor and writes the status fields. A list is never written while it runs: LIST_BEGIN for the
 * running list gets NAK BUSY until core 1 has ended it.
 *
 * The reference for every rule here is ftctl/hw/xy2.py (check_list, render, CorrectionTable, pack_cells); the host
 * tests compare the two record by record and frame by frame.
 */
#ifndef XY2_CORE_H
#define XY2_CORE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define XY2_PROTO 2
#define XY2_FW_VERSION 0x00020007u /* 2.0.7: FIRST_MARK also refuses a gate window that opens before the list's first
                                    * JUMP_ABS or MOVE_ABS has ended its motion (the mirrors are then still coming
                                    * from wherever the list found them), and a limits block's latest laser-off
                                    * delay has a ceiling (XY2_OFF_DELAY_CEIL) */
#define XY2_HEAD_NONE 0xFFFFFFFFu  /* STATUS's head_bad_raw when no frame has failed (a frame has 20 bits) */
#define XY2_MAX_PAYLOAD 1024
#define XY2_REC_SIZE 12
#define XY2_MAX_RECORDS 16384 /* per list: 192 KiB each, two lists */
#define XY2_LIMITS_SIZE 128
#define XY2_LIMITS_MAGIC 0x4D4C5958u /* "XYLM" */
#define XY2_LIMITS_VERSION 1
#define XY2_MAX_BEDS 4
#define XY2_CORR_MAX_N 65
#define XY2_CELLS 20         /* 0.5 us cells a frame (the 2 MHz bit clock) */
#define XY2_PACKED_WORDS 5   /* 20 cells x 8 bits for the PIO */
#define XY2_ON_DELAY_FLOOR (-2500) /* the most negative laser-on delay any block may allow: 125 frames */
#define XY2_ON_DELAY_CEIL 2500     /* the most positive */
/* The latest laser-off delay any block may allow (on_delay_max + off_minus_on_max): 250 frames. It must stay within
 * XY2_RING - XY2_AHEAD frames, so that a run's laser-off edge is inside the executor's ring before the next run's is
 * placed (place_edge in xy2_core.c). */
#define XY2_OFF_DELAY_CEIL 5000
#define XY2_STATUS_SHIFT_MAX 4      /* a 16-bit status word in the 20-bit STATUS frame */
#define XY2_BOARD_GATE_CEIL 100000u /* the longest board_gate_max any block may give, ticks: 1 s */
#define XY2_STALL_MAX 256          /* records in a row that take no frames (rule STALL) */
/* The executor's frame ring and its budgets (see xy2_next_frame). */
#define XY2_RING 512         /* frames; a power of two */
#define XY2_AHEAD 256        /* frames generated ahead of the one sent, once running */
#define XY2_GEN_RUN 3        /* frames generated per call while running (one is sent) */
#define XY2_GEN_PREFILL 12   /* per call before the list's first frame (idle frames go out meanwhile) */
#define XY2_RECS_PER_CALL 24 /* records read per call */
#define XY2_FAR 8            /* gate edges beyond the ring (a checked list has one at a time: place_edge) */
/* the largest framed packet: header 5 + payload + CRC 4, COBS overhead, and the 0x00 */
#define XY2_MAX_BODY (5 + XY2_MAX_PAYLOAD + 4)
#define XY2_MAX_FRAME (XY2_MAX_BODY + XY2_MAX_BODY / 254 + 2)

/* commands (host -> controller) */
enum {
    XY2_PING = 0x01, XY2_CONFIG = 0x02,
    XY2_LIST_BEGIN = 0x10, XY2_LIST_DATA = 0x11, XY2_LIST_END = 0x12, XY2_EXECUTE = 0x13, XY2_STOP = 0x14,
    XY2_GOTO = 0x15, XY2_ARM = 0x16, XY2_DISARM = 0x17, XY2_RESET_FAULT = 0x18, XY2_STATUS = 0x19,
    XY2_CORR_BEGIN = 0x1A, XY2_CORR_DATA = 0x1B, XY2_CORR_END = 0x1C,
    XY2_LIMITS_READ = 0x1D, XY2_LIMITS_WRITE = 0x1E, XY2_REPORT = 0x1F,
};
/* replies */
enum { XY2_R_ACK = 0x80, XY2_R_NAK = 0x81, XY2_R_PONG = 0x82, XY2_R_STATUS = 0x83, XY2_R_LIMITS = 0x84,
       XY2_R_REPORT = 0x85 };
/* NAK codes */
enum {
    XY2_NAK_BAD_ARG = 1, XY2_NAK_LIST_CRC, XY2_NAK_LIST_INVALID, XY2_NAK_NOT_ARMED, XY2_NAK_BUSY, XY2_NAK_INTERLOCK,
    XY2_NAK_FAULT, XY2_NAK_CORR_CRC, XY2_NAK_TOO_LONG, XY2_NAK_LIMIT, XY2_NAK_ARMED, XY2_NAK_SERVICE, XY2_NAK_PERMIT,
    XY2_NAK_HEAD, XY2_NAK_LIMITS, XY2_NAK_HW,
};
/* LIMIT rules (PROTOCOL.md section 3.2) */
enum {
    XY2_RULE_OP = 1, XY2_RULE_NO_END, XY2_RULE_BOX, XY2_RULE_NO_SPEED, XY2_RULE_SPEED_FLOOR, XY2_RULE_MARK_SHORT,
    XY2_RULE_RUN_SLOW, XY2_RULE_POWER, XY2_RULE_ON_DELAY, XY2_RULE_OFF_DELAY, XY2_RULE_POLY_DELAY,
    XY2_RULE_MARK_DELAY, XY2_RULE_GATE_LONG, XY2_RULE_CORR, XY2_RULE_BED, XY2_RULE_ARG, XY2_RULE_STALL,
    XY2_RULE_GATE_BOARD, XY2_RULE_FIRST_MARK,
};
/* faults */
enum {
    XY2_F_NONE = 0, XY2_F_HOST_TIMEOUT, XY2_F_INTERLOCK, XY2_F_UNDERRUN, XY2_F_WATCHDOG_RESET, XY2_F_HEAD_STATUS,
    XY2_F_LIST_ERROR, XY2_F_STOPPED, XY2_F_PERMIT, XY2_F_HW,
};
/* STATUS flags */
enum {
    XY2_FL_BUSY = 1u << 0, XY2_FL_ARMED = 1u << 1, XY2_FL_LIST1 = 1u << 2, XY2_FL_LIST2 = 1u << 3,
    XY2_FL_FAULT = 1u << 4, XY2_FL_SAFETY_OK = 1u << 5, XY2_FL_GATE_EN = 1u << 6, XY2_FL_CORR = 1u << 7,
    XY2_FL_HEAD_OK = 1u << 8, XY2_FL_PERMIT = 1u << 9, XY2_FL_HOST_OK = 1u << 10, XY2_FL_O2_OK = 1u << 11,
    XY2_FL_VALVE_OPEN = 1u << 12, XY2_FL_SERVICE = 1u << 13, XY2_FL_LASER_PG = 1u << 14, XY2_FL_HW_ARM = 1u << 15,
    XY2_FL_LIMITS_VALID = 1u << 16,
};
/* list ops */
enum {
    XY2_OP_JUMP_ABS = 1, XY2_OP_MARK_ABS, XY2_OP_MOVE_ABS, XY2_OP_JUMP_SPEED, XY2_OP_MARK_SPEED, XY2_OP_SCANNER_DELAYS,
    XY2_OP_LASER_DELAYS, XY2_OP_POWER, XY2_OP_DIGITAL_OUT, XY2_OP_WAIT, XY2_OP_NOP, XY2_OP_END, XY2_OP_MARK_RAMP,
};
/* permit_drop bits */
enum { XY2_PD_O2 = 1u << 0, XY2_PD_VALVE = 1u << 1, XY2_PD_HOST = 1u << 2, XY2_PD_LATCH = 1u << 3 };
/* REPORT end */
enum { XY2_END_RUNNING = 0, XY2_END_END = 1, XY2_END_STOP = 2, XY2_END_FAULT = 3 };

/* One list record, as on the wire (little-endian; the RP2350 and x86 are little-endian too). */
typedef struct {
    uint8_t op, flags;
    uint16_t rsv;
    int32_t a, b;
} xy2_rec_t;

typedef struct {
    int16_t x_min, x_max, y_min, y_max;
    uint32_t gate_on_max; /* ticks */
    char name[8];
} xy2_bed_t;

/* The 128-byte limits block (PROTOCOL.md section 2.2), decoded. */
typedef struct {
    uint32_t writes;
    uint16_t power_max, mark_len_min;
    uint32_t speed_floor;
    int16_t on_delay_min, off_minus_on_max;
    uint16_t poly_delay_max, mark_delay_max, corr_max;
    int16_t on_delay_max;
    uint32_t status_mask_min;
    uint8_t status_shift; /* where the status word's bit 0 sits in the 20-bit STATUS frame: 1 as documented */
    uint32_t board_gate_max; /* the installed board's own gate-on time limit as measured, ticks: beds must be below */
    uint8_t n_beds;
    xy2_bed_t bed[XY2_MAX_BEDS];
    uint32_t crc; /* the limits hash */
} xy2_limits_t;

/* The board's inputs, sampled by the platform (true = the signal's "OK" sense, already decoded from the pins). */
typedef struct {
    bool safety_ok;  /* IN3, GP27 low */
    bool permit;     /* GP0: the permit latch (read only: the RP2350 has no output into it) */
    bool host_ok;    /* GP20: permit P2 */
    bool o2_ok;      /* IN1, GP22 low */
    bool valve_open; /* IN2, GP26 low */
    bool service;    /* GP1 low: JP1 fitted */
    bool laser_pg;   /* GP12: the LASER side is powered */
    bool hw_arm;     /* GP14: SYNC_OK AND HB_OK from the board's one-shots */
    uint32_t head_status; /* the last 20-bit STATUS frame (core 1 reads it from the PIO) */
} xy2_inputs_t;

/* One 10 us frame, as core 1 hands it to the platform. */
typedef struct {
    int16_t x, y;     /* commanded, before correction */
    uint16_t xw, yw;  /* the 16-bit words on the wire: corrected, mounted, encoded */
    uint32_t gate;    /* bit c: the gate in cell c (0.5 us each, c = 0..19) */
    uint16_t power;   /* DAC code */
    uint8_t marker;   /* AUX1, the layer marker */
    uint8_t in_list;  /* 1 while a list's frame (not idle, not prefill) */
} xy2_frame_t;

typedef struct {
    uint8_t list;
    uint32_t list_crc;
    uint8_t bed, end;
    uint16_t fault;
    uint32_t ticks, gate_frames, gate_cells, gate_longest;
    uint16_t power_max, underruns;
    uint8_t permit_drop;
    uint32_t records, limits_hash;
} xy2_report_t;

typedef struct {
    uint16_t host_timeout_ms;
    uint8_t offset_binary, swap_xy, flip_x, flip_y;
    uint32_t status_mask;
    uint8_t parity_data_only, bed;
} xy2_config_t;

/* Exact integer interpolation p0 + floor((2 d j + n) / 2n), j = 1..n, one step a frame (no division per frame). */
typedef struct {
    int32_t q;        /* the offset so far */
    int64_t r, rs, n2;
    int32_t qs;
} xy2_dda_t;

/* One frame in the executor's ring: what the generator made, and the gate edges (+1 a window opens, -1 it closes)
 * that fall in its cells. */
typedef struct {
    int16_t x, y;
    uint16_t power;
    uint8_t marker;
    uint8_t pad;
    uint16_t rec;     /* the record that made it (STATUS pos) */
    int8_t dg[XY2_CELLS];
} xy2_slot_t;

enum { XY2_EX_IDLE = 0, XY2_EX_PREFILL, XY2_EX_RUN };

/* The executor's state (core 1 only). */
typedef struct {
    uint8_t state;
    const xy2_rec_t *recs;
    uint32_t n, k;             /* records, next record to read */
    int64_t gen_t, out_t;      /* the next frame to generate, and to send (list ticks) */
    uint32_t need;             /* frames the generator must lead by before a frame may go (negative on-delays) */
    bool gen_done;
    uint32_t clear_i;          /* prefill: ring slots cleared */
    /* the generator */
    int32_t px, py;            /* where the last whole move ended */
    uint32_t seg_left, hold_after; /* frames left in the move or hold; hold frames after the move */
    bool seg_move, seg_ramp;
    int32_t sx0, sy0, sp0;
    xy2_dda_t ddx, ddy, ddp;
    uint16_t cur_rec;
    int32_t jump_v, mark_v;
    uint32_t jump_delay, mark_delay, poly_delay;
    int32_t on_d, off_d;
    uint16_t power, ramp_end;
    uint8_t marker;
    bool in_run;
    int64_t run_on_h;          /* the open run's window opens here (cells; its +1 is clipped at 0) */
    int64_t far_h[XY2_FAR];
    int8_t far_d[XY2_FAR];
    uint8_t far_n;
    /* the output */
    int32_t gcount;            /* windows open at the start of the next frame sent */
    uint32_t stretch;          /* the current gate-on stretch, cells */
    xy2_slot_t ring[XY2_RING];
} xy2_exec_t;

typedef struct xy2 {
    xy2_config_t cfg;
    xy2_limits_t lim;
    uint8_t lim_raw[XY2_LIMITS_SIZE];
    bool lim_valid;            /* a good block from flash */
    uint32_t flash_writes;     /* the stored block's count (0 without one) */
    /* lists */
    xy2_rec_t list[2][XY2_MAX_RECORDS];
    uint32_t list_n[2], list_crc[2];
    uint8_t list_bed[2];
    volatile bool list_valid[2];
    bool building[2];
    uint32_t build_n[2], build_got[2];
    /* correction */
    int16_t corr[XY2_CORR_MAX_N * XY2_CORR_MAX_N][2];
    uint16_t corr_n, corr_step, corr_shift;
    volatile bool corr_enabled;
    bool corr_loaded, corr_building;
    uint16_t corr_build_n, corr_build_step;
    uint32_t corr_crc;
    /* state */
    volatile bool armed;
    volatile uint16_t fault;
    volatile uint8_t run_list;       /* busy: the list running (0 idle); set by core 0, cleared by core 1 */
    volatile uint8_t req_execute;    /* core 0 -> core 1: start this list */
    volatile uint16_t req_stop;      /* core 0 -> core 1: stop with this fault (0 none) */
    volatile bool req_goto;
    volatile int16_t goto_x, goto_y;
    xy2_exec_t ex;
    /* status written by core 1 */
    volatile int16_t x, y;           /* the last frame's commanded position */
    volatile uint32_t frames, ticks, pos;
    volatile uint16_t underruns;
    volatile uint32_t head_raw;
    volatile uint32_t head_frames;     /* STATUS frames read from the head (xy2_head_rx; wraps) */
    volatile uint32_t head_bad_frames; /* ... and the ones that failed the head check (wraps) */
    volatile uint32_t head_bad_raw;    /* the last frame that failed it (XY2_HEAD_NONE: none since the start) */
    uint16_t rx_errors;
    volatile uint8_t permit_drop;
    xy2_report_t rep;
    /* host watchdog */
    uint32_t last_rx_ms;
    bool have_rx;
    /* identity */
    uint32_t fw_version, build_id, boot_ms;
    xy2_inputs_t in;                 /* the last inputs seen by xy2_poll */
} xy2_t;

/* ---- setup ---- */
/* flash_block: the 128 bytes stored in flash (NULL or invalid: the built-in defaults, ARM refused).
 * defaults: the built-in block (limits_default.h); watchdog_reset: the chip came back from a watchdog reset. */
void xy2_init(xy2_t *c, const uint8_t *flash_block, const uint8_t *defaults, bool watchdog_reset, uint32_t build_id,
              uint32_t now_ms);

/* ---- core 0 ---- */
/* One received frame (COBS bytes without the 0x00). Writes the framed reply (COBS + 0x00) into out and returns its
 * length, or 0 if the packet was dropped (bad COBS, length, CRC or type: rx_errors counts it). cap >= XY2_MAX_FRAME. */
size_t xy2_handle_frame(xy2_t *c, const uint8_t *frame, size_t n, uint8_t *out, size_t cap, uint32_t now_ms,
                        const xy2_inputs_t *in);
/* Every millisecond or so: the host watchdog, SAFETY_OK, the permit latch, the hardware chain and the head status
 * while armed or busy. Any of them stops the list and latches its fault. */
void xy2_poll(xy2_t *c, uint32_t now_ms, const xy2_inputs_t *in);
/* Stop the list (if any), drop the gate, invalidate both lists, disarm, latch the fault (the first one stays). */
void xy2_abort(xy2_t *c, uint16_t fault);

/* ---- core 1 ---- */
/* The next frame. Idle or stopped: hold position, gate 0, power 0. */
void xy2_next_frame(xy2_t *c, xy2_frame_t *f);
/* One STATUS frame from the head, as the platform read it (every frame, not only the one the 1 ms poll looks at):
 * kept as the frame in hand, counted, and counted again if it fails the check the poll makes (the fixed bits and
 * the masks). The poll sees one frame in about a hundred, so these counts are what says how often a frame fails.
 * Core 1 only. */
void xy2_head_rx(xy2_t *c, uint32_t raw);
/* An underrun the platform saw: its frame stream ran dry and the PIO stalled. Ends a running list with fault
 * UNDERRUN; gap_in_list says the gap fell between two of a list's frames, which also faults a list the generator had
 * already finished (its report then says UNDERRUN, not END). Core 1 only. */
void xy2_underrun(xy2_t *c, bool gap_in_list);

/* ---- pure helpers (also used by the tests) ---- */
uint32_t xy2_crc32(const uint8_t *p, size_t n);
size_t xy2_cobs_encode(const uint8_t *in, size_t n, uint8_t *out);           /* out: n + n/254 + 1 bytes */
long xy2_cobs_decode(const uint8_t *in, size_t n, uint8_t *out, size_t cap); /* -1 on a bad block */
bool xy2_limits_decode(const uint8_t raw[XY2_LIMITS_SIZE], xy2_limits_t *l); /* false if not well formed */
/* Does this STATUS frame carry a head's status word (its fixed bits, its two bytes the same)? */
bool xy2_head_frame_ok(uint32_t raw, uint8_t shift);
/* The LIST_END walk: 0 if the list passes, else the rule; *index = the record. */
int xy2_check_list(const xy2_rec_t *r, uint32_t n, const xy2_limits_t *l, uint8_t bed, uint32_t *index);
/* ticks for a move of squared length L2 at v (bits a tick, Q16.16): ceil(sqrt(L2) / (v / 65536) - 1e-9) in double */
uint64_t xy2_move_ticks(uint64_t L2, int32_t v);
/* The 20 bits of one channel's frame, in the order sent (bit 19 first): 0, 0, 1, D15..D0, even parity. */
uint32_t xy2_frame_bits(uint16_t word, bool parity_data_only);
/* 20 cells x 8 bits (bit 0 SYNC, 1 X, 2 Y, 3 Z, 4 unused (GP7 is STATUS, an input), 5 GATE) for the PIO, cell 0 in the
 * low byte of words[0]. */
void xy2_pack(const xy2_frame_t *f, bool parity_data_only, uint32_t words[XY2_PACKED_WORDS]);
/* Correction, mounting and encoding of one commanded point. */
void xy2_output_words(const xy2_t *c, int16_t x, int16_t y, uint16_t *xw, uint16_t *yw);
/* The corrected point alone (bits, clamped to the field), for the tests. */
void xy2_correct(const xy2_t *c, int32_t x, int32_t y, int32_t *xc, int32_t *yc);

/* Set by the platform: its input poll, which a long LIST_END walk calls every 256 records (NULL in the host tests). */
extern void (*xy2_yield_fn)(void);
/* A fault found on core 1, for core 0's next poll to latch (the generator fell behind, the PIO stalled). */
extern volatile uint16_t xy2_core1_fault;

/* ---- platform hooks ---- */
/* Erase the limits sector, program the 128 bytes, read them back; true if they match. Called only while disarmed and
 * idle (the platform may pause core 1's frames for the erase). */
bool xy2_plat_flash_write_limits(const uint8_t block[XY2_LIMITS_SIZE]);
/* allow = false: force GP8 (GATE_REQ) low now, in hardware, ahead of the frames already queued for the PIO (its
 * output override). allow = true: give GP8 back to the PIO. The core calls it with false on every stop, fault and
 * DISARM, and at init, and with true only when EXECUTE is accepted (armed, no fault, every permit up). */
void xy2_plat_gate_allow(bool allow);

#ifdef __cplusplus
}
#endif
#endif
