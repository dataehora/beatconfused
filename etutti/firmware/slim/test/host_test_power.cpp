// eTutti Slim (R18SL / A9, item 8): PC tests of power_logic.h (push key, volume, register ladder).  No hardware.
//
//   run: python etutti/firmware/slim/test/run_host_tests.py        (builds with the MinGW g++ of the Pico toolchain, shows ALL output, exit code != 0 on a failed test)
//
// Worst cases used: debounce chatter on press/release, glitches shorter than the debounce, a press already held at boot, hold 3 s once, release after the hold gives no click;
// volume counts at the stops with ADC error and the pot's contact resistance; ladder: 7 positions, every one of the 2^8 corners of the 8 resistors at +-1 % (0402 thick film),
// ADC error +-12 counts (offset + INL, RT1062 12 bit, ratiometric with the same 3V3 so the supply cancels), a contact resistance up to 2 ohm, noise +-6 counts,
// every transition i -> j passing through the open contact (3.3 V) between positions, and the decoder must land on j and never on a third position.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <vector>
#include "../power_logic.h"

static int fails = 0, checks = 0;
#define CHECK(c, ...) do { checks++; if (!(c)) { fails++; printf("  FAIL (%s:%d): ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

// ---------------------------------------------------------------- push key
static int run_press(PushLogic &p, uint32_t &t, uint32_t dur_ms, int &clicks, int &holds, uint32_t chatter_ms = 0, bool glitchInside = false) {
  uint32_t t0 = t;
  for (uint32_t i = 0; i < dur_ms; i++, t++) {
    bool lvl = true;
    if (i < chatter_ms && (i % 4) < 2) lvl = false;                 // press chatter: 2 ms on / 2 ms off for chatter_ms
    if (glitchInside && i > 1000 && i < 1010) lvl = false;          // a 10 ms contact glitch while held (shorter than the debounce)
    PushEvent e = p.update(lvl, t);
    if (e == PUSH_CLICK) clicks++;
    if (e == PUSH_HOLD) { holds++; }
  }
  (void)t0;
  return 0;
}
static void run_release(PushLogic &p, uint32_t &t, uint32_t dur_ms, int &clicks, int &holds, uint32_t chatter_ms = 0) {
  for (uint32_t i = 0; i < dur_ms; i++, t++) {
    bool lvl = false;
    if (i < chatter_ms && (i % 4) < 2) lvl = true;
    PushEvent e = p.update(lvl, t);
    if (e == PUSH_CLICK) clicks++;
    if (e == PUSH_HOLD) holds++;
  }
}

