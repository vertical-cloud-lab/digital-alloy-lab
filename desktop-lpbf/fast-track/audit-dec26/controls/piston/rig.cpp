// The audit's rig for PR 510's steppiston.ino (issue 666): the sketch itself, built with g++ against shim/Arduino.h,
// on a simulated clock, with a model of what is behind its pins. Nothing here is copied from the sketch: it is
// #included from PR 510's checkout at build time (-DSKETCH=...).
//
//   script mode (default): commands on stdin, the sketch's replies and the rig's counts on stdout
//   pty mode (--pty):      real time; the sketch's Serial is a pseudo-terminal that the real host driver opens
//
// The model behind the pins:
//   - the driver: a step on each rising edge of pin 2, up when pin 3 is high, lost while pin 4 says "free the motor"
//     (ENA high, as the sketch's ENA_ACTIVE_DISABLES 1). A hard stop below `floor` and above `ceil`: pulses into it
//     don't move the screw; after `alm_after` of them the driver raises ALM (its position-error limit; a setting).
//   - the switches: 24 V PNP. Home (pin 6) high when the platen is at or below `home_at`. Over-travel (pin 7):
//     normally open (high at or above `ot_at`) or, with ot_nc 1, normally closed (low there, high elsewhere).
//     A broken wire reads low (the divider's 3.3k pulls the pin down).
//   - ALM (pin 5): low on alarm, or with alm_nc 1 low while healthy and high on alarm (the CL42T data sheet's
//     default); a broken wire reads high (the pull-up).
//   - the AS5311: 12 bits a 2 mm pole pair, read from the true position.
// Time: every shim call costs a few ns, a pass of loop() 1 us; the 10 us timer preempts loop() wherever the sketch
// waits or touches a pin with interrupts on, and is held off (then runs late) while they are off.
#include <deque>
#include <string>
#include <vector>
#include <fcntl.h>
#include <signal.h>
#include <termios.h>
#include <time.h>
#include <unistd.h>

#include "Arduino.h"

static uint64_t now_ns = 0, next_tick_ns = 0;
static void (*isr_fn)() = nullptr;
static uint64_t isr_period_ns = 0;
static bool irq_on = true, in_isr = false;

static int out_level[64];
static long long phys = 3000;            // the screw's true position, pulses (1 um each), in the world's frame
static long long home_at = 0, ot_at = 20500, floor_at = -1000000000LL, ceil_at = 1000000000LL, alm_after = 4000;
static bool home_broken = false, ot_broken = false, ot_nc = false, alm_broken = false, alm_world = false;
static bool alm_forced = false, alm_nc = false, dir_rev = false;
static long long scale_glitch = 0;      // this many of the next scale frames come with a wrong parity bit
static long long stall = 0;

struct Stats {
  long long steps_up = 0, steps_dn = 0, lost_disabled = 0, into_stop = 0;
  uint64_t min_high = ~0ull, min_low = ~0ull, min_dir_setup = ~0ull, min_period = ~0ull;
  uint64_t t_rise = 0, t_fall = 0, t_dir = 0, t_last_step = 0, t_last_rx = 0, t_first_step = 0;
  bool any_rise = false, any_fall = false;
} st;

static std::deque<char> rx;
static int pty_fd = -1;
static bool pty_mode = false, quiet = false;
static std::string last_reply;
static long long n_replies = 0;

static void advance(uint64_t ns) {
  uint64_t end = now_ns + ns;
  while (irq_on && !in_isr && isr_fn && next_tick_ns <= end) {
    if (now_ns < next_tick_ns) now_ns = next_tick_ns;
    next_tick_ns += isr_period_ns;
    in_isr = true;
    now_ns += 150;                       // interrupt entry
    isr_fn();
    in_isr = false;
    if (end < now_ns) end = now_ns;
  }
  if (now_ns < end) now_ns = end;
}

void pinMode(int, int) { advance(5); }

