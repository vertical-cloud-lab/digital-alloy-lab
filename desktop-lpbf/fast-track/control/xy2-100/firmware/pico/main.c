/* The XY2-100 controller's firmware on the Pico 2 (RP2350), on issue 551's board (scan-controller/design/spec.md §2,
 * §3, §3a). This file is the platform: pins, PIO, DMA, USB, flash, the watchdogs. The rules are in ../core/xy2_core.c,
 * which the host tests check against the Python reference.
 *
 * Core 0: USB packets (xy2_handle_frame), the 1 ms poll of the board's inputs (xy2_poll), the firmware heartbeat on
 *         GP9 and the RP2350 watchdog, both fed only while core 1's frames advance.
 * Core 1: the frames. It fills blocks of 16 frames (160 us) with xy2_next_frame and xy2_pack, up to 4 blocks ahead
 *         (640 us), and a DMA interrupt on core 1 hands each block to two DMA channels the moment the last one ends:
 *         5 words a frame to the XY2-100 state machine and 1 word a frame (the DAC code and the marker) to the DAC's.
 *         So a slow call (a long run of records with no frames, a cache miss) costs slack, not a frame; and when the
 *         blocks do run out the DMA stops and the PIO stalls with SYNC low, which drops the gate in hardware (spec.md
 *         §3). It never replays an old block.
 *
 * Pin map (spec.md §2): GP0 PERMIT (in), GP1 SERVICE (in, low = JP1 fitted), GP2 CLK, GP3 SYNC, GP4 X, GP5 Y, GP6 Z
 * (PIO out), GP7 STATUS (PIO in), GP8 GATE_REQ (PIO out, active high by the board's parts: no polarity setting),
 * GP9 WD_HB (out), GP10/11/13 DAC SCLK/DIN//SYNC (PIO; the board routes them to SPI1's pins, which the PIO can drive
 * as well), GP12 LASER_PG (in), GP14 ARM read-back (in), GP15 AUX1 marker (PIO out), GP20 HOST_OK (in),
 * GP22/26/27/28 IN1-IN4 (in, active low; IN4 isn't read: it feeds permit P2). Wi-Fi: none.
 *
 * None of this has run on the board, which isn't built yet. It compiles for the RP2350 (README §5), and the PIO
 * programs are checked in simulation (../test/pio_sim.py); the core under it is held to the Python reference.
 */
#include <string.h>

#include "hardware/clocks.h"
#include "hardware/dma.h"
#include "hardware/flash.h"
#include "hardware/gpio.h"
#include "hardware/irq.h"
#include "hardware/pio.h"
#include "hardware/sync.h"
#include "hardware/watchdog.h"
#include "pico/flash.h"
#include "pico/multicore.h"
#include "pico/stdio/driver.h"
#include "pico/stdio_usb.h"
#include "pico/stdlib.h"

#include "limits_default.h"
#include "xy2_100.pio.h"
#include "xy2_core.h"

enum {
    PIN_PERMIT = 0, PIN_SERVICE = 1, PIN_CLK = 2, PIN_SYNC = 3, PIN_STATUS = 7, PIN_GATE = 8, PIN_HB = 9,
    PIN_DAC_SCK = 10, PIN_DAC_DIN = 11, PIN_LASER_PG = 12, PIN_DAC_SYNC = 13, PIN_ARM = 14, PIN_AUX1 = 15,
    PIN_HOST_OK = 20, PIN_IN1 = 22, PIN_IN2 = 26, PIN_IN3 = 27,
};
#define WATCHDOG_MS 100
#define WATCHDOG_FLASH_MS 2000                                     /* a sector erase can take 400 ms at worst */
#define LIMITS_OFFSET (PICO_FLASH_SIZE_BYTES - FLASH_SECTOR_SIZE) /* the last 4 KiB sector */
#define BLK_FRAMES 16
#define NBLK 4
#ifndef XY2_BUILD_ID
#define XY2_BUILD_ID 0
#endif

static xy2_t ctl; /* ~426 KB: the two lists, the correction table, the frame ring */
static PIO pio = pio0;
static uint sm_xy, sm_dac;
static volatile uint32_t core1_frames;
static volatile uint32_t gate_off_frames; /* core1_frames when the gate was last forced off */
static volatile bool power_zero = true;   /* the gate is forced off: frames carry DAC code 0 */
static uint32_t dac_blk[NBLK][BLK_FRAMES];

