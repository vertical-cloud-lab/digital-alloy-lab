// FT-1's BYU-built screw piston: step and direction for a StepperOnline CL42T V4.1, on a Teensy 4.1
// (issue 490's follow-up for the $35,000 cap, issue 544; budget-35k adds A07-A16).
//
// The PC's side is control/ftctl/hw/stepdir.py, which also holds a Python model of this program (FakeController)
// that the tests and the simulation run against. Keep the two in step: the protocol is in that module's docstring.
//
// NOT YET RUN ON HARDWARE, and not compiled in CI. Build it with Teensyduino (Arduino IDE 2, board "Teensy 4.1",
// USB type "Serial"). Before the first move, check on the bench, with the motor off the screw:
//   - the CL42T's input levels (its manual: 5 V, or 24 V with the resistors or the switch it calls for) and that the
//     74AHCT125 buffer (5 V) gives clean edges at 10 kHz;
//   - which way ENA works: on most StepperOnline drivers an energized ENA frees the motor (ENA_ACTIVE_DISABLES 1);
//   - which way ALM works: its opto output closed on alarm pulls the input low (ALM_ACTIVE_LOW 1); set the driver's
//     position-error alarm limit with StepperOnline's tuning software;
//   - DIR_SIGN so that a positive move raises the platen, and SCALE_SIGN so the scale counts up with it;
//   - each switch's level at the pin (24 V PNP through 24k / 3.0k: about 2.7 V at 24.0 V) and HOME_ACTIVE_HIGH;
//   - STAGES_ON (pin 8): about 2.6 V with K8 in, 0 V with it out (the E-stop pressed, or STAGES ON not yet
//     pressed), and that a move stops and homed clears when the E-stop goes in;
//   - the 24 V supply's setting. The dividers keep every pin at or under 3.3 V with the supply anywhere in its
//     24-28 V adjustment and read high at 24 V (tests/test_input_dividers.py); the pins are 3.3 V only.
//
// Wiring (io-list.csv M-20 to M-27, and M-30 for STAGES_ON; the driver's 24 V is M-31):
//   pin 2 STEP, pin 3 DIR, pin 4 ENA  -> 74AHCT125 (5 V) -> CL42T PUL+, DIR+, ENA+ (PUL-, DIR-, ENA- to the buffer's 0 V)
//   pin 5 ALM   <- CL42T ALM+ (ALM- to 0 V), input pull-up
//   pin 6 HOME  <- the bottom inductive switch (DW-AS-623-M8-001, PNP NO, 24 V) through 24k / 3.0k (1 %), with
//                  10k in series with the pin (it limits the current into the pin while the Teensy has no power)
//   pin 7 OT    <- the top (over-travel) switch, the same way
//   pins 10 CSn, 13 CLK, 12 DO <- the AS5311 adapter board's SSI (3.3 V supply)
//   pin 8 STAGES_ON <- the stages' contactor K8's aux NO 13-14 (PR 675's wire list, wiring/README.md §3.10: T9, the
//                      piston cable's core 3, the E-stop's 24 V) through 5.1k / 620R (1 %) and 10k in series with
//                      the pin: 2.6 V with K8 in. An open contact or an unplugged cable reads 0 V, the same as
//                      K8 out.
//
// The safety chain doesn't pass through here: this only stops its own pulses (on ALM, on the over-travel switch,
// on STAGES_ON falling, or when the PC goes quiet in a move). K8 takes the driver's 24 V away itself; STAGES_ON is
// read so that a move this program held can't run on the moment STAGES ON is pressed, and so the PC knows the
// position is gone (it clears homed; the PC homes both stages again).
//
// A home in the middle of a build (H with a fourth argument of 1; PR 689). The home switch repeats to 0.10 mm, over
// three layers, so a second home must not move the build's zero. The scale is on this board's 3.3 V and reads
// through a K8 drop: at the switch the pulses are zeroed as always, but the scale's zero from the first home stands
// if the scale has been read without a gap over SCALE_GAP_MS since then. The status line's last two fields say so
// (kept) and give the switch's shift against that zero in scale counts; the PC adds the shift to its moves. After a
// reset of this board, or a gap in the scale's readings, the zero is gone: kept is 0 and the PC ends the build.
// Check on the bench: home, pull K8 (the E-stop), press STAGES ON, home with keep: kept 1 and a shift under 0.1 mm.
// And: with the platen wound down by hand onto its bottom stop, a home still ends at the switch's edge; with the
// home input held high (the switch's wire pulled to 24 V through its divider), a home ends with "home not found".