static void test_push() {
  printf("push key\n");
  { PushLogic p; p.begin(false, 0); uint32_t t = 0; int c = 0, h = 0;
    run_release(p, t, 100, c, h); run_press(p, t, 200, c, h, 12); run_release(p, t, 100, c, h, 12);
    CHECK(c == 1 && h == 0, "click with chatter on both edges: clicks %d holds %d", c, h); }
  { PushLogic p; p.begin(false, 0); uint32_t t = 0; int c = 0, h = 0;
    run_release(p, t, 100, c, h); run_press(p, t, 10, c, h); run_release(p, t, 100, c, h);
    CHECK(c == 0 && h == 0, "a 10 ms touch (shorter than the debounce) is ignored: clicks %d holds %d", c, h); }
  { PushLogic p; p.begin(false, 0); uint32_t t = 0; int c = 0, h = 0;
    run_release(p, t, 100, c, h); run_press(p, t, 2990, c, h); run_release(p, t, 100, c, h);
    CHECK(c == 1 && h == 0, "2.99 s is still a click: clicks %d holds %d", c, h); }
  { PushLogic p; p.begin(false, 0); uint32_t t = 0; int c = 0, h = 0;
    run_release(p, t, 100, c, h); uint32_t ts = t; int hold_at = -1;
    for (uint32_t i = 0; i < 4000; i++, t++) { if (p.update(true, t) == PUSH_HOLD && hold_at < 0) hold_at = (int)(t - ts); }
    CHECK(hold_at >= 2999 && hold_at <= 3000, "HOLD fires at %d ms after the press (3000 +- 1)", hold_at);
    int c2 = 0, h2 = 0; run_release(p, t, 100, c2, h2);
    CHECK(c2 == 0 && h2 == 0, "release after a hold gives no click (clicks %d)", c2);
    run_press(p, t, 200, c2, h2); run_release(p, t, 100, c2, h2);
    CHECK(c2 == 1, "a new click after the hold works (clicks %d)", c2); }
  { PushLogic p; p.begin(false, 0); uint32_t t = 0; int c = 0, h = 0;
    run_release(p, t, 100, c, h); run_press(p, t, 3500, c, h, 0, true);          // a 10 ms glitch inside the press must not restart the 3 s
    CHECK(h == 1, "10 ms glitch while holding: HOLD still fires once (holds %d)", h); }
  { PushLogic p; p.begin(false, 0); uint32_t t = 0; int c = 0, h = 0;
    run_release(p, t, 100, c, h); run_press(p, t, 2500, c, h); run_release(p, t, 30, c, h); run_press(p, t, 1000, c, h);
    CHECK(h == 0, "a real release (30 ms) restarts the 3 s: no HOLD at 2.5 s + 1 s (holds %d)", h); }
  { PushLogic p; p.begin(true, 0); uint32_t t = 0; int c = 0, h = 0;               // the press that switched us on is still down at boot
    run_press(p, t, 5000, c, h);
    CHECK(h == 0 && c == 0, "press held since boot (5 s): no HOLD, no click (clicks %d holds %d)", c, h);
    run_release(p, t, 100, c, h);
    CHECK(c == 0 && h == 0, "its release is ignored (clicks %d holds %d)", c, h);
    run_press(p, t, 100, c, h); run_release(p, t, 100, c, h);
    CHECK(c == 1, "after that a click counts (clicks %d)", c); }
  { PushLogic p; p.begin(false, 0); uint32_t t = 0; int c = 0, h = 0;               // holds for 10 s: still ONE hold
    run_release(p, t, 100, c, h); run_press(p, t, 10000, c, h);
    CHECK(h == 1, "10 s hold gives exactly one HOLD (holds %d)", h); }
  { PushLogic p; p.begin(false, 0x7FFFFF00u); uint32_t t = 0x7FFFFF00u; int c = 0, h = 0;   // millis() wrap: unsigned arithmetic
    t = 0xFFFFFF00u; p.begin(false, t); run_release(p, t, 50, c, h); run_press(p, t, 3500, c, h);
    CHECK(h == 1, "HOLD across the millis() wrap (holds %d)", h); }
}

// ---------------------------------------------------------------- volume
static void test_volume() {
  printf("volume\n");
  float prev = -1; bool mono = true;
  for (int c = 0; c <= 4095; c++) { float x = volumeFromCounts((float)c); if (x < prev - 1e-6f) mono = false; prev = x; }
  CHECK(mono, "monotonic over all 4096 counts");
  CHECK(volumeFromCounts(0) == 0.0f && volumeFromCounts(4095) == 1.0f, "the stops give exactly 0 and 1");
  // pot ends with error: wiper at the stop reads between -12 and +30 counts (ADC offset and 2 ohm contact into 10 k are negligible; the 100 nF/10 k filter settles in 5 ms)
  CHECK(volumeFromCounts(30) == 0.0f && volumeFromCounts(-12) == 0.0f, "anticlockwise stop with +30/-12 counts of error still gives 0");
  CHECK(volumeFromCounts(4095 - 30) == 1.0f && volumeFromCounts(4095 + 12) == 1.0f, "clockwise stop with +-30 counts of error still gives 1");
  float mid = volumeFromCounts(2047.5f);
  CHECK(fabsf(mid - 0.5f) < 0.01f, "the middle count is 0.5 +- 0.01 (%.4f)", mid);
  // worst-case reading error at mid-travel: ADC +-12 counts -> fraction error
  float err = 12.0f / (VOL_ADC_HI - VOL_ADC_LO);
  CHECK(err < 0.004f, "ADC error +-12 counts = +-%.4f of the travel (< 0.4 %%)", err);
  CHECK(volumeFromCounts(1000.0f, true) == 1.0f - volumeFromCounts(1000.0f, false), "VOL_INVERT mirrors the travel");
}

