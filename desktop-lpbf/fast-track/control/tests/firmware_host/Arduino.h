// A stand-in for Teensyduino's Arduino.h, so that firmware/steppiston/steppiston.ino compiles and runs on a PC
// (tests/test_steppiston_host.py). Only what that sketch uses. The pins lead to a small model of the machine in
// host.cpp: the driver, the screw, the home switch, K8's contact and the AS5311's SSI.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#define LOW 0
#define HIGH 1
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2

int digitalReadFast(int pin);
void digitalWriteFast(int pin, int value);
inline void pinMode(int, int) {}
inline void delayMicroseconds(unsigned) {}
inline void delayNanoseconds(unsigned) {}
inline void noInterrupts() {}
inline void interrupts() {}
uint32_t micros();
uint32_t millis();

struct IntervalTimer {
  void (*fn)() = nullptr;
  int period_us = 0;
  bool begin(void (*f)(), int us) { fn = f; period_us = us; return true; }
};

struct HostSerial {
  void begin(long) {}
  int available();
  int read();
  void println(const char *s);
};
extern HostSerial Serial;
