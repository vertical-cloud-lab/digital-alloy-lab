/* The audit's own platform for the scan controller's firmware core, and a timed model of the board's gate chain.
 *
 * What is real here: PR 556's firmware core (control/xy2-100/firmware/core/xy2_core.c at 6b4855a), compiled for the
 * host and called exactly as firmware/pico/main.c calls it: xy2_next_frame() once per 10 us frame on "core 1",
 * xy2_poll() once per millisecond on "core 0", xy2_handle_frame() for each USB packet.
 *
 * What is modeled here, written from the board's spec (control/scan-controller/design/spec.md sections 3 and 3a,
 * as on PR 653 at 43c39a4) and not from the repository's own test rig:
 *   U10  SYNC one-shot (about 30 us)        SYNC_OK
 *   U12  heartbeat one-shot (about 5 ms)    HB_OK
 *   U11  ARM = SYNC_OK AND HB_OK            read back on GP14
 *   U13  GATE_DRV = GATE_REQ AND ARM
 *   U50  P1 = IN1 (O2 relay) AND IN2 (sample valve coil)
 *   U51  P2 = an edge on IN4 within about 250 ms
 *   U52  P3 = the gate has been on for less than T_max (about 100 ms, or about 430 ms with JP2)
 *   U56  the permit latch: cleared the moment a permit drops, set only by a RESET edge while every permit holds
 *   U57  GATE_FINAL = GATE_DRV AND the dwell window AND the latch
 * and the platform's own parts: the 1 ms heartbeat on GP9 (fed only while core 1's frames advance), the RP2350
 * watchdog (100 ms), the pad override that forces GP8 low, and the limits sector in flash.
 *
 * Time is counted in 0.5 us cells (20 to a frame). A frame whose 20 gate cells are all alike is handled in one step;
 * a frame with a gate edge inside it is handled cell by cell. Timers that run out inside a uniform frame are seen at
 * the next frame, so the model's resolution is 10 us for the millisecond timers and 0.5 us for gate edges.
 *
 * Not modeled: the DMA's four queued blocks (0.64 ms between a frame being made and reaching the pins), the PIO's
 * sub-frame timing, USB itself, analog behavior, part tolerances other than the timer values passed in, and any
 * solder fault. The board has had its own reviews; this file exists to join the firmware, the board's logic and the
 * supervisor in one run.
 */
#include <stdlib.h>
#include <string.h>

#include "limits_default.h"
#include "xy2_core.h"

#define FRAME_CELLS 20
#define MS_CELLS 2000
#define MAX_EV 8192
#define MAX_EDGE 16384
#define MAX_SCHED 256

enum { EV_BOOT = 1, EV_WD_RESET, EV_LATCH_SET, EV_LATCH_CLEAR, EV_GATE_ON, EV_GATE_OFF, EV_INPUT, EV_FW_FAULT,
       EV_ARMED, EV_DISARMED, EV_RESET_REFUSED };
enum { IN_O2 = 1, IN_VALVE, IN_SAFETY, IN_RESET, IN_SERVICE, IN_LASER_POWER, IN_LOGIC_POWER, IN_USB, IN_HEAD,
       IN_CORE0_HANG, IN_CORE1_HANG, IN_JP2_DWELL };
enum { G_NOW = 1, G_GATE_REQ_CELLS, G_GATE_FINAL_CELLS, G_BLOCKED_CELLS, G_LONGEST, G_LAST_ON, G_RESETS,
       G_LATCH, G_LATCH_CLEARS, G_LAST_CAUSE, G_DAC, G_AOUT, G_X, G_Y, G_ARMED, G_FAULT, G_BUSY, G_HW_ARM, G_P2,
       G_GATE_FINAL, G_FRAMES, G_GATE_EDGES, G_AOUT_GATE_OFF_CELLS, G_FLASH_WRITES, G_LIM_VALID, G_PEAK_DAC_GATED,
       G_LAST_REQ_ON, G_MARKER, G_BOOTING, G_REQ_LAST_OFF };

typedef struct {
    int64_t t;
    int32_t kind, a;
} rig_event_t;