#include <Arduino.h>

#define PIN_STEP 2
#define PIN_DIR 3
#define PIN_ENA 4
#define PIN_ALM 5
#define PIN_HOME 6
#define PIN_OT 7
#define PIN_CSN 10
#define PIN_DO 12
#define PIN_CLK 13
#define PIN_STAGES 8

#define ENA_ACTIVE_DISABLES 1
#define ALM_ACTIVE_LOW 1
#define HOME_ACTIVE_HIGH 1
#define STAGES_ACTIVE_HIGH 1
#define DIR_SIGN 1          // 1 or -1
#define SCALE_SIGN 1        // 1 or -1
#define TICK_US 10          // the step timer: a pulse is one tick high, so at most 50 kHz
#define V_MIN 50.0f         // pulses/s: the slowest a move runs as it ends

enum { E_NONE = 0, E_ALM = 1, E_OT = 2, E_WATCHDOG = 3, E_NO_HOME = 4, E_NOT_HOMED = 5, E_BAD = 6, E_POWER = 7 };
enum { H_IDLE, H_FAST, H_BACK, H_SLOW };

IntervalTimer stepTimer;
volatile int32_t pos = 0, target = 0;
volatile float vel = 0.0f, vmax = 1000.0f, accel = 10000.0f, phase = 0.0f;
volatile bool moving = false, pulseHigh = false, homeHit = false, almLatched = false, otLatched = false;
volatile int8_t dir = 1;
volatile int err = E_NONE;
volatile int homePhase = H_IDLE;
bool homed = false, enabled = false;
int32_t homeFast = 2000, homeSlow = 200, homeBack = 1000;
uint32_t watchdogMs = 2000, lastCmdMs = 0;
int32_t scaleAbs = 0, scaleZero = 0;
int lastRaw = -1;
bool scaleOk = false;
// The scale's zero across homes (PR 689). The home switch repeats to 0.10 mm (its spec sheet), which is three 30 um
// layers; the scale repeats to a count. So a home in the middle of a build (H with a fourth argument, 1) keeps the
// scale's zero from the build's first home and latches where the switch tripped this time against it (homeShift,
// counts). The PC adds that to its moves (hw/stepdir.py), and the platen comes back to the height it was at.
// The scale runs off the Teensy's 3.3 V, not K8, so its count lives through an E-stop. It is lost if the Teensy
// resets, or if the scale was unreadable for SCALE_GAP_MS in one go (scaleSlip: at 10 mm/s the platen moves 0.2 mm
// in that, and the 2 mm pole pairs unwrap up to 1 mm between reads). Then the home zeroes the scale and says so
// (kept 0), and the PC decides.
#define SCALE_GAP_MS 20
// The slow approach of a home must start off the switch, or its "trip" is no edge at all. A platen that began more
// than the backoff below the edge (it can sink to the bottom stop unpowered), or a switch stuck on, used to be zeroed
// where it stood (PR 689, found by running this file on a PC: tests/test_steppiston_host.py). Now the backoff is
// repeated until the switch lets go, HOME_BACK_TRIES times at most, and a switch still on after that is no home
// (E_NO_HOME).
#define HOME_BACK_TRIES 5
int homeBacks = 0;
// The home input must read on for HOME_TICKS timer ticks in a row (50 us: under 0.1 um of travel at the fast
// speed) before it counts. One reading was enough before, so a single spike on the wire during the slow approach
// ended the home there, up to the backoff above the switch's edge, and the build's zero with it (PR 689; the wire
// runs beside the motor's in the piston cable, into a divider of a few kilohms).
#define HOME_TICKS 5
volatile uint8_t homeSeen = 0;
bool scaleRef = false, scaleSlip = false, scaleKept = false, homeKeep = false;
int32_t homeShift = 0;
uint32_t scaleBadMs = 0;
bool scaleBad = false;
char line[96];
int lineLen = 0;