void digitalWriteFast(int pin, int level) {
  advance(5);
  int was = out_level[pin];
  out_level[pin] = level;
  if (pin == 3 && was != level) st.t_dir = now_ns;
  if (pin == 2 && !was && level) {       // a rising edge on STEP
    if (st.any_fall && now_ns - st.t_fall < st.min_low) st.min_low = now_ns - st.t_fall;
    if (st.any_rise && now_ns - st.t_rise < st.min_period) st.min_period = now_ns - st.t_rise;
    if (now_ns - st.t_dir < st.min_dir_setup) st.min_dir_setup = now_ns - st.t_dir;
    if (!st.any_rise) st.t_first_step = now_ns;
    st.t_rise = now_ns; st.any_rise = true; st.t_last_step = now_ns;
    int d = out_level[3] ? 1 : -1;
    if (dir_rev) d = -d;                 // the motor turns the other way (DIR_SIGN, SW5 or a coil pair swapped)
    if (out_level[4]) { st.lost_disabled++; return; }          // ENA high: the motor is free, the pulse is lost
    (d > 0 ? st.steps_up : st.steps_dn)++;
    long long to = phys + d;
    if (to < floor_at || to > ceil_at) {
      st.into_stop++;
      if (++stall >= alm_after) alm_world = true;
    } else {
      phys = to;
      stall = 0;
    }
  }
  if (pin == 2 && was && !level) {
    if (now_ns - st.t_rise < st.min_high) st.min_high = now_ns - st.t_rise;
    st.t_fall = now_ns; st.any_fall = true;
  }
}

// the AS5311's 18-bit word, shifted out a bit a clock
static uint32_t ssi_word = 0;
static int ssi_bit = 0, do_level = 0;
static void ssi_latch() {
  double um = (double)phys;              // 1 um a pulse
  long long counts = (long long)(um * 4096.0 / 2000.0);
  uint32_t raw = (uint32_t)(((counts % 4096) + 4096) % 4096);
  uint32_t w = (raw << 6) | (1u << 5);   // OCF 1, COF 0, LIN 0, MagINC 0, MagDEC 0
  if (__builtin_popcount(w >> 1) & 1) w |= 1;
  if (scale_glitch > 0) { scale_glitch--; w ^= 1; }
  ssi_word = w; ssi_bit = 17;
}
static void ssi_pins(int pin, int was, int level) {
  if (pin == 10 && was && !level) ssi_latch();
  if (pin == 13 && !was && level) { do_level = (ssi_word >> ssi_bit) & 1; if (ssi_bit > 0) ssi_bit--; }
}
static int prev_csn = 1, prev_clk = 1;

int digitalReadFast(int pin) {
  advance(5);
  if (out_level[10] != prev_csn) { ssi_pins(10, prev_csn, out_level[10]); prev_csn = out_level[10]; }
  if (out_level[13] != prev_clk) { ssi_pins(13, prev_clk, out_level[13]); prev_clk = out_level[13]; }
  switch (pin) {
    case 5: {
      if (alm_broken) return HIGH;
      bool fault = alm_world || alm_forced;
      return alm_nc ? (fault ? HIGH : LOW) : (fault ? LOW : HIGH);   // alm_nc: closed while healthy (the data sheet's default)
    }
    case 6: return home_broken ? LOW : (phys <= home_at ? HIGH : LOW);
    case 7: {
      if (ot_broken) return LOW;
      bool sensed = phys >= ot_at;
      return ot_nc ? (sensed ? LOW : HIGH) : (sensed ? HIGH : LOW);
    }
    case 12: return do_level;
  }
  return 0;
}

void delayMicroseconds(uint32_t us) { advance((uint64_t)us * 1000); }
void delayNanoseconds(uint32_t ns) {
  // the clock edges of the scale reach the model here
  if (out_level[10] != prev_csn) { ssi_pins(10, prev_csn, out_level[10]); prev_csn = out_level[10]; }
  if (out_level[13] != prev_clk) { ssi_pins(13, prev_clk, out_level[13]); prev_clk = out_level[13]; }
  advance(ns);
}
uint32_t micros() { advance(20); return (uint32_t)(now_ns / 1000); }
uint32_t millis() { advance(20); return (uint32_t)(now_ns / 1000000); }
void noInterrupts() { irq_on = false; }
void interrupts() { irq_on = true; advance(0); }

bool IntervalTimer::begin(void (*fn)(), int period_us) {
  isr_fn = fn; isr_period_ns = (uint64_t)period_us * 1000; next_tick_ns = now_ns + isr_period_ns;
  return true;
}

SerialShim Serial;
void SerialShim::begin(long) {}
int SerialShim::available() { advance(50); return (int)rx.size(); }
int SerialShim::read() { advance(50); if (rx.empty()) return -1; char c = rx.front(); rx.pop_front(); return (unsigned char)c; }
void SerialShim::println(const char *s) {
  advance(2000);
  if (pty_mode) {
    std::string o = std::string(s) + "\r\n";            // Teensyduino's println ends a line with CR LF
    if (write(pty_fd, o.data(), o.size()) < 0) {}
  } else {
    last_reply = s; n_replies++;
    if (!quiet) printf("< %s\n", s);
  }
}

#ifndef SKETCH
#error "build with -DSKETCH='\"/path/to/steppiston.ino\"'"
#endif
#include SKETCH