typedef struct {
    int64_t t;
    int32_t which, value;
} rig_sched_t;

typedef struct {
    /* timer values, cells */
    int64_t tw_sync, tw_hb, tw_p2, t_dwell, t_boot, t_wd;
    /* levels at the board's terminals and jumpers, and the faults that can be injected */
    int32_t in1, in2, in3, reset_btn, service, laser_power, logic_power, usb, core0_hang, core1_hang;
    uint32_t head_raw;
    /* platform and board state */
    int64_t now, boot_t, booting_until, next_tick, wd_fed;
    int64_t sync_until, hb_until, p2_until, dwell_until;
    int32_t was_powered, gate_drv_prev, latch, hb_level, gate_allow, power_zero, reset_prev, gate_final;
    int32_t armed_prev, fault_prev;
    uint32_t core1_frames, hb_last_frames;
    /* measurements */
    int64_t gate_req_cells, gate_final_cells, blocked_cells, stretch, longest, last_on, last_req_on, req_last_off;
    int64_t aout_gate_off_cells, gate_edges;
    int32_t resets, latch_clears, last_cause, dac_code, aout_code, x, y, marker, flash_writes, peak_dac_gated;
    /* queues */
    int64_t edge[MAX_EDGE];
    int32_t edge_head, edge_tail;
    rig_sched_t sched[MAX_SCHED];
    int32_t n_sched;
    rig_event_t ev[MAX_EV];
    int32_t n_ev, ev_lost;
    uint8_t flash[XY2_LIMITS_SIZE];
    xy2_t *c;
} rig_t;

static rig_t *g; /* the rig the platform hooks act on (one at a time) */

/* ---------------------------------------------------------------------------------------------- platform hooks */
void xy2_plat_gate_allow(bool allow) {
    if (!g) return;
    g->gate_allow = allow;
    g->power_zero = !allow;
}

bool xy2_plat_flash_write_limits(const uint8_t block[XY2_LIMITS_SIZE]) {
    if (!g) return false;
    memcpy(g->flash, block, XY2_LIMITS_SIZE);
    g->flash_writes++;
    return true;
}

/* ---------------------------------------------------------------------------------------------- helpers */
static void ev(rig_t *r, int kind, int a) {
    if (r->n_ev >= MAX_EV) {
        r->ev_lost++;
        return;
    }
    r->ev[r->n_ev].t = r->now;
    r->ev[r->n_ev].kind = kind;
    r->ev[r->n_ev].a = a;
    r->n_ev++;
}

static uint32_t now_ms(const rig_t *r) { return (uint32_t)((r->now - r->boot_t) / MS_CELLS); }

static xy2_inputs_t read_inputs(const rig_t *r) {
    xy2_inputs_t in;
    memset(&in, 0, sizeof in);
    in.permit = r->latch;
    in.service = r->service;
    in.laser_pg = r->laser_power;
    in.hw_arm = r->now < r->sync_until && r->now < r->hb_until;
    in.host_ok = r->now < r->p2_until;
    in.o2_ok = r->in1;
    in.valve_open = r->in2;
    in.safety_ok = r->in3;
    in.head_status = r->c->head_raw;
    return in;
}

static void boot(rig_t *r, int wd_reset) {
    g = r;
    r->boot_t = r->now;
    xy2_init(r->c, r->flash, xy2_limits_default, wd_reset != 0, 0xA0D17C7u, 0);
    xy2_yield_fn = NULL;
    r->hb_level = 0;
    r->core1_frames = r->hb_last_frames = 0;
    r->booting_until = r->now + r->t_boot;
    r->next_tick = r->booting_until;
    r->wd_fed = r->booting_until;
    r->armed_prev = 0;
    r->fault_prev = r->c->fault;
    ev(r, wd_reset ? EV_WD_RESET : EV_BOOT, r->resets);
}

/* core 0's millisecond tick, as main.c's tick(): the inputs, the poll, then the heartbeat and the watchdog, both fed
 * only if core 1's frame count moved since the last tick. */