static inline bool almActive() { return (digitalReadFast(PIN_ALM) == LOW) == (ALM_ACTIVE_LOW == 1); }
static inline bool homeActive() { return (digitalReadFast(PIN_HOME) == HIGH) == (HOME_ACTIVE_HIGH == 1); }
static inline bool otActive() { return digitalReadFast(PIN_OT) == HIGH; }
static inline bool stagesOn() { return (digitalReadFast(PIN_STAGES) == HIGH) == (STAGES_ACTIVE_HIGH == 1); }

static void stopNow(int why) {     // from the timer or from loop(): no more pulses
  moving = false;
  vel = 0.0f;
  phase = 0.0f;
  target = pos;
  if (why != E_NONE) { err = why; homePhase = H_IDLE; }
}

void tick() {
  // the tick that ends a pulse still advances the motion (issue 490 review: returning here lost one tick a pulse,
  // so a move ran up to 10 % slow at 10,000 pulses/s); a pulse due on it waits one tick, so the low time is >= 10 us
  bool lowered = pulseHigh;
  if (pulseHigh) { digitalWriteFast(PIN_STEP, LOW); pulseHigh = false; }
  if (!moving) return;
  if (!stagesOn()) { stopNow(E_POWER); return; }       // K8 out: the driver has no power; hold nothing for later
  if (almActive()) { almLatched = true; stopNow(E_ALM); return; }
  if (dir > 0 && otActive()) { otLatched = true; stopNow(E_OT); return; }
  if (dir < 0 && (homePhase == H_FAST || homePhase == H_SLOW)) {
    if (!homeActive()) homeSeen = 0;
    else if (++homeSeen >= HOME_TICKS) { homeSeen = 0; homeHit = true; stopNow(E_NONE); return; }
  }
  int32_t remaining = (target - pos) * dir;
  if (remaining <= 0) { moving = false; vel = 0.0f; return; }
  const float dt = TICK_US * 1e-6f;
  if ((float)remaining <= vel * vel / (2.0f * accel)) vel -= accel * dt;    // time to brake
  else if (vel < vmax) vel += accel * dt;
  if (vel > vmax) vel = vmax;
  if (vel < V_MIN) vel = V_MIN;
  phase += vel * dt;
  if (phase >= 1.0f && !lowered) {
    phase -= 1.0f;
    digitalWriteFast(PIN_STEP, HIGH);
    pulseHigh = true;
    pos += dir;
  }
}

static void startMove(int32_t to, float rate, float acc) {
  noInterrupts();
  int32_t p = pos;
  interrupts();
  if (to == p) return;
  int8_t d = to > p ? 1 : -1;
  digitalWriteFast(PIN_DIR, (d * DIR_SIGN) > 0 ? HIGH : LOW);
  delayMicroseconds(10);                               // DIR ahead of the first pulse
  noInterrupts();
  dir = d; target = to; vmax = rate; accel = acc; vel = 0.0f; phase = 0.0f; moving = true;
  interrupts();
}

static void setEnable(bool on) {
  enabled = on;
  digitalWriteFast(PIN_ENA, (on ? !ENA_ACTIVE_DISABLES : ENA_ACTIVE_DISABLES) ? HIGH : LOW);
  if (!on) { noInterrupts(); stopNow(E_NONE); interrupts(); }
}