/* ------------------------------------------------------------------------------------------------ platform hooks */
void xy2_plat_gate_allow(bool allow) {
    if (!allow) {
        gpio_set_outover(PIN_GATE, GPIO_OVERRIDE_LOW); /* GP8 low at the pad, ahead of any frames already queued */
        gate_off_frames = core1_frames;
        power_zero = true; /* core 1 makes code 0 from now; the queued blocks lose their codes (markers stay) */
        for (int b = 0; b < NBLK; b++)
            for (int i = 0; i < BLK_FRAMES; i++) dac_blk[b][i] &= 0xFFu;
        return; /* the DAC reaches 0 V once the DAC FIFO's few words have gone: within about 50 us */
    }
    /* Only EXECUTE allows the gate, after its checks. Blocks queued before the gate went off can still carry a stopped
     * list's gate bits: let them go out first. Once core 1 has made 2 x NBLK more blocks, every block that was queued
     * has been sent (at most 1.3 ms; a host can't get from a stop to EXECUTE that fast: a fault reset, ARM and a list
     * upload). If core 1 has hung this never returns, and the watchdog, which only core 1's frames feed, resets the
     * chip. */
    while (core1_frames - gate_off_frames < 2u * NBLK * BLK_FRAMES) tight_loop_contents();
    power_zero = false;
    gpio_set_outover(PIN_GATE, GPIO_OVERRIDE_NORMAL);
}

static void flash_write_cb(void *p) {
    flash_range_erase(LIMITS_OFFSET, FLASH_SECTOR_SIZE);
    flash_range_program(LIMITS_OFFSET, (const uint8_t *)p, FLASH_PAGE_SIZE);
}

bool xy2_plat_flash_write_limits(const uint8_t block[XY2_LIMITS_SIZE]) {
    static uint8_t page[FLASH_PAGE_SIZE];
    memset(page, 0xFF, sizeof page);
    memcpy(page, block, XY2_LIMITS_SIZE);
    /* Pauses core 1 (multicore lockout) and the interrupts for the erase, ~50 ms: the frames stop, the PIO stalls, the
     * heartbeat stops. The core allows this only disarmed and idle, with the SERVICE jumper fitted. */
    watchdog_enable(WATCHDOG_FLASH_MS, true);
    int rc = flash_safe_execute(flash_write_cb, page, 500);
    watchdog_enable(WATCHDOG_MS, true);
    if (rc != PICO_OK) return false;
    return memcmp((const void *)(XIP_BASE + LIMITS_OFFSET), block, XY2_LIMITS_SIZE) == 0;
}

/* ------------------------------------------------------------------------------------------------ inputs */
static xy2_inputs_t read_inputs(void) {
    xy2_inputs_t in;
    in.permit = gpio_get(PIN_PERMIT);
    in.service = !gpio_get(PIN_SERVICE);
    in.laser_pg = gpio_get(PIN_LASER_PG);
    in.hw_arm = gpio_get(PIN_ARM);
    in.host_ok = gpio_get(PIN_HOST_OK);
    in.o2_ok = !gpio_get(PIN_IN1);
    in.valve_open = !gpio_get(PIN_IN2);
    in.safety_ok = !gpio_get(PIN_IN3);
    in.head_status = ctl.head_raw;
    return in;
}

/* ------------------------------------------------------------------------------------------------ core 1 */
static uint32_t xy_blk[NBLK][BLK_FRAMES * XY2_PACKED_WORDS];
static volatile uint8_t blk_full[NBLK]; /* filled by core 1's loop, emptied when the DMA has sent it */
static volatile uint8_t blk_list[NBLK]; /* the block holds a list's frames */
static volatile uint8_t out_blk;        /* the block the DMA is sending, or the next one it needs */
static volatile bool stalled = true;    /* the DMA has stopped (or never started): core 1's loop restarts it */
static volatile bool stalled_in_list;   /* ... and the last block it sent was a list's */
static uint ch_xy, ch_dac;

static inline void __not_in_flash_func(send_block)(uint8_t b) {
    /* the DAC's words first, so each frame's word is in its FIFO before the frame's first XY2 word */
    dma_channel_transfer_from_buffer_now(ch_dac, dac_blk[b], BLK_FRAMES);
    dma_channel_transfer_from_buffer_now(ch_xy, xy_blk[b], BLK_FRAMES * XY2_PACKED_WORDS);
}