static void tick(rig_t *r) {
    xy2_inputs_t in = read_inputs(r);
    xy2_poll(r->c, now_ms(r), &in);
    if (r->core1_frames != r->hb_last_frames) {
        r->hb_last_frames = r->core1_frames;
        r->hb_level = !r->hb_level;
        if (r->hb_level) r->hb_until = r->now + r->tw_hb; /* U12 retriggers on WD_HB's rising edge */
        r->wd_fed = r->now;
    }
    if (r->c->armed != r->armed_prev) {
        ev(r, r->c->armed ? EV_ARMED : EV_DISARMED, r->c->fault);
        r->armed_prev = r->c->armed;
    }
    if (r->c->fault != r->fault_prev) {
        ev(r, EV_FW_FAULT, r->c->fault);
        r->fault_prev = r->c->fault;
    }
}

/* The board's logic for n cells that all carry the same GATE_REQ bit. */
static void board_step(rig_t *r, int64_t t, int req_bit, int n) {
    int powered = r->logic_power;
    int sync_ok = powered && t < r->sync_until, hb_ok = powered && t < r->hb_until;
    int arm = sync_ok && hb_ok;
    int req = req_bit && r->gate_allow && powered; /* GP8 at the pad, after the override */
    int drv = req && arm;
    if (drv && !r->gate_drv_prev) r->dwell_until = t + r->t_dwell; /* U52's window opens on the rising edge */
    int window = drv && t < r->dwell_until;
    int dwell_fault = drv && !window;
    int p1 = r->in1 && r->in2, p2 = powered && t < r->p2_until;
    int ok = powered && p1 && p2 && !dwell_fault;
    if (!ok && r->latch) {
        r->latch = 0;
        r->latch_clears++;
        r->last_cause = (r->in1 ? 0 : 1) | (r->in2 ? 0 : 2) | (p2 ? 0 : 4) | (dwell_fault ? 8 : 0) | (powered ? 0 : 16);
        ev(r, EV_LATCH_CLEAR, r->last_cause);
    }
    if (r->reset_btn && !r->reset_prev) { /* U56 clocks on RESET's edge; D is PERMITS_OK */
        if (ok) {
            if (!r->latch) ev(r, EV_LATCH_SET, 0);
            r->latch = 1;
        } else {
            ev(r, EV_RESET_REFUSED, (r->in1 ? 0 : 1) | (r->in2 ? 0 : 2) | (p2 ? 0 : 4));
        }
    }
    r->reset_prev = r->reset_btn;
    int final = drv && window && r->latch && r->laser_power;
    if (req) {
        r->gate_req_cells += n;
        r->last_req_on = t + n - 1;
    } else if (r->gate_drv_prev || r->last_req_on == t - 1) {
        r->req_last_off = t;
    }
    if (final) {
        r->gate_final_cells += n;
        r->stretch += n;
        if (r->stretch > r->longest) r->longest = r->stretch;
        r->last_on = t + n - 1;
        if (r->dac_code > r->peak_dac_gated) r->peak_dac_gated = r->dac_code;
        if (!r->gate_final) {
            r->gate_edges++;
        }
    } else {
        r->stretch = 0;
        if (req) r->blocked_cells += n;
    }
    r->gate_final = final;
    r->gate_drv_prev = drv;
    /* the 0-10 V output: the clamp FET zeroes it whenever ARM is low, and it needs the laser side's supply */
    r->aout_code = (arm && r->laser_power) ? r->dac_code : 0;
    if (!final && r->aout_code) r->aout_gate_off_cells += n;
}

static void apply_input(rig_t *r, int which, int value) {
    switch (which) {
    case IN_O2: r->in1 = value; break;
    case IN_VALVE: r->in2 = value; break;
    case IN_SAFETY: r->in3 = value; break;
    case IN_RESET: r->reset_btn = value; break;
    case IN_SERVICE: r->service = value; break;
    case IN_LASER_POWER: r->laser_power = value; break;
    case IN_LOGIC_POWER: r->logic_power = value; break;
    case IN_USB: r->usb = value; break;
    case IN_HEAD: r->head_raw = (uint32_t)value & 0xFFFFFu; break;
    case IN_CORE0_HANG: r->core0_hang = value; break;
    case IN_CORE1_HANG: r->core1_hang = value; break;
    case IN_JP2_DWELL: r->t_dwell = (int64_t)value; break;
    default: return;
    }
    ev(r, EV_INPUT, which * 16777216 + (value & 0xFFFFFF));
}

