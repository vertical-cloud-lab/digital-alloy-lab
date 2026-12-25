/* The platform hooks for the host tests, and small accessors for the ctypes harness (core.py). Not built for the
 * Pico. */
#include <stdlib.h>
#include <string.h>

#include "xy2_core.h"

static uint8_t flash[XY2_LIMITS_SIZE];
static int flash_written, flash_fail, gate_allowed = -1, gate_changes;

bool xy2_plat_flash_write_limits(const uint8_t block[XY2_LIMITS_SIZE]) {
    if (flash_fail) return false;
    memcpy(flash, block, XY2_LIMITS_SIZE);
    flash_written++;
    return true;
}

void xy2_plat_gate_allow(bool allow) {
    if ((int)allow != gate_allowed) gate_changes++;
    gate_allowed = allow;
}

xy2_t *t_new(const uint8_t *flash_block, const uint8_t *defaults, int wd_reset, uint32_t now_ms) {
    xy2_t *c = calloc(1, sizeof *c);
    if (flash_block) memcpy(flash, flash_block, XY2_LIMITS_SIZE);
    else memset(flash, 0xFF, sizeof flash);
    flash_written = flash_fail = 0;
    xy2_init(c, flash_block, defaults, wd_reset != 0, 0xC0DE0549u, now_ms);
    return c;
}
void t_free(xy2_t *c) { free(c); }
size_t t_sizeof(void) { return sizeof(xy2_t); }
size_t t_max_frame(void) { return XY2_MAX_FRAME; }
const uint8_t *t_flash(void) { return flash; }
int t_flash_written(void) { return flash_written; }
void t_flash_fail(int f) { flash_fail = f; }
int t_gate_allowed(void) { return gate_allowed; }
int t_gate_changes(void) { return gate_changes; }

int t_list_valid(const xy2_t *c, int i) { return c->list_valid[i]; }
uint32_t t_list_n(const xy2_t *c, int i) { return c->list_n[i]; }
const xy2_rec_t *t_list_ptr(const xy2_t *c, int i) { return c->list[i]; }
int t_building(const xy2_t *c, int i) { return c->building[i]; }
int t_armed(const xy2_t *c) { return c->armed; }
int t_fault(const xy2_t *c) { return c->fault; }
int t_run_list(const xy2_t *c) { return c->run_list; }
int t_state(const xy2_t *c) { return c->ex.state; }
void t_pos(const xy2_t *c, int32_t *x, int32_t *y) { *x = c->x; *y = c->y; }
void t_cfg(const xy2_t *c, xy2_config_t *k) { *k = c->cfg; }
int t_corr_enabled(const xy2_t *c) { return c->corr_enabled; }
uint16_t t_rx_errors(const xy2_t *c) { return c->rx_errors; }
uint32_t t_far_max(void) { return XY2_FAR; }

int t_check_list(const xy2_rec_t *r, uint32_t n, const uint8_t *limits_raw, uint8_t bed, uint32_t *index) {
    xy2_limits_t l;
    if (!xy2_limits_decode(limits_raw, &l)) return -1;
    return xy2_check_list(r, n, &l, bed, index);
}
int t_limits_ok(const uint8_t *raw) {
    xy2_limits_t l;
    return xy2_limits_decode(raw, &l);
}

/* Run n frames of core 1; copy the list's frames (in_list) into buf (up to cap). Returns how many list frames ran. */
/* n STATUS frames from the head, all `raw`, as core 1's loop hands them over on the Pico. */
void t_head_rx(xy2_t *c, uint32_t raw, uint32_t n) {
    while (n--) xy2_head_rx(c, raw);
}

uint32_t t_run(xy2_t *c, uint32_t n, xy2_frame_t *buf, uint32_t cap) {
    uint32_t k = 0;
    for (uint32_t i = 0; i < n; i++) {
        xy2_frame_t f;
        xy2_next_frame(c, &f);
        if (f.in_list) {
            if (buf && k < cap) buf[k] = f;
            k++;
        }
    }
    return k;
}

/* One idle or list frame, and its PIO words. */
void t_frame_words(xy2_t *c, xy2_frame_t *f, uint32_t words[XY2_PACKED_WORDS]) {
    xy2_next_frame(c, f);
    xy2_pack(f, c->cfg.parity_data_only, words);
}