// AS5311 over SSI: 12 position bits (a 2 mm pole pair in 4096), then OCF, COF, LIN, MagINC, MagDEC, even parity
static void readScale() {
  uint32_t d = 0;
  digitalWriteFast(PIN_CSN, LOW);
  delayMicroseconds(1);
  for (int i = 0; i < 18; i++) {
    digitalWriteFast(PIN_CLK, LOW);
    delayNanoseconds(500);
    digitalWriteFast(PIN_CLK, HIGH);
    delayNanoseconds(500);
    d = (d << 1) | (digitalReadFast(PIN_DO) ? 1 : 0);
  }
  digitalWriteFast(PIN_CSN, HIGH);
  int raw = (d >> 6) & 0xFFF;
  bool ocf = d & (1 << 5), cof = d & (1 << 4), lin = d & (1 << 3), inc = d & (1 << 2), dec = d & (1 << 1);
  bool parityOk = (__builtin_popcount(d >> 1) & 1) == (d & 1);
  scaleOk = ocf && !cof && !lin && !(inc && dec) && parityOk;
  if (!scaleOk) {
    if (!scaleBad) { scaleBad = true; scaleBadMs = millis(); }
    else if (millis() - scaleBadMs > SCALE_GAP_MS) scaleSlip = true;   // its count may have slipped a pole pair
    return;
  }
  scaleBad = false;
  if (lastRaw >= 0) {
    int delta = raw - lastRaw;
    if (delta > 2048) delta -= 4096;
    if (delta < -2048) delta += 4096;
    scaleAbs += SCALE_SIGN * delta;
  }
  lastRaw = raw;
}

static bool homeOnAtRest() {  // from loop(), with the platen still: HOME_TICKS readings a tick apart, all on
  for (int i = 0; i < HOME_TICKS; i++) {
    if (!homeActive()) return false;
    delayMicroseconds(TICK_US);
  }
  return true;
}

static void homeStep() {      // the two-pass home: down fast to the switch, up by the backoff, down slow, zero
  noInterrupts();
  bool idle = !moving;
  bool hit = homeHit;
  if (idle) homeHit = false;
  int32_t p = pos;
  interrupts();
  if (!idle) return;
  if (homePhase == H_FAST) {
    if (!hit) { err = E_NO_HOME; homePhase = H_IDLE; return; }
    homePhase = H_BACK;
    startMove(p + homeBack, homeFast, homeFast * 10.0f);
  } else if (homePhase == H_BACK) {
    if (homeOnAtRest()) {               // still on the switch: back off again, or give up (HOME_BACK_TRIES)
      if (++homeBacks >= HOME_BACK_TRIES) { err = E_NO_HOME; homePhase = H_IDLE; return; }
      startMove(p + homeBack, homeFast, homeFast * 10.0f);
      return;
    }
    homePhase = H_SLOW;
    startMove(p - 2 * homeBack, homeSlow, homeSlow * 10.0f);
  } else if (homePhase == H_SLOW) {
    if (!hit) { err = E_NO_HOME; homePhase = H_IDLE; return; }
    noInterrupts();
    pos = 0; target = 0;
    interrupts();
    readScale();
    if (homeKeep && scaleRef && !scaleSlip && scaleOk) {
      homeShift = scaleAbs - scaleZero;   // where the switch tripped this time, against the scale's zero
      scaleKept = true;
    } else {
      scaleZero = scaleAbs;               // a new zero: the build's first home, or the old one was lost
      homeShift = 0;
      scaleKept = false;
      scaleRef = scaleOk;
      scaleSlip = false;
    }
    homed = true;
    err = E_NONE;
    homePhase = H_IDLE;
  }
}

static void reply(const char *s) { Serial.println(s); }