static void print_stats(FILE *f) {
  auto v = [](uint64_t x) { return x == ~0ull ? -1LL : (long long)x; };
  fprintf(f, "# {\"t_us\": %llu, \"phys\": %lld, \"fw_pos\": %ld, \"fw_target\": %ld, \"moving\": %d, \"home_phase\": %d, "
          "\"homed\": %d, \"enabled\": %d, \"err\": %d, \"alm_latched\": %d, \"ot_latched\": %d, \"ena_pin\": %d, "
          "\"dir_pin\": %d, \"steps_up\": %lld, \"steps_dn\": %lld, \"lost_disabled\": %lld, \"into_stop\": %lld, "
          "\"min_high_ns\": %lld, \"min_low_ns\": %lld, \"min_dir_setup_ns\": %lld, \"min_period_ns\": %lld, "
          "\"t_first_step_us\": %llu, \"t_last_step_us\": %llu, \"t_last_rx_us\": %llu, \"scale\": %ld, \"scale_ok\": %d}\n",
          (unsigned long long)(now_ns / 1000), phys, (long)pos, (long)target, (int)moving, (int)homePhase, (int)homed,
          (int)enabled, (int)err, (int)almLatched, (int)otLatched, out_level[4], out_level[3], st.steps_up,
          st.steps_dn, st.lost_disabled, st.into_stop, v(st.min_high), v(st.min_low), v(st.min_dir_setup),
          v(st.min_period), (unsigned long long)(st.t_first_step / 1000), (unsigned long long)(st.t_last_step / 1000),
          (unsigned long long)(st.t_last_rx / 1000), (long)(scaleAbs - scaleZero), (int)scaleOk);
  fflush(f);
}

static void pass() { loop(); advance(1000); }

static bool set_var(const std::string &k, long long v) {
  if (k == "phys") phys = v;
  else if (k == "home_at") home_at = v;
  else if (k == "ot_at") ot_at = v;
  else if (k == "floor") floor_at = v;
  else if (k == "ceil") ceil_at = v;
  else if (k == "alm_after") alm_after = v;
  else if (k == "home_broken") home_broken = v;
  else if (k == "ot_broken") ot_broken = v;
  else if (k == "ot_nc") ot_nc = v;
  else if (k == "alm_broken") alm_broken = v;
  else if (k == "alm_nc") alm_nc = v;
  else if (k == "dir_rev") dir_rev = v;
  else if (k == "scale_glitch") scale_glitch = v;
  else if (k == "alm") { alm_forced = v; if (!v) { alm_world = false; stall = 0; } }
  else return false;
  return true;
}

static volatile sig_atomic_t quit = 0;
static void on_term(int) { quit = 1; }

static uint64_t real_ns() {
  timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
  return (uint64_t)ts.tv_sec * 1000000000ull + ts.tv_nsec;
}

