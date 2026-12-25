/* The XY2-100 controller's core, protocol v2. See xy2_core.h for the map, and ../../PROTOCOL.md for the rules.
 *
 * Every rule here has a twin in ftctl/hw/xy2.py, which is the reference: check_list (the LIST_END walk), render (the
 * frames), CorrectionTable.apply and pack_cells. The host tests in ../test/ hold the two to the same answers.
 *
 * Build with -ffp-contract=off: move_ticks and the RUN_SLOW test are IEEE double expressions that must round exactly
 * as Python's do.
 */
#include "xy2_core.h"

#include <math.h>
#include <string.h>

#ifndef XY2_HOT
#define XY2_HOT /* the platform puts core 1's frame path in SRAM */
#endif

void (*xy2_yield_fn)(void); /* the platform's 1 ms poll: every 256 records of a LIST_END walk, 4 KiB of a CRC */

/* ---------------------------------------------------------------------------------------------------- bytes */
static inline uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] | p[1] << 8); }
static inline uint32_t rd32(const uint8_t *p) {
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 | (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}
static inline void wr16(uint8_t *p, uint16_t v) { p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); }
static inline void wr32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)v; p[1] = (uint8_t)(v >> 8); p[2] = (uint8_t)(v >> 16); p[3] = (uint8_t)(v >> 24);
}

/* ---------------------------------------------------------------------------------------------------- CRC-32, COBS */
static uint32_t crc_tab[256];
static bool crc_ready;

static void crc_init(void) {
    for (uint32_t i = 0; i < 256; i++) {
        uint32_t c = i;
        for (int k = 0; k < 8; k++) c = (c & 1) ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        crc_tab[i] = c;
    }
    crc_ready = true;
}

