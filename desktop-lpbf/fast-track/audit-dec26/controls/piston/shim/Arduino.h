// A stand-in for Teensyduino's Arduino.h, so steppiston.ino builds with g++ on a PC (the audit's own rig, issue 666).
// Only what the sketch uses. The functions are in ../rig.cpp, which keeps a simulated clock and a model of the
// driver, the switches and the scale behind the pins.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#define HIGH 1
#define LOW 0
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2

void pinMode(int pin, int mode);
void digitalWriteFast(int pin, int level);
int digitalReadFast(int pin);
void delayMicroseconds(uint32_t us);
void delayNanoseconds(uint32_t ns);
uint32_t micros();
uint32_t millis();
void noInterrupts();
void interrupts();

struct IntervalTimer {
  bool begin(void (*fn)(), int period_us);
};

struct SerialShim {
  void begin(long baud);
  int available();
  int read();
  void println(const char *s);
};
extern SerialShim Serial;