int main(int argc, char **argv) {
  const char *log_path = nullptr;
  double seconds = 30.0;
  for (int i = 1; i < argc; i++) {
    std::string a = argv[i];
    if (a == "--pty") pty_mode = true;
    else if (a == "--log" && i + 1 < argc) log_path = argv[++i];
    else if (a == "--seconds" && i + 1 < argc) seconds = atof(argv[++i]);
    else if (a.rfind("--", 0) == 0 && i + 1 < argc && set_var(a.substr(2), atoll(argv[i + 1]))) i++;
    else { fprintf(stderr, "unknown argument %s\n", argv[i]); return 2; }
  }
  for (int &l : out_level) l = 0;
  out_level[10] = out_level[13] = 1;

  if (!pty_mode) {
    setup();
    char buf[512];
    while (fgets(buf, sizeof buf, stdin)) {
      std::string s(buf);
      while (!s.empty() && (s.back() == '\n' || s.back() == '\r')) s.pop_back();
      if (s.empty() || s[0] == '#') continue;
      if (s.rfind("> ", 0) == 0 || s == ">") { std::string t = s.size() > 2 ? s.substr(2) : ""; for (char c : t) rx.push_back(c); rx.push_back('\n'); st.t_last_rx = now_ns; }
      else if (s.rfind(">crlf ", 0) == 0) { for (char c : s.substr(6)) rx.push_back(c); rx.push_back('\r'); rx.push_back('\n'); st.t_last_rx = now_ns; }
      else if (s.rfind(">cr ", 0) == 0) { for (char c : s.substr(4)) rx.push_back(c); rx.push_back('\r'); st.t_last_rx = now_ns; }
      else if (s.rfind(">hex ", 0) == 0) {
        std::string h = s.substr(5);
        for (size_t i = 0; i + 1 < h.size(); i += 2) rx.push_back((char)strtol(h.substr(i, 2).c_str(), nullptr, 16));
        st.t_last_rx = now_ns;
      }
      else if (s.rfind("run ", 0) == 0) { uint64_t end = now_ns + strtoull(s.c_str() + 4, nullptr, 10) * 1000; while (now_ns < end) pass(); }
      else if (s.rfind("idle ", 0) == 0) {
        uint64_t t0 = now_ns, end = now_ns + strtoull(s.c_str() + 5, nullptr, 10) * 1000;
        pass(); pass();
        while (now_ns < end && (moving || homePhase != H_IDLE || !rx.empty())) pass();
        printf("# idle %s after_us %llu\n", (moving || homePhase != H_IDLE) ? "TIMEOUT" : "ok", (unsigned long long)((now_ns - t0) / 1000));
      }
      else if (s.rfind("poll ", 0) == 0) {       // as the host does while it waits: a "?" every period, until idle
        unsigned long long period = 0, maxus = 0;
        sscanf(s.c_str() + 5, "%llu %llu", &period, &maxus);
        uint64_t t0 = now_ns, end = now_ns + maxus * 1000, next = now_ns + period * 1000;
        bool was_quiet = quiet; quiet = true;
        pass(); pass();
        while (now_ns < end && (moving || homePhase != H_IDLE || !rx.empty())) {
          if (now_ns >= next) { next += period * 1000; rx.push_back('?'); rx.push_back('\n'); st.t_last_rx = now_ns; }
          pass();
        }
        quiet = was_quiet;
        printf("# poll %s after_us %llu\n", (moving || homePhase != H_IDLE) ? "TIMEOUT" : "ok", (unsigned long long)((now_ns - t0) / 1000));
      }
      else if (s.rfind("quiet ", 0) == 0) quiet = atoi(s.c_str() + 6) != 0;
      else if (s.rfind("set ", 0) == 0) {
        char k[64]; long long v;
        if (sscanf(s.c_str() + 4, "%63s %lld", k, &v) != 2 || !set_var(k, v)) printf("# bad set: %s\n", s.c_str());
      }
      else if (s == "stats") print_stats(stdout);
      else if (s == "zero") { long long keep_up = 0; (void)keep_up; st = Stats(); st.t_dir = 0; }
      else if (s == "boot") {                    // the pins as setup() left them, right after it returns
        printf("# boot ena_pin %d step_pin %d dir_pin %d enabled %d homed %d pos %ld\n", out_level[4], out_level[2], out_level[3], (int)enabled, (int)homed, (long)pos);
      }
      else printf("# unknown: %s\n", s.c_str());
      fflush(stdout);
    }
    return 0;
  }

  // pty mode: real time
  signal(SIGTERM, on_term);
  signal(SIGINT, on_term);
  pty_fd = posix_openpt(O_RDWR | O_NOCTTY);
  if (pty_fd < 0 || grantpt(pty_fd) || unlockpt(pty_fd)) { perror("pty"); return 1; }
  const char *slave = ptsname(pty_fd);
  int keep = open(slave, O_RDWR | O_NOCTTY);     // held open, so the port outlives each host program
  termios tio;
  tcgetattr(keep, &tio); cfmakeraw(&tio); tcsetattr(keep, TCSANOW, &tio);
  fcntl(pty_fd, F_SETFL, fcntl(pty_fd, F_GETFL) | O_NONBLOCK);
  printf("%s\n", slave); fflush(stdout);
  FILE *lg = log_path ? fopen(log_path, "w") : nullptr;
  setup();
  uint64_t r0 = real_ns(), next_poll = 0, next_log = 0, end = (uint64_t)(seconds * 1e9);
  while (!quit && now_ns < end) {
    pass();
    if (now_ns >= next_poll) {
      next_poll = now_ns + 100000;
      char b[256];
      ssize_t n = read(pty_fd, b, sizeof b);
      if (n > 0) { for (ssize_t i = 0; i < n; i++) rx.push_back(b[i]); st.t_last_rx = now_ns; }
      uint64_t real = real_ns() - r0;
      while (now_ns > real + 200000) { usleep(100); real = real_ns() - r0; }
    }
    if (lg && now_ns >= next_log) {
      next_log = now_ns + 20000000;
      fprintf(lg, "%llu %lld %ld %d %d %d %d %lld\n", (unsigned long long)(now_ns / 1000000), phys, (long)pos, (int)moving,
              (int)err, out_level[4], (int)homed, st.steps_up + st.steps_dn);
      fflush(lg);
    }
  }
  print_stats(stdout);
  if (lg) fclose(lg);
  return 0;
}