/* ---------------------------------------------------------------------------------------------- the API */
rig_t *rig_new(double tw_sync_us, double tw_hb_ms, double tw_p2_ms, double t_dwell_ms, double t_boot_ms) {
    rig_t *r = calloc(1, sizeof *r);
    r->c = calloc(1, sizeof *r->c);
    r->tw_sync = (int64_t)(tw_sync_us * 2.0);
    r->tw_hb = (int64_t)(tw_hb_ms * MS_CELLS);
    r->tw_p2 = (int64_t)(tw_p2_ms * MS_CELLS);
    r->t_dwell = (int64_t)(t_dwell_ms * MS_CELLS);
    r->t_boot = (int64_t)(t_boot_ms * MS_CELLS);
    r->t_wd = 100 * MS_CELLS;
    r->head_raw = 0xFFFFFu; /* no head: the STATUS line reads all ones */
    r->usb = 1;
    r->last_on = r->last_req_on = r->req_last_off = -1;
    memset(r->flash, 0xFF, sizeof r->flash); /* an erased sector: a new board */
    return r;
}

void rig_free(rig_t *r) {
    if (g == r) g = NULL;
    free(r->c);
    free(r);
}

void rig_set(rig_t *r, int which, int value) { apply_input(r, which, value); }

int rig_schedule(rig_t *r, int64_t t, int which, int value) {
    if (r->n_sched >= MAX_SCHED) return -1;
    r->sched[r->n_sched].t = t;
    r->sched[r->n_sched].which = which;
    r->sched[r->n_sched].value = value;
    r->n_sched++;
    return 0;
}

/* Edges of the host beat on IN4 (the times the opto's LED comes on), in cells, in time order. */
int rig_beat_edges(rig_t *r, const int64_t *t, int n) {
    for (int i = 0; i < n; i++) {
        int next = (r->edge_tail + 1) % MAX_EDGE;
        if (next == r->edge_head) return -1;
        r->edge[r->edge_tail] = t[i];
        r->edge_tail = next;
    }
    return 0;
}

void rig_flash_load(rig_t *r, const uint8_t *block) { memcpy(r->flash, block, XY2_LIMITS_SIZE); }
void rig_flash_read(const rig_t *r, uint8_t *block) { memcpy(block, r->flash, XY2_LIMITS_SIZE); }

void rig_advance(rig_t *r, int64_t until) {
    g = r;
    while (r->now < until) {
        for (int i = 0; i < r->n_sched;) {
            if (r->sched[i].t <= r->now) {
                apply_input(r, r->sched[i].which, r->sched[i].value);
                r->sched[i] = r->sched[--r->n_sched];
            } else {
                i++;
            }
        }
        while (r->edge_head != r->edge_tail && r->edge[r->edge_head] <= r->now) {
            if (r->logic_power) r->p2_until = r->edge[r->edge_head] + r->tw_p2;
            r->edge_head = (r->edge_head + 1) % MAX_EDGE;
        }
        if (!r->logic_power) { /* the Pico and the logic side are off: every output is low, nothing runs */
            r->was_powered = 0;
            r->sync_until = r->hb_until = r->p2_until = 0;
            r->gate_allow = 0;
            board_step(r, r->now, 0, FRAME_CELLS);
            r->now += FRAME_CELLS;
            continue;
        }
        if (!r->was_powered) {
            r->was_powered = 1;
            boot(r, 0);
        }
        uint32_t gate = 0;
        int frame = 0;
        if (r->now >= r->booting_until) {
            if (r->now >= r->next_tick) {
                r->next_tick += MS_CELLS;
                if (!r->core0_hang) tick(r);
            }
            if (r->now - r->wd_fed > r->t_wd) { /* the RP2350 watchdog: a reset, and the chip starts again */
                r->resets++;
                boot(r, 1);
                continue;
            }
            if (!r->core1_hang) {
                xy2_frame_t f;
                xy2_next_frame(r->c, &f);
                xy2_head_rx(r->c, r->head_raw);
                r->core1_frames++;
                gate = f.gate & 0xFFFFFu;
                frame = 1;
                r->dac_code = r->power_zero ? 0 : f.power;
                r->x = f.x;
                r->y = f.y;
                r->marker = f.marker;
            } else {
                r->dac_code = 0; /* the PIO stalled: GATE_REQ low, and the DAC keeps its last word (see the note) */
            }
        }
        if (frame) r->sync_until = r->now + r->tw_sync; /* SYNC's rising edge retriggers U10 */
        if (gate == 0 || gate == 0xFFFFFu) {
            board_step(r, r->now, gate != 0, FRAME_CELLS);
        } else {
            for (int cc = 0; cc < FRAME_CELLS; cc++) board_step(r, r->now + cc, (int)(gate >> cc & 1u), 1);
        }
        r->now += FRAME_CELLS;
    }
}

