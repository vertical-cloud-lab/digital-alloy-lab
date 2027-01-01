// The screw piston's firmware on a PC: steppiston.ino itself, compiled against Arduino.h's stand-in, with a model of
// what its pins lead to. tests/test_steppiston_host.py drives it over stdin and stdout, with the PC's own driver
// (ftctl/hw/stepdir.py's StepDirAxis) on the other end.
//
// The model, in um from the home switch's nominal edge, up positive:
//   - a pulse on STEP moves the platen 1 um in DIR's direction (HIGH is up) while K8 is in and the driver enabled;
//   - the home switch is active at or below `trip`, which the test moves between homes (the switch's repeatability);
//   - STAGES_ON follows K8; ALM and the over-travel switch are quiet;
//   - the AS5311 sends 12 position bits (a 2 mm pole pair in 4096), OCF, COF, LIN, MagINC, MagDEC and even parity.
//     With `scale 0` it sends OCF low (not ready), which the firmware reads as unreadable.
//
// Commands on stdin, one a line; each answers one line:
//   > <text>      a line to the firmware; time runs until it answers      -> < <its reply>
//   run <ms>      let time pass                                           -> ok
//   k8 <0|1>      K8 out or in                                            -> ok
//   trip <um>     where the home switch trips                             -> ok
//   push <um>     move the platen by hand at 20 mm/s (it sinks unpowered) -> ok
//   jump <um>     move it at once, between two readings of the scale      -> ok
//   scale <0|1>   the scale unreadable or readable                        -> ok
//   stuck <0|1>   the home switch reads on wherever the platen is         -> ok
//   spike <us>    the home input reads on for this long from now (noise)  -> ok
//   true          where the platen really is                              -> true <um>
#include <Arduino.h>

#include <cmath>
#include <deque>
#include <iostream>
#include <string>

#include "../../firmware/steppiston/steppiston.ino"

static struct {
  double true_um = 5000.0, trip_um = 0.0;
  bool k8 = true, scale_ok = true, stuck = false;
  int pin[64] = {0};
  uint32_t word = 0;
  int bit = 0, do_bit = 0;
  uint64_t us = 0, spike_until = 0;
  std::deque<char> rx;
  std::deque<std::string> tx;
} W;

HostSerial Serial;
int HostSerial::available() { return (int)W.rx.size(); }
int HostSerial::read() { char c = W.rx.front(); W.rx.pop_front(); return c; }
void HostSerial::println(const char *s) { W.tx.push_back(s); }
uint32_t micros() { return (uint32_t)W.us; }
uint32_t millis() { return (uint32_t)(W.us / 1000); }

static bool driverOn() { return W.k8 && W.pin[PIN_ENA] == (ENA_ACTIVE_DISABLES ? LOW : HIGH); }

void digitalWriteFast(int pin, int v) {
  if (pin == PIN_STEP && v == HIGH && W.pin[pin] == LOW && driverOn())
    W.true_um += (W.pin[PIN_DIR] == HIGH ? 1.0 : -1.0);
  if (pin == PIN_CSN && v == LOW && W.pin[pin] == HIGH) {        // the chip latches its word as CSn falls
    long raw = (long)std::floor(W.true_um * 4096.0 / 2000.0) % 4096;
    if (raw < 0) raw += 4096;
    uint32_t d = ((uint32_t)raw << 6) | ((W.scale_ok ? 1u : 0u) << 5);
    d |= (uint32_t)(__builtin_popcount(d >> 1) & 1);
    W.word = d;
    W.bit = 0;
  }
  if (pin == PIN_CLK && v == HIGH && W.pin[pin] == LOW) {        // a bit on each rising edge, the first one first
    W.do_bit = (W.word >> (17 - W.bit)) & 1;
    W.bit++;
  }
  W.pin[pin] = v;
}

int digitalReadFast(int pin) {
  if (pin == PIN_ALM) return ALM_ACTIVE_LOW ? HIGH : LOW;
  if (pin == PIN_HOME)
    return (((W.true_um <= W.trip_um) || W.stuck || W.us < W.spike_until) == (HOME_ACTIVE_HIGH == 1)) ? HIGH : LOW;
  if (pin == PIN_OT) return LOW;
  if (pin == PIN_STAGES) return (W.k8 == (STAGES_ACTIVE_HIGH == 1)) ? HIGH : LOW;
  if (pin == PIN_DO) return W.do_bit;
  return W.pin[pin];
}

static void step() {              // 10 us: the step timer, then the main loop (which on the Teensy runs far oftener)
  W.us += TICK_US;
  stepTimer.fn();
  loop();
}

static void run_ms(double ms) {
  for (long n = (long)(ms * 1000.0 / TICK_US); n > 0; n--) step();
}

int main() {
  setup();
  std::string in;
  while (std::getline(std::cin, in)) {
    if (in.rfind("> ", 0) == 0) {
      for (char c : in.substr(2)) W.rx.push_back(c);
      W.rx.push_back('\n');
      W.tx.clear();
      for (int n = 0; W.tx.empty() && n < 100000; n++) step();
      std::cout << "< " << (W.tx.empty() ? "(no answer)" : W.tx.front()) << std::endl;
    } else if (in.rfind("run ", 0) == 0) {
      run_ms(atof(in.c_str() + 4));
      std::cout << "ok" << std::endl;
    } else if (in.rfind("k8 ", 0) == 0) {
      W.k8 = atoi(in.c_str() + 3) != 0;
      std::cout << "ok" << std::endl;
    } else if (in.rfind("trip ", 0) == 0) {
      W.trip_um = atof(in.c_str() + 5);
      std::cout << "ok" << std::endl;
    } else if (in.rfind("push ", 0) == 0) {              // at 20 mm/s, time running: the scale is read as it goes
      double um = atof(in.c_str() + 5);
      long n = (long)(std::fabs(um) / 0.2) + 1;
      for (long i = 0; i < n; i++) { W.true_um += um / n; step(); }
      std::cout << "ok" << std::endl;
    } else if (in.rfind("jump ", 0) == 0) {              // at once, between two readings of the scale
      W.true_um += atof(in.c_str() + 5);
      std::cout << "ok" << std::endl;
    } else if (in.rfind("scale ", 0) == 0) {
      W.scale_ok = atoi(in.c_str() + 6) != 0;
      std::cout << "ok" << std::endl;
    } else if (in.rfind("stuck ", 0) == 0) {
      W.stuck = atoi(in.c_str() + 6) != 0;
      std::cout << "ok" << std::endl;
    } else if (in.rfind("spike ", 0) == 0) {
      W.spike_until = W.us + (uint64_t)atof(in.c_str() + 6);
      std::cout << "ok" << std::endl;
    } else if (in == "true") {
      std::cout << "true " << W.true_um << std::endl;
    } else {
      std::cout << "?" << std::endl;
    }
  }
  return 0;
}