static void handle(char *cmd) {
  char op = cmd[0];
  long a = 0, b = 0, c = 0, d = 0;
  int n = sscanf(cmd + 1, "%ld %ld %ld %ld", &a, &b, &c, &d);
  char out[140];
  if (op == '?') {
    readScale();                  // fresh, not up to 0.5 ms old: the lag is read against this pos (issue 490 review)
    noInterrupts();
    int32_t p = pos, t = target;
    bool busy = moving || homePhase != H_IDLE;
    interrupts();
    snprintf(out, sizeof out, "S %ld %ld %d %d %d %d %d %d %ld %d %d %d %d %ld", (long)p, (long)t, busy, homed,
             almLatched, homeActive(), otLatched, enabled, (long)(scaleAbs - scaleZero), scaleOk, err, stagesOn(),
             scaleKept, (long)homeShift);
    reply(out);
  } else if (op == 'E' && n >= 1) {
    setEnable(a != 0);
    reply("OK");
  } else if (op == 'W' && n >= 1) {
    watchdogMs = (uint32_t)a;
    reply("OK");
  } else if (op == 'X') {
    noInterrupts(); stopNow(E_NONE); homePhase = H_IDLE; interrupts();
    reply("OK");
  } else if (op == 'C') {
    // clears the latches; a still-active ALM latches again at once (loop()), and a still-open over-travel switch
    // still stops every upward pulse (tick()), so the only move it allows is back down
    almLatched = otLatched = false;
    err = E_NONE;
    reply("OK");
  } else if (almLatched || otLatched) {
    reply("ER alarm latched: clear it first");
  } else if (!enabled) {
    reply("ER driver disabled");
  } else if ((op == 'M' || op == 'H') && !stagesOn()) {
    err = E_POWER;
    reply("ER stages off");
  } else if (op == 'M' && n == 3) {
    if (!homed) { err = E_NOT_HOMED; reply("ER not homed"); return; }
    if (homePhase != H_IDLE) { reply("ER homing"); return; }
    startMove((int32_t)a, (float)b, (float)c);
    reply("OK");
  } else if (op == 'H' && (n == 3 || n == 4)) {
    homeFast = a; homeSlow = b; homeBack = c;
    homeKeep = (n == 4 && d != 0);      // 1: a home in the middle of a build keeps the scale's zero (see scaleRef)
    homed = false;
    err = E_NONE;                 // a stale watchdog or home-not-found code (issue 490 review)
    homeHit = false;
    homeBacks = 0;
    homeSeen = 0;
    homePhase = H_FAST;
    noInterrupts();
    int32_t p = pos;
    interrupts();
    // 200 mm at 1 um a pulse: past any stroke. A platen already on the switch is seen by tick() within HOME_TICKS,
    // long before the first pulse (20 ms at V_MIN)
    startMove(p - 200000, homeFast, homeFast * 10.0f);
    reply("OK");
  } else {
    err = E_BAD;
    reply("ER 6");
  }
}

void setup() {
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_ENA, OUTPUT);
  pinMode(PIN_ALM, INPUT_PULLUP);
  pinMode(PIN_HOME, INPUT);
  pinMode(PIN_OT, INPUT);
  pinMode(PIN_STAGES, INPUT);                          // the divider's 620R holds it low with K8's contact open
  pinMode(PIN_CSN, OUTPUT);
  pinMode(PIN_CLK, OUTPUT);
  pinMode(PIN_DO, INPUT);
  digitalWriteFast(PIN_CSN, HIGH);
  digitalWriteFast(PIN_CLK, HIGH);
  setEnable(false);                                    // the PC enables it (E 1)
  Serial.begin(115200);
  stepTimer.begin(tick, TICK_US);
}

void loop() {
  static uint32_t lastScaleUs = 0;
  if (micros() - lastScaleUs >= 500) { lastScaleUs = micros(); readScale(); }   // 2 kHz: 1 mm of poles = 100 ms
  if (!stagesOn() && (homed || homePhase != H_IDLE || moving)) {
    // K8 out (the E-stop, or its 24 V lost): no pulses, no move or home kept for later, and no position
    noInterrupts(); stopNow(E_POWER); interrupts();
    homePhase = H_IDLE;
    homed = false;
  }
  if (homePhase != H_IDLE) homeStep();
  if (enabled && almActive()) almLatched = true;      // an alarm at standstill too
  bool busy;
  noInterrupts();
  busy = moving;
  interrupts();
  if (busy && watchdogMs && millis() - lastCmdMs > watchdogMs) {
    noInterrupts(); stopNow(E_WATCHDOG); interrupts();
  }
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\r') continue;
    if (ch == '\n') {
      line[lineLen] = 0;
      lastCmdMs = millis();
      if (lineLen) handle(line);
      lineLen = 0;
    } else if (lineLen < (int)sizeof(line) - 1) {
      line[lineLen++] = ch;
    }
  }
}