uint32_t xy2_crc32(const uint8_t *p, size_t n) {
    if (!crc_ready) crc_init();
    uint32_t c = 0xFFFFFFFFu;
    while (n--) c = crc_tab[(c ^ *p++) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

/* The same CRC over a long block (a whole list, up to 196 KB, or the correction table), 4 KiB at a time with the
 * platform's poll between, so the 1 ms tick (the inputs, the heartbeat, the watchdog) keeps running: a list's CRC at
 * about 10 cycles a byte would otherwise hold core 0 for about 13 ms, longer than the heartbeat's 5 ms one-shot. */
static uint32_t crc32_long(const uint8_t *p, size_t n) {
    if (!crc_ready) crc_init();
    uint32_t c = 0xFFFFFFFFu;
    while (n) {
        size_t k = n < 4096 ? n : 4096;
        n -= k;
        while (k--) c = crc_tab[(c ^ *p++) & 0xFF] ^ (c >> 8);
        if (n && xy2_yield_fn) xy2_yield_fn();
    }
    return c ^ 0xFFFFFFFFu;
}

size_t xy2_cobs_encode(const uint8_t *in, size_t n, uint8_t *out) {
    size_t o = 1, code_i = 0;
    uint8_t code = 1;
    for (size_t i = 0; i < n; i++) {
        if (in[i] == 0) {
            out[code_i] = code;
            code_i = o++;
            code = 1;
        } else {
            out[o++] = in[i];
            if (++code == 0xFF) {
                out[code_i] = code;
                code_i = o++;
                code = 1;
            }
        }
    }
    out[code_i] = code;
    return o;
}

long xy2_cobs_decode(const uint8_t *in, size_t n, uint8_t *out, size_t cap) {
    size_t i = 0, o = 0;
    while (i < n) {
        uint8_t code = in[i];
        if (code == 0) return -1;
        i++;
        size_t end = i + code - 1;
        if (end > n || o + (end - i) > cap) return -1;
        memcpy(out + o, in + i, end - i);
        o += end - i;
        i = end;
        if (code != 0xFF && i < n) {
            if (o >= cap) return -1;
            out[o++] = 0;
        }
    }
    return (long)o;
}

/* ---------------------------------------------------------------------------------------------------- limits */
bool xy2_limits_decode(const uint8_t raw[XY2_LIMITS_SIZE], xy2_limits_t *l) {
    if (rd32(raw) != XY2_LIMITS_MAGIC || rd16(raw + 4) != XY2_LIMITS_VERSION || rd16(raw + 6) != XY2_LIMITS_SIZE)
        return false;
    if (rd32(raw + 124) != xy2_crc32(raw, 124)) return false;
    xy2_limits_t t;
    memset(&t, 0, sizeof t);
    t.n_beds = raw[36];
    if (t.n_beds < 1 || t.n_beds > XY2_MAX_BEDS) return false;
    for (int i = 0; i < t.n_beds; i++) {
        const uint8_t *b = raw + 40 + 20 * i;
        xy2_bed_t *B = &t.bed[i];
        B->x_min = (int16_t)rd16(b); B->x_max = (int16_t)rd16(b + 2);
        B->y_min = (int16_t)rd16(b + 4); B->y_max = (int16_t)rd16(b + 6);
        B->gate_on_max = rd32(b + 8);
        memcpy(B->name, b + 12, 8);
        if (!(B->x_min < B->x_max && B->y_min < B->y_max && B->gate_on_max > 0)) return false;
    }
    t.writes = rd32(raw + 8);
    t.power_max = rd16(raw + 12);
    t.mark_len_min = rd16(raw + 14);
    t.speed_floor = rd32(raw + 16);
    t.on_delay_min = (int16_t)rd16(raw + 20);
    t.off_minus_on_max = (int16_t)rd16(raw + 22);
    t.poly_delay_max = rd16(raw + 24);
    t.mark_delay_max = rd16(raw + 26);
    t.corr_max = rd16(raw + 28);
    t.on_delay_max = (int16_t)rd16(raw + 30);
    t.status_mask_min = rd32(raw + 32);
    t.status_shift = raw[37];
    if (t.status_shift > XY2_STATUS_SHIFT_MAX) return false;
    t.board_gate_max = rd32(raw + 120);
    if (t.board_gate_max < 1 || t.board_gate_max > XY2_BOARD_GATE_CEIL) return false;
    t.crc = rd32(raw + 124);
    if (t.mark_len_min < 1 || t.speed_floor < 1 || t.power_max < 1) return false;
    if (!(XY2_ON_DELAY_FLOOR <= t.on_delay_min && t.on_delay_min <= 0 && 0 <= t.off_minus_on_max)) return false;
    if (!(t.on_delay_min <= t.on_delay_max && t.on_delay_max <= XY2_ON_DELAY_CEIL)) return false;
    /* The latest laser-off delay a list can set under this block. Past the ceiling, runs a frame long could leave
     * more gate edges waiting beyond the ring than the executor holds (place_edge), and a list that passed LIST_END
     * would end with fault LIST_ERROR. */
    if ((int32_t)t.on_delay_max + t.off_minus_on_max > XY2_OFF_DELAY_CEIL) return false;
    *l = t;
    return true;
}

/* ---------------------------------------------------------------------------------------------------- the rules */
uint64_t xy2_move_ticks(uint64_t L2, int32_t v) {
    if (L2 == 0 || v <= 0) return 0;
    double t = ceil(sqrt((double)L2) / ((double)v / 65536.0) - 1e-9);
    if (t >= 18446744073709551615.0) return UINT64_MAX;
    return (uint64_t)t;
}

static inline bool is_mark(uint8_t op) { return op == XY2_OP_MARK_ABS || op == XY2_OP_MARK_RAMP; }

/* A move record's end point and, for MARK_RAMP, its two power codes. */
static inline void move_point(const xy2_rec_t *R, int32_t *x, int32_t *y, uint16_t *p0, uint16_t *p1) {
    if (R->op == XY2_OP_MARK_RAMP) {
        *x = (int16_t)((uint32_t)R->a & 0xFFFF);
        *y = (int16_t)((uint32_t)R->a >> 16);
        *p0 = (uint16_t)((uint32_t)R->b & 0xFFFF);
        *p1 = (uint16_t)((uint32_t)R->b >> 16);
    } else {
        *x = R->a;
        *y = R->b;
        *p0 = *p1 = 0;
    }
}

int xy2_check_list(const xy2_rec_t *r, uint32_t n, const xy2_limits_t *l, uint8_t bed, uint32_t *index) {
#define FAIL(rule, k)          \
    do {                       \
        *index = (uint32_t)(k); \
        return (rule);         \
    } while (0)
    if (bed >= l->n_beds) FAIL(XY2_RULE_BED, bed);
    const xy2_bed_t *B = &l->bed[bed];
    /* The board's own timer cuts the gate after board_gate_max, whatever this code allows: a bed whose limit is not
     * below it (the wrong T_MAX jumper for this bed, or a limit not set from this board's measured time) is refused
     * here, when the list is loaded, and not by the board in the middle of a layer. */
    if (B->gate_on_max >= l->board_gate_max) FAIL(XY2_RULE_GATE_BOARD, bed);
    int32_t jump_v = 0, mark_v = 0;
    int64_t jump_delay = 0, mark_delay = 0, poly_delay = 0, on_d = 0, off_d = 0;
    int64_t t = 0, t_prev = 0, run_t0 = 0;
    /* The gate-on stretch (rule GATE_LONG), in 0.5 us cells: the last one's first cell and the cell after its last,
     * and the cell after the last of the one before it. */
    int64_t g_on = 0, g_off = INT64_MIN, p_off = INT64_MIN;
    /* The walk starts every list at (0, 0); the executor starts it where the mirrors are (start_list). `placed`: the
     * list has had a JUMP_ABS or MOVE_ABS, so px, py are the mirrors' own from here on. */
    int32_t px = 0, py = 0;
    bool placed = false;
    /* The tick at which the list's first JUMP_ABS or MOVE_ABS ends its motion. Until then the mirrors are on their
     * way from wherever the list found them, which need not be inside the bed's box. */
    int64_t first_end = 0;
    bool in_run = false;
    double travel = 0.0;
    uint32_t idle = 0;
    for (uint32_t k = 0; k < n; k++) {
        if (xy2_yield_fn && (k & 255) == 255) xy2_yield_fn();
        if (k) {
            idle = (t == t_prev) ? idle + 1 : 0;
            if (idle > XY2_STALL_MAX) FAIL(XY2_RULE_STALL, k - 1);
        }
        t_prev = t;
        const xy2_rec_t *R = &r[k];
        uint8_t op = R->op;
        if (op < XY2_OP_JUMP_ABS || op > XY2_OP_MARK_RAMP) FAIL(XY2_RULE_OP, k);
        if (op == XY2_OP_END && k != n - 1) FAIL(XY2_RULE_NO_END, k);
        int32_t a = R->a, b = R->b;
        switch (op) {
        case XY2_OP_JUMP_ABS:
        case XY2_OP_MARK_ABS:
        case XY2_OP_MOVE_ABS:
        case XY2_OP_MARK_RAMP: {
            int32_t x, y;
            uint16_t p0, p1;
            move_point(R, &x, &y, &p0, &p1);
            if (!(B->x_min <= x && x <= B->x_max && B->y_min <= y && y <= B->y_max)) FAIL(XY2_RULE_BOX, k);
            bool mark = is_mark(op);
            /* A mark before the list has fixed the position would be walked from (0, 0) and run from where the
             * mirrors are: its length, and with it MARK_SHORT, RUN_SLOW and GATE_LONG, would be checked for a mark
             * the list does not make. Refused here, before any rule that uses the length. */
            if (mark && !placed) FAIL(XY2_RULE_FIRST_MARK, k);
            bool first = !placed; /* the list's first JUMP_ABS or MOVE_ABS: its real length is not known here */
            placed = true;
            int32_t v = (op == XY2_OP_JUMP_ABS) ? jump_v : mark_v;
            int64_t dx = (int64_t)x - px, dy = (int64_t)y - py;
            uint64_t L2 = (uint64_t)(dx * dx + dy * dy);
            /* The first move needs its speed whatever length the walk gives it: walked from (0, 0) to (0, 0) it has
             * none, and run from where the mirrors are it would step them there in no frames at all. */
            if ((L2 > 0 || first) && v <= 0) FAIL(XY2_RULE_NO_SPEED, k);
            if (mark && L2 < (uint64_t)l->mark_len_min * l->mark_len_min) FAIL(XY2_RULE_MARK_SHORT, k);
            if (op == XY2_OP_MARK_RAMP && (p0 > l->power_max || p1 > l->power_max)) FAIL(XY2_RULE_POWER, k);
            uint64_t nt = xy2_move_ticks(L2, v);
            if (nt > (1ull << 31)) FAIL(XY2_RULE_ARG, k);
            if (mark && !in_run) {
                in_run = true;
                run_t0 = t;
                travel = 0.0;
            }
            t += (int64_t)nt;
            if (first) first_end = t;
            px = x;
            py = y;
            if (op == XY2_OP_JUMP_ABS) {
                t += jump_delay;
            } else if (mark) {
                travel += sqrt((double)L2);
                if (k + 1 < n && is_mark(r[k + 1].op)) {
                    t += poly_delay;
                } else {
                    int64_t on_h = 20 * run_t0 + on_d, off_h = 20 * t + off_d;
                    if (off_h > on_h) {
                        /* A window that opens before the list's first move has ended its motion (a negative
                         * laser-on delay) would have the gate on while the mirrors come from a point the walk does
                         * not know. The frames the walk's first move is out by shift first_end and every window
                         * alike, so this is decided the same wherever the list starts. A window that opens in the
                         * hold after that move, with the mirrors at its target, passes. */
                        if (on_h < 20 * first_end) FAIL(XY2_RULE_FIRST_MARK, k);
                        if (travel * 20.0 * 65536.0 < (double)l->speed_floor * (double)(off_h - on_h))
                            FAIL(XY2_RULE_RUN_SLOW, k);
                        /* The executor ORs the windows, so the gate stays on from one run into the next when
                         * their windows touch or overlap, and the board's timer times the gate, not the run: the
                         * limit is on the stretch. A window that opens after the cell where the last stretch ends
                         * starts a new one (the gate is off for a cell or more); any other joins the last stretch.
                         * Only the last stretch is kept, so a window that reaches back to the one before it (a
                         * laser-on delay stepped down between two runs by more than the time between their starts)
                         * is refused: how long the gate would then stay on is not known here. */
                        if (on_h > g_off) {
                            p_off = g_off;
                            g_on = on_h;
                            g_off = off_h;
                        } else {
                            if (on_h <= p_off) FAIL(XY2_RULE_GATE_LONG, k);
                            if (on_h < g_on) g_on = on_h;
                            if (off_h > g_off) g_off = off_h;
                        }
                        if (g_off - g_on > 20 * (int64_t)B->gate_on_max) FAIL(XY2_RULE_GATE_LONG, k);
                    }
                    in_run = false;
                    t += mark_delay;
                }
            }
            break;
        }
        case XY2_OP_JUMP_SPEED:
            if (a <= 0) FAIL(XY2_RULE_NO_SPEED, k);
            jump_v = a;
            break;
        case XY2_OP_MARK_SPEED:
            if ((int64_t)a < (int64_t)l->speed_floor) FAIL(XY2_RULE_SPEED_FLOOR, k);
            mark_v = a;
            break;
        case XY2_OP_SCANNER_DELAYS: {
            uint32_t md = (uint32_t)b & 0xFFFF, pd = ((uint32_t)b >> 16) & 0xFFFF;
            if (pd > l->poly_delay_max) FAIL(XY2_RULE_POLY_DELAY, k);
            if (md > l->mark_delay_max) FAIL(XY2_RULE_MARK_DELAY, k);
            if (a < 0) FAIL(XY2_RULE_ARG, k);
            jump_delay = a;
            mark_delay = md;
            poly_delay = pd;
            break;
        }
        case XY2_OP_LASER_DELAYS:
            if (a < l->on_delay_min || b < l->on_delay_min || a > l->on_delay_max) FAIL(XY2_RULE_ON_DELAY, k);
            if ((int64_t)b - a > l->off_minus_on_max) FAIL(XY2_RULE_OFF_DELAY, k);
            on_d = a;
            off_d = b;
            break;
        case XY2_OP_POWER:
            if (a > (int32_t)l->power_max) FAIL(XY2_RULE_POWER, k);
            if (a < 0) FAIL(XY2_RULE_ARG, k);
            break;
        case XY2_OP_DIGITAL_OUT:
            if (a & ~1) FAIL(XY2_RULE_ARG, k);
            break;
        case XY2_OP_WAIT:
            if (a < 0) FAIL(XY2_RULE_ARG, k);
            t += a;
            break;
        case XY2_OP_NOP:
        case XY2_OP_END:
            break;
        }
        if (op == XY2_OP_END) break;
    }
    if (n == 0 || r[n - 1].op != XY2_OP_END) FAIL(XY2_RULE_NO_END, n ? n - 1 : 0);
    return 0;
#undef FAIL
}

/* ---------------------------------------------------------------------------------------------------- the wire */
uint32_t xy2_frame_bits(uint16_t word, bool parity_data_only) {
    uint32_t ones = (uint32_t)__builtin_popcount(word) + (parity_data_only ? 0u : 1u);
    return (1u << 17) | ((uint32_t)word << 1) | (ones & 1u);
}

XY2_HOT void xy2_pack(const xy2_frame_t *f, bool parity_data_only, uint32_t words[XY2_PACKED_WORDS]) {
    uint32_t fx = xy2_frame_bits(f->xw, parity_data_only), fy = xy2_frame_bits(f->yw, parity_data_only);
    for (int w = 0; w < XY2_PACKED_WORDS; w++) {
        uint32_t v = 0;
        for (int i = 0; i < 4; i++) {
            int c = 4 * w + i;
            uint32_t cell = (c < 19 ? 1u : 0u) | ((fx >> (19 - c)) & 1u) << 1 | ((fy >> (19 - c)) & 1u) << 2 |
                            ((f->gate >> c) & 1u) << 5;
            v |= cell << (8 * i);
        }
        words[w] = v;
    }
}

XY2_HOT void xy2_correct(const xy2_t *c, int32_t x, int32_t y, int32_t *xc, int32_t *yc) {
    if (!c->corr_enabled) {
        *xc = x;
        *yc = y;
        return;
    }
    int sh = c->corr_shift, n = c->corr_n;
    int32_t ux = x + 32768, uy = y + 32768;
    int32_t i = ux >> sh, j = uy >> sh;
    if (i > n - 2) i = n - 2;
    if (j > n - 2) j = n - 2;
    if (i < 0) i = 0;
    if (j < 0) j = 0;
    int64_t s = (int64_t)1 << sh, tx = ux - ((int64_t)i << sh), ty = uy - ((int64_t)j << sh);
    int64_t half = (int64_t)1 << (2 * sh - 1);
    const int16_t(*T)[2] = c->corr;
    int k00 = j * n + i, k10 = j * n + i + 1, k01 = (j + 1) * n + i, k11 = (j + 1) * n + i + 1;
    int32_t out[2];
    for (int a = 0; a < 2; a++) {
        int64_t acc = (int64_t)T[k00][a] * (s - tx) * (s - ty) + (int64_t)T[k10][a] * tx * (s - ty) +
                      (int64_t)T[k01][a] * (s - tx) * ty + (int64_t)T[k11][a] * tx * ty;
        int64_t d = (acc + half) >> (2 * sh); /* arithmetic shift: floor, as numpy's >> */
        int64_t v = (a == 0 ? x : y) + d;
        out[a] = (int32_t)(v < -32768 ? -32768 : v > 32767 ? 32767 : v);
    }
    *xc = out[0];
    *yc = out[1];
}

XY2_HOT void xy2_output_words(const xy2_t *c, int16_t x, int16_t y, uint16_t *xw, uint16_t *yw) {
    int32_t u, v;
    xy2_correct(c, x, y, &u, &v);
    if (c->cfg.swap_xy) {
        int32_t s = u;
        u = v;
        v = s;
    }
    if (c->cfg.flip_x) u = (u == -32768) ? 32767 : -u;
    if (c->cfg.flip_y) v = (v == -32768) ? 32767 : -v;
    if (c->cfg.offset_binary) {
        *xw = (uint16_t)(u + 32768);
        *yw = (uint16_t)(v + 32768);
    } else {
        *xw = (uint16_t)u;
        *yw = (uint16_t)v;
    }
}

/* ---------------------------------------------------------------------------------------------------- the executor */
/* Core 1's side. The generator reads records and makes frames into a ring, up to XY2_AHEAD frames ahead of the one
 * being sent. The gate is kept as edges: a run's window [on_h, off_h) in 0.5 us cells adds +1 at on_h and -1 at off_h
 * in the ring slots' dg[] (or in a short list while beyond the ring); the output sums them cell by cell, so windows
 * that overlap are ORed, as render's are. A frame goes out only when the generator is `need` frames past it, so a
 * negative laser-on delay (a window opening before its run) can still reach it. */

static inline void dda_init(xy2_dda_t *d, int64_t delta, uint32_t n) {
    int64_t n2 = 2 * (int64_t)n, step = 2 * delta;
    int64_t qs = step / n2, rs = step % n2;
    if (rs < 0) {
        rs += n2;
        qs -= 1;
    }
    d->q = 0;
    d->r = n;
    d->qs = (int32_t)qs;
    d->rs = rs;
    d->n2 = n2;
}

static inline int32_t dda_step(xy2_dda_t *d) {
    d->q += d->qs;
    d->r += d->rs;
    if (d->r >= d->n2) {
        d->r -= d->n2;
        d->q += 1;
    }
    return d->q;
}

static inline xy2_slot_t *slot(xy2_exec_t *e, int64_t t) { return &e->ring[(uint32_t)t & (XY2_RING - 1)]; }

/* An edge of a gate window at cell h (clipped at the list's start). False if it can't be placed (a broken
 * invariant: the list is stopped).
 *
 * Why a checked list's edges always fit. A record is read with the generator at most XY2_AHEAD - 1 frames past the
 * output, and the ring holds XY2_RING frames from the output. A laser-on edge is at most XY2_ON_DELAY_CEIL cells
 * (125 frames) after the generator's tick, so it is inside the ring. A laser-off edge is at most XY2_OFF_DELAY_CEIL
 * cells (250 frames, the limits block's bound) after the tick where its run's last mark ends; that mark can be long,
 * so the edge can be beyond the ring, and it waits in the far list. By the time the next run's last mark is read,
 * the generator has reached that tick and the output is at most 255 frames behind it, so the waiting edge is at most
 * 250 + 255 frames from the output: inside the ring, and already moved there (out_frame). So the far list holds one
 * edge at a time, and no edge is behind the output, because a frame goes out only with the generator `need` frames
 * past it. */
_Static_assert(XY2_ON_DELAY_CEIL / XY2_CELLS + XY2_AHEAD <= XY2_RING, "a laser-on edge must land inside the ring");
_Static_assert(XY2_OFF_DELAY_CEIL / XY2_CELLS + XY2_AHEAD <= XY2_RING, "one far edge at a time");
static bool place_edge(xy2_exec_t *e, int64_t h, int8_t d) {
    if (h < 0) h = 0;
    int64_t f = h / XY2_CELLS;
    if (f < e->out_t) return false;
    if (f >= e->out_t + XY2_RING) {
        if (e->far_n >= XY2_FAR) return false;
        e->far_h[e->far_n] = h;
        e->far_d[e->far_n] = d;
        e->far_n++;
        return true;
    }
    slot(e, f)->dg[h % XY2_CELLS] += d;
    return true;
}

static void core1_fail(xy2_t *c, uint16_t fault);

/* Read one record: set up its move or hold, or change the state. */
static void read_record(xy2_t *c) {
    xy2_exec_t *e = &c->ex;
    if (e->k >= e->n) {
        e->gen_done = true;
        return;
    }
    uint32_t k = e->k++;
    const xy2_rec_t *R = &e->recs[k];
    e->cur_rec = (uint16_t)k;
    int32_t a = R->a, b = R->b;
    switch (R->op) {
    case XY2_OP_JUMP_ABS:
    case XY2_OP_MARK_ABS:
    case XY2_OP_MOVE_ABS:
    case XY2_OP_MARK_RAMP: {
        int32_t x, y;
        uint16_t p0, p1;
        move_point(R, &x, &y, &p0, &p1);
        int32_t v = (R->op == XY2_OP_JUMP_ABS) ? e->jump_v : e->mark_v;
        int64_t dx = (int64_t)x - e->px, dy = (int64_t)y - e->py;
        uint32_t nt = (uint32_t)xy2_move_ticks((uint64_t)(dx * dx + dy * dy), v); /* checked: at most 2^31 */
        bool mark = is_mark(R->op);
        bool ok = true;
        if (mark && !e->in_run) {
            e->in_run = true;
            e->run_on_h = 20 * e->gen_t + e->on_d;
            ok = place_edge(e, e->run_on_h, +1);
        }
        uint32_t hold = 0;
        if (R->op == XY2_OP_JUMP_ABS) {
            hold = e->jump_delay;
        } else if (mark) {
            if (e->k < e->n && is_mark(e->recs[e->k].op)) {
                hold = e->poly_delay;
            } else {
                int64_t off_h = 20 * (e->gen_t + nt) + e->off_d;
                /* an empty window (off_h <= on_h) takes its +1 back */
                ok = ok && place_edge(e, off_h > e->run_on_h ? off_h : e->run_on_h, -1);
                e->in_run = false;
                hold = e->mark_delay;
            }
        }
        if (!ok) core1_fail(c, XY2_F_LIST_ERROR);
        if (nt) {
            e->seg_move = true;
            e->seg_left = nt;
            e->sx0 = e->px;
            e->sy0 = e->py;
            dda_init(&e->ddx, dx, nt);
            dda_init(&e->ddy, dy, nt);
            e->seg_ramp = (R->op == XY2_OP_MARK_RAMP);
            if (e->seg_ramp) {
                e->sp0 = p0;
                e->ramp_end = p1;
                dda_init(&e->ddp, (int64_t)p1 - p0, nt);
            }
            e->hold_after = hold;
        } else {
            if (R->op == XY2_OP_MARK_RAMP) e->power = p1;
            e->seg_move = false;
            e->seg_left = hold;
            e->hold_after = 0;
        }
        e->px = x;
        e->py = y;
        break;
    }
    case XY2_OP_JUMP_SPEED: e->jump_v = a; break;
    case XY2_OP_MARK_SPEED: e->mark_v = a; break;
    case XY2_OP_SCANNER_DELAYS:
        e->jump_delay = a > 0 ? (uint32_t)a : 0;
        e->mark_delay = (uint32_t)b & 0xFFFF;
        e->poly_delay = ((uint32_t)b >> 16) & 0xFFFF;
        break;
    case XY2_OP_LASER_DELAYS:
        e->on_d = a;
        e->off_d = b;
        break;
    case XY2_OP_POWER: e->power = (uint16_t)(a < 0 ? 0 : a > 65535 ? 65535 : a); break;
    case XY2_OP_DIGITAL_OUT: e->marker = (uint8_t)(a & 1); break;
    case XY2_OP_WAIT:
        e->seg_move = false;
        e->seg_left = a > 0 ? (uint32_t)a : 0;
        e->hold_after = 0;
        break;
    case XY2_OP_NOP: break;
    default: e->gen_done = true; break; /* END (a checked list has no other) */
    }
}

/* Make one frame into the ring, reading records as needed (at most *budget). 1: a frame; 0: the budget ran out;
 * -1: the list has no more frames. */
static XY2_HOT int gen_one(xy2_t *c, uint32_t *budget) {
    xy2_exec_t *e = &c->ex;
    for (;;) {
        if (e->seg_left) {
            xy2_slot_t *s = slot(e, e->gen_t);
            if (e->seg_move) {
                s->x = (int16_t)(e->sx0 + dda_step(&e->ddx));
                s->y = (int16_t)(e->sy0 + dda_step(&e->ddy));
                if (e->seg_ramp) e->power = (uint16_t)(e->sp0 + dda_step(&e->ddp));
            } else {
                s->x = (int16_t)e->px;
                s->y = (int16_t)e->py;
            }
            s->power = e->power;
            s->marker = e->marker;
            s->rec = e->cur_rec;
            e->gen_t++;
            if (--e->seg_left == 0 && e->seg_move) {
                e->seg_move = false;
                if (e->seg_ramp) {
                    e->seg_ramp = false;
                    e->power = e->ramp_end;
                }
                e->seg_left = e->hold_after;
                e->hold_after = 0;
            }
            return 1;
        }
        if (e->gen_done || c->ex.state == XY2_EX_IDLE) return -1;
        if (*budget == 0) return 0;
        (*budget)--;
        read_record(c);
    }
}

static void idle_frame(xy2_t *c, xy2_frame_t *f) {
    f->x = c->x;
    f->y = c->y;
    f->gate = 0;
    f->power = 0;
    f->marker = 0;
    f->in_list = 0;
}

static void end_list(xy2_t *c, uint8_t end, uint16_t fault) {
    c->rep.end = end;
    c->rep.fault = fault;
    c->rep.permit_drop = (fault == XY2_F_PERMIT) ? c->permit_drop : 0;
    c->rep.records = (end == XY2_END_END) ? c->ex.n : 0;
    c->ex.state = XY2_EX_IDLE;
    c->run_list = 0;
}

/* A fault found on core 1 (the generator fell behind, the PIO stalled, an edge couldn't be placed): end the list now;
 * core 0's next poll latches it, disarms and invalidates the lists. */
volatile uint16_t xy2_core1_fault;
static void core1_fail(xy2_t *c, uint16_t fault) {
    if (c->ex.state != XY2_EX_IDLE) end_list(c, XY2_END_FAULT, fault);
    if (!xy2_core1_fault) xy2_core1_fault = fault;
}

static void start_list(xy2_t *c, uint8_t lst) {
    xy2_exec_t *e = &c->ex;
    memset(e, 0, offsetof(xy2_exec_t, ring));
    e->recs = c->list[lst - 1];
    e->n = c->list_n[lst - 1];
    e->px = c->x;
    e->py = c->y;
    e->need = 1 + (uint32_t)((-(int32_t)c->lim.on_delay_min + XY2_CELLS - 1) / XY2_CELLS);
    e->state = XY2_EX_PREFILL;
    memset(&c->rep, 0, sizeof c->rep);
    c->rep.list = lst;
    c->rep.list_crc = c->list_crc[lst - 1];
    c->rep.bed = c->list_bed[lst - 1];
    c->rep.end = XY2_END_RUNNING;
    c->rep.limits_hash = c->lim.crc;
    c->ticks = 0;
    c->pos = 0;
}

static XY2_HOT void out_frame(xy2_t *c, xy2_frame_t *f) {
    xy2_exec_t *e = &c->ex;
    xy2_slot_t *s = slot(e, e->out_t);
    uint32_t mask = 0;
    int32_t g = e->gcount;
    for (int i = 0; i < XY2_CELLS; i++) {
        g += s->dg[i];
        s->dg[i] = 0;
        if (g > 0) mask |= 1u << i;
    }
    e->gcount = g;
    f->x = s->x;
    f->y = s->y;
    f->gate = mask;
    f->power = s->power;
    f->marker = s->marker;
    f->in_list = 1;
    c->x = s->x;
    c->y = s->y;
    c->pos = s->rec;
    xy2_report_t *r = &c->rep;
    r->ticks++;
    if (mask) {
        r->gate_frames++;
        r->gate_cells += (uint32_t)__builtin_popcount(mask);
    }
    if (mask == 0) {
        e->stretch = 0;
    } else if (mask == (1u << XY2_CELLS) - 1) {
        e->stretch += XY2_CELLS;
        if (e->stretch > r->gate_longest) r->gate_longest = e->stretch;
    } else {
        for (int i = 0; i < XY2_CELLS; i++) {
            if (mask >> i & 1u) {
                if (++e->stretch > r->gate_longest) r->gate_longest = e->stretch;
            } else {
                e->stretch = 0;
            }
        }
    }
    if (s->power > r->power_max) r->power_max = s->power;
    c->ticks = r->ticks;
    e->out_t++;
    for (uint8_t i = 0; i < e->far_n;) { /* edges that are now inside the ring */
        if (e->far_h[i] / XY2_CELLS < e->out_t + XY2_RING) {
            slot(e, e->far_h[i] / XY2_CELLS)->dg[e->far_h[i] % XY2_CELLS] += e->far_d[i];
            e->far_n--;
            e->far_h[i] = e->far_h[e->far_n];
            e->far_d[i] = e->far_d[e->far_n];
        } else {
            i++;
        }
    }
}

XY2_HOT void xy2_next_frame(xy2_t *c, xy2_frame_t *f) {
    xy2_exec_t *e = &c->ex;
    uint16_t stop = c->req_stop;
    if (stop) {
        c->req_stop = 0;
        if (e->state != XY2_EX_IDLE) end_list(c, stop == XY2_F_STOPPED ? XY2_END_STOP : XY2_END_FAULT, stop);
        c->run_list = 0;
    }
    uint8_t lst = c->req_execute;
    if (lst) {
        c->req_execute = 0;
        start_list(c, lst);
    }
    if (c->req_goto) {
        if (e->state == XY2_EX_IDLE) {
            c->x = c->goto_x;
            c->y = c->goto_y;
        }
        c->req_goto = false;
    }
    if (e->state == XY2_EX_PREFILL) {
        if (e->clear_i < XY2_RING) { /* clear the ring's edges a slice a frame */
            for (uint32_t i = 0; i < 64 && e->clear_i < XY2_RING; i++, e->clear_i++)
                memset(e->ring[e->clear_i].dg, 0, sizeof e->ring[0].dg);
        } else {
            uint32_t budget = XY2_RECS_PER_CALL;
            for (int i = 0; i < XY2_GEN_PREFILL && e->gen_t < XY2_AHEAD; i++)
                if (gen_one(c, &budget) <= 0) break;
            if (e->state == XY2_EX_PREFILL && (e->gen_done || e->gen_t >= XY2_AHEAD)) e->state = XY2_EX_RUN;
        }
        idle_frame(c, f);
    } else if (e->state == XY2_EX_RUN) {
        uint32_t budget = XY2_RECS_PER_CALL;
        for (int i = 0; i < XY2_GEN_RUN && e->gen_t < e->out_t + XY2_AHEAD; i++)
            if (gen_one(c, &budget) <= 0) break;
        if (e->state != XY2_EX_RUN) {
            idle_frame(c, f); /* a fault on core 1 ended it */
        } else if (e->out_t < e->gen_t && (e->gen_done || e->gen_t >= e->out_t + (int64_t)e->need)) {
            out_frame(c, f);
        } else if (e->gen_done && e->out_t >= e->gen_t && e->seg_left == 0) {
            end_list(c, XY2_END_END, 0);
            idle_frame(c, f);
        } else {
            core1_fail(c, XY2_F_UNDERRUN); /* the generator fell behind the frames */
            c->underruns++;
            c->rep.underruns++;
            idle_frame(c, f);
        }
    } else {
        idle_frame(c, f);
    }
    xy2_output_words(c, f->x, f->y, &f->xw, &f->yw);
    c->frames++;
}

void xy2_underrun(xy2_t *c, bool gap_in_list) {
    c->underruns++;
    if (c->ex.state != XY2_EX_IDLE) {
        c->rep.underruns++;
        core1_fail(c, XY2_F_UNDERRUN);
    } else if (gap_in_list) { /* the generator had finished the list, but its last frames went out after the gap */
        c->rep.underruns++;
        if (c->rep.end == XY2_END_END) {
            c->rep.end = XY2_END_FAULT;
            c->rep.fault = XY2_F_UNDERRUN;
            c->rep.records = 0;
        }
        if (!xy2_core1_fault) xy2_core1_fault = XY2_F_UNDERRUN;
    }
}

/* ---------------------------------------------------------------------------------------------------- core 0 */
static const struct {
    uint64_t L2;
    int32_t v;
    uint64_t n;
} selftest[] = { /* move_ticks as Python computes it (a check of this chip's double sqrt and division) */
    {25, 65536, 5}, {2, 65536, 2}, {1, 131072, 1}, {100, 6553600, 1}, {16, 262144, 1}, {9, 196608, 1},
    {8589934592ull, 1, 6074001000ull}, {1234567, 301952, 242}, {8589672450ull, 1690932, 3593}, {3, 3, 37838},
};
static bool selftest_ok;

void xy2_init(xy2_t *c, const uint8_t *flash_block, const uint8_t *defaults, bool watchdog_reset, uint32_t build_id,
              uint32_t now_ms) {
    memset(c, 0, sizeof *c);
    crc_init();
    c->cfg.host_timeout_ms = 250;
    c->cfg.offset_binary = 1;
    if (flash_block && xy2_limits_decode(flash_block, &c->lim)) {
        memcpy(c->lim_raw, flash_block, XY2_LIMITS_SIZE);
        c->lim_valid = true;
        c->flash_writes = c->lim.writes;
    } else {
        if (defaults && xy2_limits_decode(defaults, &c->lim)) memcpy(c->lim_raw, defaults, XY2_LIMITS_SIZE);
        c->lim_valid = false;
        c->flash_writes = 0;
    }
    c->fault = watchdog_reset ? XY2_F_WATCHDOG_RESET : XY2_F_NONE;
    c->fw_version = XY2_FW_VERSION;
    c->build_id = build_id;
    c->boot_ms = now_ms;
    c->in.safety_ok = c->in.permit = false;
    c->head_bad_raw = XY2_HEAD_NONE;
    xy2_core1_fault = 0;
    selftest_ok = true;
    for (size_t i = 0; i < sizeof selftest / sizeof selftest[0]; i++)
        if (xy2_move_ticks(selftest[i].L2, selftest[i].v) != selftest[i].n) selftest_ok = false;
    xy2_plat_gate_allow(false);
}

/* Is this 20-bit STATUS frame a head's? Whatever the masks say, the status word (16 bits, its bit 0 at frame bit
 * `shift`) must carry its fixed bits: bit 9 and its copy, bit 1, read 0; bit 8 and its copy, bit 0, read 1; and bits
 * 15-8 repeat bits 7-0 (SCANLAB RTC4 manual p. 82, RTC5 p. 266). With the head unplugged or unpowered the board's
 * STATUS line reads all ones, and a shorted line all zeros; neither has the fixed bits, so neither is "head OK". */
static XY2_HOT bool frame_ok(uint32_t raw, uint8_t shift) { /* in SRAM: core 1 calls it for every frame */
    uint32_t w = (raw >> shift) & 0xFFFFu;
    return raw != 0 && raw != 0xFFFFFu && (w & 0x0303u) == 0x0101u && (w >> 8) == (w & 0xFFu);
}

bool xy2_head_frame_ok(uint32_t raw, uint8_t shift) { return frame_ok(raw, shift); }

static bool head_ok(const xy2_t *c) {
    uint32_t m = c->cfg.status_mask | c->lim.status_mask_min, raw = c->in.head_status & 0xFFFFFu;
    return frame_ok(raw, c->lim.status_shift) && (raw & m) == m;
}

/* Core 1: every STATUS frame the platform reads. The check is head_ok()'s, on this frame. The masks and the shift
 * are core 0's and change only while disarmed (CONFIG, a limits write); a frame judged while one changes may be
 * counted either way, which a count can bear. The counts wrap: take differences. */
XY2_HOT void xy2_head_rx(xy2_t *c, uint32_t raw) {
    raw &= 0xFFFFFu;
    uint32_t m = c->cfg.status_mask | c->lim.status_mask_min;
    c->head_raw = raw;
    c->head_frames = c->head_frames + 1u;
    if (!(frame_ok(raw, c->lim.status_shift) && (raw & m) == m)) {
        c->head_bad_raw = raw;
        c->head_bad_frames = c->head_bad_frames + 1u;
    }
}

static uint32_t aborts; /* LIST_END validates a list only if no abort happened during its walk */

void xy2_abort(xy2_t *c, uint16_t fault) {
    xy2_plat_gate_allow(false);
    c->req_execute = 0;
    if (c->run_list) c->req_stop = fault;
    c->list_valid[0] = c->list_valid[1] = false;
    c->building[0] = c->building[1] = false;
    c->armed = false;
    if (!c->fault) c->fault = fault;
    aborts++;
}

void xy2_poll(xy2_t *c, uint32_t now_ms, const xy2_inputs_t *in) {
    if (in) c->in = *in;
    uint16_t f1 = xy2_core1_fault;
    if (f1) {
        xy2_core1_fault = 0;
        xy2_abort(c, f1);
    }
    if (!c->armed && !c->run_list) return;
    if (!c->in.safety_ok) {
        xy2_abort(c, XY2_F_INTERLOCK);
    } else if (!c->in.permit) {
        uint8_t d = (c->in.o2_ok ? 0 : XY2_PD_O2) | (c->in.valve_open ? 0 : XY2_PD_VALVE) |
                    (c->in.host_ok ? 0 : XY2_PD_HOST);
        c->permit_drop = d ? d : XY2_PD_LATCH;
        xy2_abort(c, XY2_F_PERMIT);
    } else if (!(c->in.hw_arm && c->in.laser_pg)) {
        xy2_abort(c, XY2_F_HW);
    } else if (!head_ok(c)) {
        xy2_abort(c, XY2_F_HEAD_STATUS);
    } else if (c->have_rx && (uint32_t)(now_ms - c->last_rx_ms) > c->cfg.host_timeout_ms) {
        xy2_abort(c, XY2_F_HOST_TIMEOUT);
    }
}

static size_t reply(uint8_t type, uint16_t seq, const uint8_t *p, size_t plen, uint8_t *out, size_t cap) {
    uint8_t body[5 + XY2_LIMITS_SIZE + 4];
    if (plen > XY2_LIMITS_SIZE || cap < sizeof body + sizeof body / 254 + 2) return 0;
    body[0] = type;
    wr16(body + 1, seq);
    wr16(body + 3, (uint16_t)plen);
    if (plen) memcpy(body + 5, p, plen);
    wr32(body + 5 + plen, xy2_crc32(body, 5 + plen));
    size_t m = xy2_cobs_encode(body, 5 + plen + 4, out);
    out[m++] = 0;
    return m;
}

static size_t nak(uint16_t seq, uint16_t code, uint16_t rule, uint32_t index, uint8_t *out, size_t cap) {
    uint8_t p[8];
    wr16(p, code);
    wr16(p + 2, rule);
    wr32(p + 4, index);
    return reply(XY2_R_NAK, seq, p, 8, out, cap);
}
#define ACK() reply(XY2_R_ACK, seq, NULL, 0, out, cap)
#define NAK(code) nak(seq, (code), 0, 0, out, cap)

static uint32_t status_flags(const xy2_t *c) {
    uint32_t f = 0;
    const xy2_inputs_t *in = &c->in;
    if (c->run_list) f |= XY2_FL_BUSY;
    if (c->armed) f |= XY2_FL_ARMED;
    if (c->list_valid[0]) f |= XY2_FL_LIST1;
    if (c->list_valid[1]) f |= XY2_FL_LIST2;
    if (c->fault) f |= XY2_FL_FAULT;
    if (in->safety_ok) f |= XY2_FL_SAFETY_OK;
    if (c->armed && in->safety_ok && !c->fault && in->permit && in->hw_arm) f |= XY2_FL_GATE_EN;
    if (c->corr_enabled) f |= XY2_FL_CORR;
    if (head_ok(c)) f |= XY2_FL_HEAD_OK;
    if (in->permit) f |= XY2_FL_PERMIT;
    if (in->host_ok) f |= XY2_FL_HOST_OK;
    if (in->o2_ok) f |= XY2_FL_O2_OK;
    if (in->valve_open) f |= XY2_FL_VALVE_OPEN;
    if (in->service) f |= XY2_FL_SERVICE;
    if (in->laser_pg) f |= XY2_FL_LASER_PG;
    if (in->hw_arm) f |= XY2_FL_HW_ARM;
    if (c->lim_valid) f |= XY2_FL_LIMITS_VALID;
    return f;
}

static bool in_box(const xy2_t *c, int32_t x, int32_t y) {
    const xy2_bed_t *B = &c->lim.bed[c->cfg.bed];
    return B->x_min <= x && x <= B->x_max && B->y_min <= y && y <= B->y_max;
}

static size_t dispatch(xy2_t *c, uint8_t t, uint16_t seq, const uint8_t *p, size_t n, uint8_t *out, size_t cap,
                       uint32_t now_ms) {
    bool busy = c->run_list != 0, locked = c->armed || busy;
    const xy2_inputs_t *in = &c->in;
    uint8_t q[64];
    switch (t) {
    case XY2_PING:
        wr16(q, XY2_PROTO);
        wr32(q + 2, c->fw_version);
        wr32(q + 6, c->build_id);
        wr32(q + 10, now_ms - c->boot_ms);
        wr32(q + 14, c->lim.crc);
        wr32(q + 18, c->lim.writes);
        q[22] = c->lim_valid ? 0 : 1;
        return reply(XY2_R_PONG, seq, q, 23, out, cap);
    case XY2_CONFIG: {
        if (n != 13) return NAK(XY2_NAK_BAD_ARG);
        if (locked) return NAK(XY2_NAK_ARMED);
        xy2_config_t k = {rd16(p + 1), p[3], p[4], p[5], p[6], rd32(p + 7), p[11], p[12]};
        if (p[0] != XY2_PROTO || k.host_timeout_ms < 50 || k.host_timeout_ms > 2000 || k.offset_binary > 1 ||
            k.swap_xy > 1 || k.flip_x > 1 || k.flip_y > 1 || k.parity_data_only > 1 || (k.status_mask >> 20))
            return NAK(XY2_NAK_BAD_ARG);
        if (k.bed >= c->lim.n_beds) return nak(seq, XY2_NAK_LIMIT, XY2_RULE_BED, k.bed, out, cap);
        c->cfg = k;
        c->list_valid[0] = c->list_valid[1] = false;
        return ACK();
    }
    case XY2_STATUS:
        wr32(q, status_flags(c));
        wr16(q + 4, c->fault);
        q[6] = c->run_list;
        wr32(q + 7, c->pos);
        wr32(q + 11, c->ticks);
        wr32(q + 15, in->head_status);
        wr16(q + 19, (uint16_t)c->x);
        wr16(q + 21, (uint16_t)c->y);
        wr32(q + 23, c->frames);
        wr16(q + 27, c->rx_errors);
        wr16(q + 29, c->underruns);
        wr32(q + 31, c->lim.crc);
        q[35] = c->permit_drop;
        wr32(q + 36, c->head_frames);
        wr32(q + 40, c->head_bad_frames);
        wr32(q + 44, c->head_bad_raw);
        return reply(XY2_R_STATUS, seq, q, 48, out, cap);
    case XY2_REPORT: {
        const xy2_report_t *r = &c->rep;
        q[0] = r->list;
        wr32(q + 1, r->list_crc);
        q[5] = r->bed;
        q[6] = r->end;
        wr16(q + 7, r->fault);
        wr32(q + 9, r->ticks);
        wr32(q + 13, r->gate_frames);
        wr32(q + 17, r->gate_cells);
        wr32(q + 21, r->gate_longest);
        wr16(q + 25, r->power_max);
        wr16(q + 27, r->underruns);
        q[29] = r->permit_drop;
        wr32(q + 30, r->records);
        wr32(q + 34, r->limits_hash);
        return reply(XY2_R_REPORT, seq, q, 38, out, cap);
    }
    case XY2_LIST_BEGIN: {
        if (n != 5) return NAK(XY2_NAK_BAD_ARG);
        uint8_t lst = p[0];
        uint32_t cnt = rd32(p + 1);
        if (lst != 1 && lst != 2) return NAK(XY2_NAK_BAD_ARG);
        if (cnt > XY2_MAX_RECORDS) return NAK(XY2_NAK_TOO_LONG);
        if (c->run_list == lst) return NAK(XY2_NAK_BUSY);
        c->list_valid[lst - 1] = false;
        c->building[lst - 1] = true;
        c->build_n[lst - 1] = cnt;
        c->build_got[lst - 1] = 0;
        return ACK();
    }
    case XY2_LIST_DATA: {
        if (n < 5) return NAK(XY2_NAK_BAD_ARG);
        uint8_t lst = p[0];
        uint32_t first = rd32(p + 1);
        size_t len = n - 5;
        if ((lst != 1 && lst != 2) || !c->building[lst - 1] || len % XY2_REC_SIZE || first > c->build_got[lst - 1] ||
            (uint64_t)first * XY2_REC_SIZE + len > (uint64_t)c->build_n[lst - 1] * XY2_REC_SIZE)
            return NAK(XY2_NAK_BAD_ARG);
        memcpy(&c->list[lst - 1][first], p + 5, len);
        uint32_t end = first + (uint32_t)(len / XY2_REC_SIZE);
        if (end > c->build_got[lst - 1]) c->build_got[lst - 1] = end;
        return ACK();
    }
    case XY2_LIST_END: {
        if (n != 9) return NAK(XY2_NAK_BAD_ARG);
        uint8_t lst = p[0];
        uint32_t cnt = rd32(p + 1), crc = rd32(p + 5);
        if (lst != 1 && lst != 2) return NAK(XY2_NAK_BAD_ARG);
        int i = lst - 1;
        if (!c->building[i]) {
            if (c->list_valid[i] && c->list_n[i] == cnt && c->list_crc[i] == crc) return ACK(); /* a resend */
            return NAK(XY2_NAK_LIST_CRC);
        }
        c->building[i] = false;
        uint32_t a0 = aborts, idx = 0;
        if (cnt != c->build_n[i] || c->build_got[i] != cnt ||
            crc32_long((const uint8_t *)c->list[i], (size_t)cnt * XY2_REC_SIZE) != crc)
            return NAK(XY2_NAK_LIST_CRC);
        int rule = xy2_check_list(c->list[i], cnt, &c->lim, c->cfg.bed, &idx);
        if (rule) return nak(seq, XY2_NAK_LIMIT, (uint16_t)rule, idx, out, cap);
        if (aborts != a0) return NAK(XY2_NAK_FAULT); /* a fault latched during the walk */
        c->list_n[i] = cnt;
        c->list_crc[i] = crc;
        c->list_bed[i] = c->cfg.bed;
        c->list_valid[i] = true;
        return ACK();
    }
    case XY2_EXECUTE: {
        if (n != 1) return NAK(XY2_NAK_BAD_ARG);
        uint8_t lst = p[0];
        if (c->fault) return NAK(XY2_NAK_FAULT);
        if (busy) return NAK(XY2_NAK_BUSY);
        if (!c->armed) return NAK(XY2_NAK_NOT_ARMED);
        if (!in->safety_ok) return NAK(XY2_NAK_INTERLOCK);
        if (!in->permit) return NAK(XY2_NAK_PERMIT);
        if ((lst != 1 && lst != 2) || !c->list_valid[lst - 1]) return NAK(XY2_NAK_LIST_INVALID);
        c->permit_drop = 0;
        c->run_list = lst;
        xy2_plat_gate_allow(true);
        c->req_execute = lst;
        return ACK();
    }
    case XY2_STOP:
        xy2_abort(c, XY2_F_STOPPED);
        return ACK();
    case XY2_GOTO: {
        if (n != 4) return NAK(XY2_NAK_BAD_ARG);
        if (busy) return NAK(XY2_NAK_BUSY);
        int16_t x = (int16_t)rd16(p), y = (int16_t)rd16(p + 2);
        if (c->cfg.bed >= c->lim.n_beds) return nak(seq, XY2_NAK_LIMIT, XY2_RULE_BED, c->cfg.bed, out, cap);
        if (!in_box(c, x, y)) return nak(seq, XY2_NAK_LIMIT, XY2_RULE_BOX, 0, out, cap);
        c->goto_x = x;
        c->goto_y = y;
        c->req_goto = true;
        return ACK();
    }
    case XY2_ARM:
        if (!in->safety_ok) return NAK(XY2_NAK_INTERLOCK);
        if (c->fault) return NAK(XY2_NAK_FAULT);
        if (!in->permit) return NAK(XY2_NAK_PERMIT);
        if (!head_ok(c)) return NAK(XY2_NAK_HEAD);
        if (!c->lim_valid) return NAK(XY2_NAK_LIMITS);
        if (!(in->hw_arm && in->laser_pg) || !selftest_ok) return NAK(XY2_NAK_HW);
        c->armed = true;
        return ACK();
    case XY2_DISARM:
        if (busy) return NAK(XY2_NAK_BUSY);
        c->armed = false;
        xy2_plat_gate_allow(false);
        return ACK();
    case XY2_RESET_FAULT:
        if (c->fault == XY2_F_INTERLOCK && !in->safety_ok) return NAK(XY2_NAK_INTERLOCK);
        if (c->fault == XY2_F_PERMIT && !in->permit) return NAK(XY2_NAK_PERMIT);
        c->fault = XY2_F_NONE;
        return ACK();
    case XY2_CORR_BEGIN: {
        if (locked) return NAK(XY2_NAK_ARMED);
        if (n != 4) return NAK(XY2_NAK_BAD_ARG);
        uint16_t cn = rd16(p), step = rd16(p + 2);
        if ((uint32_t)(cn - 1) * step != 65536u || (step & (step - 1)) || cn > XY2_CORR_MAX_N || cn < 2)
            return NAK(XY2_NAK_BAD_ARG);
        c->corr_enabled = false;
        c->corr_loaded = false;
        c->corr_building = true;
        c->corr_build_n = cn;
        c->corr_build_step = step;
        return ACK();
    }
    case XY2_CORR_DATA: {
        if (locked) return NAK(XY2_NAK_ARMED);
        if (n < 4) return NAK(XY2_NAK_BAD_ARG);
        uint32_t first = rd32(p);
        size_t len = n - 4;
        uint32_t total = (uint32_t)c->corr_build_n * c->corr_build_n;
        if (!c->corr_building || len % 4 || (uint64_t)first * 4 + len > (uint64_t)total * 4)
            return NAK(XY2_NAK_BAD_ARG);
        memcpy(&c->corr[first], p + 4, len);
        return ACK();
    }
    case XY2_CORR_END: {
        if (locked) return NAK(XY2_NAK_ARMED);
        if (n != 5) return NAK(XY2_NAK_BAD_ARG);
        uint32_t crc = rd32(p);
        bool enable = p[4] != 0;
        if (!c->corr_building) {
            if (c->corr_loaded && c->corr_crc == crc) { /* a resend */
                c->corr_enabled = enable;
                return ACK();
            }
            return NAK(XY2_NAK_CORR_CRC);
        }
        c->corr_building = false;
        uint32_t total = (uint32_t)c->corr_build_n * c->corr_build_n;
        if (crc32_long((const uint8_t *)c->corr, (size_t)total * 4) != crc) return NAK(XY2_NAK_CORR_CRC);
        uint32_t best = 0, at = 0;
        for (uint32_t k = 0; k < total; k++) {
            int32_t dx = c->corr[k][0], dy = c->corr[k][1];
            uint32_t m = (uint32_t)(dx < 0 ? -dx : dx), my = (uint32_t)(dy < 0 ? -dy : dy);
            if (my > m) m = my;
            if (m > best) {
                best = m;
                at = k;
            }
        }
        if (best > c->lim.corr_max) return nak(seq, XY2_NAK_LIMIT, XY2_RULE_CORR, at, out, cap);
        c->corr_n = c->corr_build_n;
        c->corr_step = c->corr_build_step;
        c->corr_shift = (uint16_t)__builtin_ctz(c->corr_step);
        c->corr_crc = crc;
        c->corr_loaded = true;
        c->corr_enabled = enable;
        return ACK();
    }
    case XY2_LIMITS_READ:
        return reply(XY2_R_LIMITS, seq, c->lim_raw, XY2_LIMITS_SIZE, out, cap);
    case XY2_LIMITS_WRITE: {
        if (!in->service) return NAK(XY2_NAK_SERVICE);
        if (locked) return NAK(XY2_NAK_ARMED);
        xy2_limits_t nl;
        if (n != XY2_LIMITS_SIZE || !xy2_limits_decode(p, &nl)) return NAK(XY2_NAK_BAD_ARG);
        if (nl.writes != c->flash_writes + 1) return NAK(XY2_NAK_BAD_ARG);
        if (!xy2_plat_flash_write_limits(p)) return NAK(XY2_NAK_HW);
        c->lim = nl;
        memcpy(c->lim_raw, p, XY2_LIMITS_SIZE);
        c->lim_valid = true;
        c->flash_writes = nl.writes;
        c->list_valid[0] = c->list_valid[1] = false;
        /* The correction table passed the old block's corr_max, not this one's: unloaded and off, as the lists are
         * invalid. CORR_END's resend path then finds no table, so the host loads it again and CORR_END checks it
         * against the new block. A load in progress is left alone: its CORR_END reads c->lim as it is then. */
        c->corr_enabled = false;
        c->corr_loaded = false;
        if (c->cfg.bed >= c->lim.n_beds) c->cfg.bed = 0;
        return ACK();
    }
    }
    return 0;
}

size_t xy2_handle_frame(xy2_t *c, const uint8_t *frame, size_t n, uint8_t *out, size_t cap, uint32_t now_ms,
                        const xy2_inputs_t *in) {
    static uint8_t body[XY2_MAX_BODY + 8]; /* core 0 only */
    xy2_poll(c, now_ms, in);               /* the watchdogs first: a late packet finds the timeout already tripped */
    long m = xy2_cobs_decode(frame, n, body, sizeof body);
    if (m < 9) {
        c->rx_errors++;
        return 0;
    }
    uint8_t t = body[0];
    uint16_t seq = rd16(body + 1), plen = rd16(body + 3);
    if (plen > XY2_MAX_PAYLOAD || (size_t)m != 5u + plen + 4u || rd32(body + 5 + plen) != xy2_crc32(body, 5u + plen)) {
        c->rx_errors++;
        return 0;
    }
    if (!((t >= XY2_PING && t <= XY2_CONFIG) || (t >= XY2_LIST_BEGIN && t <= XY2_REPORT))) {
        c->rx_errors++;
        return 0;
    }
    c->last_rx_ms = now_ms;
    c->have_rx = true;
    return dispatch(c, t, seq, body + 5, plen, out, cap, now_ms);
}