// ---------------------------------------------------------------- register ladder
static void test_ladder() {
  printf("register ladder\n");
  const double R[7] = {330, 1000, 1000, 1500, 2200, 4700, 10000};
  const double RPU = 4700;
  double worstMargin = 1e9, worstZone = 1e9;
  int corners = 0;
  const double TOL = 0.01, ADC_ERR_V = 12.0 * 3.3 / 4095.0, NOISE_V = 6.0 * 3.3 / 4095.0, RCONTACT = 2.0;
  for (int mask = 0; mask < 256; mask++) {
    double r[7], rp = RPU * (1 + ((mask >> 7) & 1 ? TOL : -TOL));
    for (int i = 0; i < 7; i++) r[i] = R[i] * (1 + ((mask >> i) & 1 ? TOL : -TOL));
    double volts[7], tot = 0;
    for (int i = 0; i < 7; i++) { tot += r[i]; volts[i] = 3.3 * (tot + RCONTACT) / (tot + RCONTACT + rp); }
    corners++;
    // decision-limit margins: position i must read below limit i and position i+1 above it, with ADC error added against it
    for (int i = 0; i < 6; i++) {
      double mLow = REG_LIMIT_V[i] - (volts[i] + ADC_ERR_V + NOISE_V), mHigh = (volts[i + 1] - ADC_ERR_V - NOISE_V) - REG_LIMIT_V[i];
      if (mLow < worstMargin) worstMargin = mLow;
      if (mHigh < worstMargin) worstMargin = mHigh;
    }
    // zone inside the hysteresis: each position's reading (with error) must lie inside [lo, hi] of ITS OWN zone, otherwise a change to it is never accepted
    for (int i = 0; i < 7; i++) {
      double lo = i == 0 ? -1.0 : REG_LIMIT_V[i - 1] + REG_HYST_V, hi = i == 6 ? REG_INVALID_V : REG_LIMIT_V[i] - REG_HYST_V;
      double dl = (volts[i] - ADC_ERR_V - NOISE_V) - lo, dh = hi - (volts[i] + ADC_ERR_V + NOISE_V);
      if (dl < worstZone) worstZone = dl;
      if (dh < worstZone) worstZone = dh;
    }
    // decoding: every i -> j, through the open contact (3.3 V) between them
    for (int i = 0; i < 7; i++) for (int j = 0; j < 7; j++) {
      if (i == j) continue;
      for (int sgn = -1; sgn <= 1; sgn += 2) {
        RegDecoder d; d.pos = i;
        int got = -1, wrong = 0;
        auto feed = [&](double v) { int p = d.feed((float)v); if (p >= 0) { if (p != j) wrong++; got = p; } };
        for (int k = 0; k < 6; k++) feed(volts[i] + sgn * NOISE_V * (k % 2 ? 1 : -1));
        for (int k = 0; k < 3; k++) feed(3.3);                                       // between positions: the contact is open
        for (int k = 0; k < 6; k++) feed(volts[j] + sgn * (ADC_ERR_V) * (k % 2 ? 1 : -1) + sgn * NOISE_V);
        CHECK(wrong == 0 && got == j, "ladder corner %d: %d -> %d landed on %d (wrong events %d)", mask, i, j, got, wrong);
        if (got != j) return;
      }
    }
    // no change while one position is held with noise and error (no flicker)
    for (int i = 0; i < 7; i++) {
      RegDecoder d; d.pos = i; int ev = 0;
      for (int k = 0; k < 200; k++) { double e = (k % 5 - 2) * 0.5 * (ADC_ERR_V + NOISE_V); if (d.feed((float)(volts[i] + e)) >= 0) ev++; }
      CHECK(ev == 0, "ladder corner %d: position %d flickered %d times with noise", mask, i, ev);
    }
  }
  printf("  %d resistor corners (8 resistors at +-1 %%), ADC error +-12 counts, noise +-6 counts, contact 2 ohm\n", corners);
  printf("  smallest margin to a decision limit : %.3f V (%.0f counts)\n", worstMargin, worstMargin / 3.3 * 4095.0);
  printf("  smallest room inside a zone after the %.2f V hysteresis : %.3f V (%.0f counts)\n", REG_HYST_V, worstZone, worstZone / 3.3 * 4095.0);
  CHECK(worstMargin > 0.05, "margin to the decision limits > 0.05 V");
  CHECK(worstZone > 0.02, "room inside the hysteresis zone > 0.02 V");
}

int main() {
  test_push();
  test_volume();
  test_ladder();
  printf("%d checks, %d failed\n", checks, fails);
  return fails ? 1 : 0;
}
