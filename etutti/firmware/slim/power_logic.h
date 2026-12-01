// eTutti Slim (R18SL / A9): the pure logic of the knobs and the power key, no Arduino calls, so the same code runs in the sketch and in the PC tests (test/host_test_power.cpp).
//
//  * PushLogic  : the volume knob's push switch (Alps RK117, 0.5 mm).  The pin (PUSH_N, pin 25, internal pull-up, Q212 pulls it LOW when pressed) is debounced;
//                 a CLICK (released before 3 s) wakes a soft-off instrument; holding 3 s gives HOLD once (power off); the press that switched the instrument on
//                 (still held at boot) is ignored until it is released, so turning on never turns off.
//  * volumeFromCounts : the pot wiper (10 k to 3V3 / GND, 10 k + 100 nF into the ADC) as 0..1 of the travel; the stops are the ends (no OFF zone any more).
//  * RegDecoder : the SRBV170501 ladder on pin 22, decision limits, hysteresis and two-reading debounce, as before (A8) but testable.
#pragma once
#include <stdint.h>
#include <math.h>

#define PUSH_DEBOUNCE_MS 20u
#define PUSH_HOLD_MS     3000u

enum PushEvent { PUSH_NONE = 0, PUSH_CLICK = 1, PUSH_HOLD = 2 };

struct PushLogic {
  bool stable = false;        // debounced level: true = pressed
  bool raw = false;           // last raw reading
  uint32_t rawSince = 0;      // when the raw level last changed
  bool armed = false;         // false until the first release after boot
  bool holdFired = false;
  uint32_t pressedAt = 0;

  void begin(bool pressedNow, uint32_t now) {
    raw = stable = pressedNow; rawSince = now; pressedAt = now;
    armed = !pressedNow;      // the press that switched us on is still down: ignore it until it is released
    holdFired = false;
  }
  PushEvent update(bool rawPressed, uint32_t now) {
    if (rawPressed != raw) { raw = rawPressed; rawSince = now; }
    if (raw != stable && (uint32_t)(now - rawSince) >= PUSH_DEBOUNCE_MS) {
      stable = raw;
      if (stable) { pressedAt = rawSince; holdFired = false; }
      else {
        bool wasArmed = armed, fired = holdFired;
        armed = true; holdFired = false;
        if (wasArmed && !fired) return PUSH_CLICK;
        return PUSH_NONE;
      }
    }
    if (stable && raw && armed && !holdFired && (uint32_t)(now - pressedAt) >= PUSH_HOLD_MS) { holdFired = true; return PUSH_HOLD; }
    return PUSH_NONE;
  }
};

// ---- volume: counts (12 bit) -> 0..1 of the travel
#define VOL_ADC_LO 40.0f      // 1 % of 4095: the wiper at the anticlockwise stop (ADC offset + contact) reads below this
#define VOL_ADC_HI 4055.0f    // 99 %: the wiper at the clockwise stop reads above this (top of the pot is +3V3 itself, no drop)
static inline float volumeFromCounts(float counts, bool invert = false) {
  float x = (counts - VOL_ADC_LO) / (VOL_ADC_HI - VOL_ADC_LO);
  x = x < 0 ? 0 : (x > 1 ? 1 : x);
  return invert ? 1.0f - x : x;
}

// ---- registers: SRBV170501 ladder (pull-up R277 4.7 k to 3V3; GND - 330 - 1k - 1k - 1.5k - 2.2k - 4.7k - 10k)
#define REG_ADC_BITS 4095.0f
#define REG_HYST_V   0.10f
#define REG_INVALID_V 3.00f
static const float REG_LIMIT_V[6] = {0.47f, 0.91f, 1.29f, 1.67f, 2.07f, 2.49f};   // midpoints between the ideal voltages 0.217 .. 2.690 V

struct RegDecoder {
  int pos = -1;               // position in force (0..6), -1 = none yet
  int cand = -1, candCount = 0;
  // feed one voltage; returns the new position when it changed (after two equal readings in a row), else -1
  int feed(float v) {
    int p = -1;
    if (v <= REG_INVALID_V) {                                      // open contact (between positions) = 3.3 V: keep the last one
      p = 0;
      while (p < 6 && v > REG_LIMIT_V[p]) p++;
      float lo = p == 0 ? -1.0f : REG_LIMIT_V[p - 1] + REG_HYST_V;
      float hi = p == 6 ? REG_INVALID_V : REG_LIMIT_V[p] - REG_HYST_V;
      if (p != pos && !(v >= lo && v <= hi)) p = -1;
    }
    if (p < 0 || p == pos) { cand = -1; candCount = 0; return -1; }
    if (p != cand) { cand = p; candCount = 1; return -1; }
    if (++candCount < 2) return -1;
    pos = p; cand = -1; candCount = 0;
    return p;
  }
};