/* One packet from the host (COBS bytes without the 0x00). Returns the reply's length, 0 for no reply. */
size_t rig_packet(rig_t *r, const uint8_t *frame, size_t n, uint8_t *out, size_t cap) {
    g = r;
    if (!r->logic_power || !r->was_powered || !r->usb || r->core0_hang || r->now < r->booting_until) return 0;
    xy2_inputs_t in = read_inputs(r);
    return xy2_handle_frame(r->c, frame, n, out, cap, now_ms(r), &in);
}

int64_t rig_get(const rig_t *r, int what) {
    switch (what) {
    case G_NOW: return r->now;
    case G_GATE_REQ_CELLS: return r->gate_req_cells;
    case G_GATE_FINAL_CELLS: return r->gate_final_cells;
    case G_BLOCKED_CELLS: return r->blocked_cells;
    case G_LONGEST: return r->longest;
    case G_LAST_ON: return r->last_on;
    case G_RESETS: return r->resets;
    case G_LATCH: return r->latch;
    case G_LATCH_CLEARS: return r->latch_clears;
    case G_LAST_CAUSE: return r->last_cause;
    case G_DAC: return r->dac_code;
    case G_AOUT: return r->aout_code;
    case G_X: return r->x;
    case G_Y: return r->y;
    case G_ARMED: return r->c->armed;
    case G_FAULT: return r->c->fault;
    case G_BUSY: return r->c->run_list;
    case G_HW_ARM: return r->now < r->sync_until && r->now < r->hb_until;
    case G_P2: return r->now < r->p2_until;
    case G_GATE_FINAL: return r->gate_final;
    case G_FRAMES: return r->core1_frames;
    case G_GATE_EDGES: return r->gate_edges;
    case G_AOUT_GATE_OFF_CELLS: return r->aout_gate_off_cells;
    case G_FLASH_WRITES: return r->flash_writes;
    case G_LIM_VALID: return r->c->lim_valid;
    case G_PEAK_DAC_GATED: return r->peak_dac_gated;
    case G_LAST_REQ_ON: return r->last_req_on;
    case G_MARKER: return r->marker;
    case G_BOOTING: return r->now < r->booting_until;
    case G_REQ_LAST_OFF: return r->req_last_off;
    default: return -1;
    }
}

/* Copy out and clear the event list. Returns how many were copied; *lost counts the ones that did not fit. */
int rig_events(rig_t *r, rig_event_t *out, int cap, int *lost) {
    int n = r->n_ev < cap ? r->n_ev : cap;
    memcpy(out, r->ev, (size_t)n * sizeof *out);
    if (lost) *lost = r->ev_lost;
    r->n_ev = 0;
    r->ev_lost = 0;
    return n;
}

/* The firmware's own LIST_END walk on a list, against a limits block (for the scan-program check). */
int rig_check_list(const uint8_t *recs, uint32_t n, const uint8_t *limits_raw, uint8_t bed, uint32_t *index) {
    xy2_limits_t l;
    if (!xy2_limits_decode(limits_raw, &l)) return -1;
    return xy2_check_list((const xy2_rec_t *)recs, n, &l, bed, index);
}