static void __not_in_flash_func(dma_isr)(void) {
    dma_hw->ints1 = 1u << ch_xy;
    uint8_t b = out_blk;
    bool was_list = blk_list[b];
    blk_full[b] = 0;
    b = (uint8_t)((b + 1) % NBLK);
    out_blk = b;
    if (blk_full[b]) {
        send_block(b);
    } else {
        stalled_in_list = was_list;
        stalled = true; /* the PIO runs dry after its FIFO: SYNC stays low, the board drops the gate in 30 us */
    }
}

static void __not_in_flash_func(core1_main)(void) {
    multicore_lockout_victim_init(); /* so core 0 can pause it for a flash write */
    dma_channel_set_irq1_enabled(ch_xy, true);
    irq_set_exclusive_handler(DMA_IRQ_1, dma_isr);
    irq_set_enabled(DMA_IRQ_1, true); /* in core 1's NVIC: the handler runs here */
    const uint32_t stall_bit = 1u << (PIO_FDEBUG_TXSTALL_LSB + sm_xy);
    xy2_frame_t f;
    uint8_t w = 0;
    for (;;) {
        while (blk_full[w]) { /* all blocks queued: keep the head's status fresh while the DMA works */
            while (!pio_sm_is_rx_fifo_empty(pio, sm_xy)) ctl.head_raw = pio_sm_get(pio, sm_xy) & 0xFFFFFu;
        }
        bool in_list = false;
        for (int i = 0; i < BLK_FRAMES; i++) {
            xy2_next_frame(&ctl, &f);
            xy2_pack(&f, ctl.cfg.parity_data_only, &xy_blk[w][i * XY2_PACKED_WORDS]);
            dac_blk[w][i] = (power_zero ? 0u : (uint32_t)f.power << 8) | (uint32_t)(f.marker & 1u) << 7;
            in_list |= f.in_list;
        }
        core1_frames += BLK_FRAMES;
        uint32_t s = save_and_disable_interrupts();
        if (stalled) {
            /* the DMA stopped: was there a gap in the output (the PIO ran dry), and was it inside a list? A block
             * handed over within the FIFO's 8 us left no gap. */
            bool gap = (pio->fdebug & stall_bit) != 0;
            pio->fdebug = stall_bit;
            if (gap && stalled_in_list && (in_list || ctl.ex.state != XY2_EX_IDLE)) {
                /* end the list (core 0 latches the fault and disarms), the gate off now, and make this block again:
                 * it was made before the gap and must not go out after it */
                stalled_in_list = false;
                restore_interrupts(s);
                xy2_plat_gate_allow(false);
                xy2_underrun(&ctl, true);
                continue;
            }
            stalled = false;
            stalled_in_list = false;
            blk_list[w] = in_list;
            blk_full[w] = 1;
            out_blk = w;
            send_block(w); /* start (or restart) the stream with this block */
        } else {
            blk_list[w] = in_list;
            blk_full[w] = 1; /* the DMA interrupt sends it after the blocks ahead of it */
        }
        restore_interrupts(s);
        w = (uint8_t)((w + 1) % NBLK);
    }
}

static void dma_init(void) {
    ch_xy = (uint)dma_claim_unused_channel(true);
    ch_dac = (uint)dma_claim_unused_channel(true);
    dma_channel_config c = dma_channel_get_default_config(ch_xy);
    channel_config_set_transfer_data_size(&c, DMA_SIZE_32);
    channel_config_set_read_increment(&c, true);
    channel_config_set_write_increment(&c, false);
    channel_config_set_dreq(&c, pio_get_dreq(pio, sm_xy, true));
    dma_channel_configure(ch_xy, &c, &pio->txf[sm_xy], NULL, 0, false);
    c = dma_channel_get_default_config(ch_dac);
    channel_config_set_transfer_data_size(&c, DMA_SIZE_32);
    channel_config_set_read_increment(&c, true);
    channel_config_set_write_increment(&c, false);
    channel_config_set_dreq(&c, pio_get_dreq(pio, sm_dac, true));
    dma_channel_configure(ch_dac, &c, &pio->txf[sm_dac], NULL, 0, false);
}

/* ------------------------------------------------------------------------------------------------ core 0 */
static uint32_t hb_last_frames, hb_last_ms;
static bool hb_level;

/* Every millisecond (and from inside a long LIST_END walk or CRC): the inputs, the poll, the heartbeat and the
 * watchdog. The heartbeat and the watchdog are fed only if core 1's frames advanced, so either core hanging drops
 * HB_OK (the gate, in about 5 ms) and resets the chip (100 ms). */
static void tick(void) {
    uint32_t now = to_ms_since_boot(get_absolute_time());
    if (now == hb_last_ms) return;
    hb_last_ms = now;
    xy2_inputs_t in = read_inputs();
    xy2_poll(&ctl, now, &in);
    uint32_t fr = core1_frames;
    if (fr != hb_last_frames) {
        hb_last_frames = fr;
        hb_level = !hb_level;
        gpio_put(PIN_HB, hb_level);
        watchdog_update();
    }
}

static void pins_init(void) {
    const uint ins[] = {PIN_PERMIT, PIN_SERVICE, PIN_LASER_PG, PIN_ARM, PIN_HOST_OK, PIN_IN1, PIN_IN2, PIN_IN3};
    for (unsigned i = 0; i < sizeof ins / sizeof ins[0]; i++) {
        gpio_init(ins[i]);
        gpio_set_dir(ins[i], GPIO_IN);
        gpio_disable_pulls(ins[i]); /* the board has its own pull-ups and series resistors */
    }
    /* GATE_REQ: forced low at the pad before the PIO owns it (the board's 100 k pull-down holds it through reset) */
    gpio_init(PIN_GATE);
    gpio_set_outover(PIN_GATE, GPIO_OVERRIDE_LOW);
    gpio_init(PIN_HB);
    gpio_set_dir(PIN_HB, GPIO_OUT);
    gpio_put(PIN_HB, 0);
}

int main(void) {
    bool wd_reset = watchdog_caused_reboot();
    pins_init();
    stdio_usb_init(); /* CDC only: no reset interface, no 1200-baud reset (CMakeLists.txt) */
    xy2_init(&ctl, (const uint8_t *)(XIP_BASE + LIMITS_OFFSET), xy2_limits_default, wd_reset, XY2_BUILD_ID,
             to_ms_since_boot(get_absolute_time()));
    xy2_yield_fn = tick;

    float div = (float)clock_get_hz(clk_sys) / 30e6f; /* 5 at the default 150 MHz */
    sm_xy = (uint)pio_claim_unused_sm(pio, true);
    sm_dac = (uint)pio_claim_unused_sm(pio, true);
    uint off_xy = pio_add_program(pio, &xy2_100_program);
    uint off_dac = pio_add_program(pio, &dac8551_program);
    xy2_100_program_init(pio, sm_xy, off_xy, PIN_CLK, PIN_SYNC, PIN_STATUS, div);
    dac8551_program_init(pio, sm_dac, off_dac, PIN_DAC_SCK, PIN_DAC_DIN, PIN_DAC_SYNC, PIN_AUX1, div);
    dma_init();
    pio_enable_sm_mask_in_sync(pio, 1u << sm_xy | 1u << sm_dac); /* both wait: the XY2 FIFO is empty */
    multicore_launch_core1(core1_main);
    watchdog_enable(WATCHDOG_MS, true);

    static uint8_t rx[XY2_MAX_FRAME], tx[XY2_MAX_FRAME];
    size_t n = 0;
    bool overflow = false;
    for (;;) {
        char buf[64];
        int got = stdio_usb.in_chars(buf, sizeof buf); /* the driver itself: no CR/LF translation */
        for (int i = 0; i < got; i++) {
            uint8_t b = (uint8_t)buf[i];
            if (b != 0) {
                if (n < sizeof rx) rx[n++] = b;
                else overflow = true;
                continue;
            }
            if (overflow) {
                ctl.rx_errors++;
            } else if (n) {
                xy2_inputs_t in = read_inputs();
                size_t m = xy2_handle_frame(&ctl, rx, n, tx, sizeof tx, to_ms_since_boot(get_absolute_time()), &in);
                if (m) stdio_usb.out_chars((const char *)tx, (int)m); /* drops it after 2 ms if not read */
                tick();
            }
            n = 0;
            overflow = false;
        }
        tick();
    }
}
