/* ============================================================
   eTutti Slim firmware (SPEC R8SL 8.2, gate F-1). Own sketch; the sound engine is COPIED from etutti_synth (frozen).

   Production: the Slim board's chip-down RT1062 ("Teensy 4.1 on the board"):
     arduino-cli compile --fqbn teensy:avr:teensy41:usb=midi,speed=396 etutti/firmware/slim
   Bench (no Slim board): the J's Teensy 4.0 + PJRC Audio Board Rev D. The Teensy 4.0 build switches SLIM_BANCADA on by itself:
     arduino-cli compile --fqbn teensy:avr:teensy40:usb=midi,speed=396 etutti/firmware/slim
   (-DSLIM_BANCADA=0 / =1 forces either way.) In SLIM_BANCADA the key scan, the knobs and the power chain are replaced by simulated ones:
   an automatic pattern walks the 7 registers (then all four ranks at once) with 4..8 notes and velocities 20..127, it also plays the
   notes that arrive over USB MIDI, absent sensors are harmless (nothing is read, nothing hangs).

   Sound: accordion only. Sampled free reeds (reed_sampler.h, data reed_samples.cpp/.h: LICENSED, gitignored, never committed);
   without those two files the same sketch builds with the synthesised reed tables. 8 voices, four ranks per note (16', 8' M1, 8' M2, 4').
   Velocity = bellows pressure (accordionLevel / accordionBrightness, as in etutti_synth).

   Knobs (R17SL/A8): volume = Alps RK09L pot (no switch) on pin 17, registers = Alps SRBV170501 on pin 22 (resistor ladder). OFF is the
   FIRMWARE's job (option T): volume under ~3 % of the travel = fade + KILL pulse; back on only above ~6 %. Pin 25 is free again.
   A watchdog (WDOG1, 2 s) is mandatory: a hung firmware can no longer be switched off by the knob in hardware.
   Registers (7 positions, 30 deg apart), CC 26 mask: 1 = 16', 2 = 8' M1, 4 = 8' M2, 8 = 4':
     1 L (Bassoon)  2 LM (Bandoneon)  3 M (Clarinet)  4 MM (Violin)  5 MH (Oboe)  6 LH (Organ)  7 H (Piccolo)

   MIDI out: notes (channel 1) with velocity, CC 7 volume and CC 26 register when the knobs change. MIDI in (any channel):
   CC 26 register, CC 14 recalibrate the keys, CC 120 / 123; SLIM_BANCADA also takes Note On/Off and CC 7.
   Keep CC 7 / 26 in step with etutti/etuttino/script.js.

   LED of the ring: COMMON ANODE (R7SL): the anodes sit on +3V3, the cathodes go to pins 13 (R) and 5 (G) through series resistors, so
   a pin LOW = lit, HIGH = dark; a pin left floating (reset, before setup()) lights nothing either (no path to ground).
   Pin map = pcb/PINOS.md (checked by check_pins.py, check_placa.py).
   ============================================================ */
#include <Audio.h>
#include <Wire.h>                       // I2C: only the SGTL5000 (the TMAG5273 knob sensors left in R15SL)
#include <EEPROM.h>
#include "reed_sampler.h"

#if !defined(MIDI_INTERFACE)
#error "Choose USB Type: MIDI (usb=midi) or Serial + MIDI (usb=serialmidi)"
#endif

#ifndef SLIM_BANCADA
#if defined(ARDUINO_TEENSY40)
#define SLIM_BANCADA 1
#else
#define SLIM_BANCADA 0
#endif
#endif
#if SLIM_BANCADA
#pragma GCC diagnostic ignored "-Wunused-function"      // the real scan, knobs and EEPROM are compiled but unused on the bench
#pragma GCC diagnostic ignored "-Wunused-variable"
#endif
#ifndef SLIM_BENCH_PRINT            // measuring build: prints CPU, audio memory and output peak on the serial port (usb=serialmidi)
#define SLIM_BENCH_PRINT 0
#endif
#if SLIM_BENCH_PRINT && !defined(USB_MIDI_SERIAL)
#error "SLIM_BENCH_PRINT prints on the serial port: build with usb=serialmidi"
#endif

// ---------------------------------------------------------------- pins (Teensy 4.1 numbers)
#define PIN_CHG_STAT   0     // ~CHG of the BQ24075 (low = charging)
#define PIN_PGOOD_N    1     // ~PGOOD of the BQ24075 (low = USB present)
#define PIN_SCAN_DATA  2
#define PIN_SCAN_CLK   3
#define PIN_SCAN_LATCH 4
#define PIN_LED_G      5     // common anode: LOW = lit
#define PIN_KILL       10    // pulse high: resets the power latch (auto-off)
#define PIN_SET        6     // pulse high: sets the power latch
#define PIN_LED_R      13    // common anode: LOW = lit
#define PIN_VBAT_S     16    // VBAT / 2
#define PIN_VOL_ADC    17    // volume pot RK09L wiper (A3), 12 bit; top of the pot ~3.05 V (D212 drop) = ~86 % of full scale
#define PIN_REG_ADC    22    // register switch SRBV, resistor ladder (A8)
static const uint8_t PIN_OUT[4] = {14, 15, 26, 27};   // analog line of rows 1..4

// ---------------------------------------------------------------- keyboard (SPEC 1): rows x 8 keys, MIDI notes (C4 = 60)
#define NROWS 4
#define NCOLS 8
static const uint8_t NOTE[NROWS][NCOLS] = {
  {57, 60, 63, 66, 69, 72, 75, 78},   // row 1: A3 C4 D#4 F#4 A4 C5 D#5 F#5
  {55, 58, 61, 64, 67, 70, 73, 76},   // row 2: G3 A#3 C#4 E4 G4 A#4 C#5 E5
  {56, 59, 62, 65, 68, 71, 74, 77},   // row 3: G#3 B3 D4 F4 G#4 B4 D5 F5
  {54, 57, 60, 63, 66, 69, 72, 75},   // row 4: F#3 A3 C4 D#4 F#4 A4 C5 D#5
};
#define T_ON_US     60       // TMAG5253BA3 turn-on 20 us typ / 45 us max, plus ADC settling
#define ADC_BITS    12
#define NOTE_ON_AT  0.45f    // travel fractions (same model as the eTuttino)
#define NOTE_OFF_AT 0.30f
#define VEL_START   0.12f
#define FAST_MS     1.0f     // 1 ms = velocity 127
#define SLOW_MS     80.0f    // 80 ms = velocity 1
// Field model: reading deviation from rest ~ B; dipole B ~ 1/d^3; datasheet fluxes 75 Gs (rest) .. 680 Gs (bottom).
#define COUNTS_PER_GS 1.86f  // 1.5 mV/Gs * 4096 / 3.3 V (estimate; the bottom of each key is learnt)
#define REST_GS     75.0f
#define BOTTOM_GS   680.0f

struct Key {
  float rest;        // raw reading at rest (measured at boot)
  float bottom;      // deviation at the bottom of the travel (counts from rest), learnt, kept in EEPROM
  uint32_t tStart;   // micros when the travel crossed VEL_START going down
  bool armed, on, present;
};
static Key keys[NROWS][NCOLS];
static uint16_t rawNow[NROWS][NCOLS];
static uint8_t noteHolders[128];                 // row 4 doubles row 1: a note starts on the first key down and stops on the last up

// travel fraction 0..1 from the deviation (counts): d ~ B(z) = k / (z + z0)^3, normalised so rest = 0, bottom = 1
static float travel(const Key &k, float dev) {
  float bRest = REST_GS * COUNTS_PER_GS;
  float sRest = 1.0f / cbrtf(bRest), sNow = 1.0f / cbrtf(bRest + dev), sBot = 1.0f / cbrtf(bRest + k.bottom);
  float t = (sRest - sNow) / (sRest - sBot);
  return t < 0 ? 0 : (t > 1.2f ? 1.2f : t);
}

// ---------------------------------------------------------------- scan: one 1 walks through the 595 chain (DATA = 1 only at the first pulse)
static inline void pulse(uint8_t pin) { digitalWriteFast(pin, HIGH); delayNanoseconds(40); digitalWriteFast(pin, LOW); }
static void scanClear() {                       // 8 pulses with DATA = 0 clear the chain; the 9th is spare
  digitalWriteFast(PIN_SCAN_DATA, LOW);
  for (int i = 0; i < NCOLS + 1; i++) pulse(PIN_SCAN_CLK);
  pulse(PIN_SCAN_LATCH);
}
static void scanStep(int col) {                 // enable column `col` (0 = first key of every ruler)
  digitalWriteFast(PIN_SCAN_DATA, col == 0 ? HIGH : LOW);
  pulse(PIN_SCAN_CLK);
  pulse(PIN_SCAN_LATCH);
}
static void readColumn(int col) {
  delayMicroseconds(T_ON_US);
  for (int r = 0; r < NROWS; r++) rawNow[r][col] = analogRead(PIN_OUT[r]);
}
static void scanFrame() {
  for (int c = 0; c < NCOLS; c++) { scanStep(c); readColumn(c); }
  scanClear();
}

// ---------------------------------------------------------------- audio graph (the eTuttino's accordion, copied)
const int NUM_VOICES = 8;
enum { REED_16, REED_M1, REED_M2, REED_4, NUM_REEDS };
AudioSynthWaveform       reed[NUM_REEDS][NUM_VOICES];   // synthesised reeds: only used without reed_samples.cpp
AudioMixer4              reedMix[NUM_VOICES];
ReedSampler              reedSmp[NUM_VOICES];           // sampled reeds, four ranks per voice
AudioMixer4              voiceMix[NUM_VOICES];
const bool HAVE_REED_SAMPLES = REED_SAMPLES_PER_RANK > 0;
AudioEffectEnvelope      bellows[NUM_VOICES];
AudioMixer4              accA, accB, engines;
AudioEffectFreeverb      room;
AudioMixer4              master;                        // dry, reverb
AudioOutputI2S           i2sOut;
AudioControlSGTL5000     codec;
#if SLIM_BENCH_PRINT
AudioAnalyzePeak         outPeak;
AudioConnection          ppk(master, 0, outPeak, 0);
#endif

#define REED_PATCH(v) \
  AudioConnection pr16_##v(reed[REED_16][v], 0, reedMix[v], 0); \
  AudioConnection prM1_##v(reed[REED_M1][v], 0, reedMix[v], 1); \
  AudioConnection prM2_##v(reed[REED_M2][v], 0, reedMix[v], 2); \
  AudioConnection pr4_##v(reed[REED_4][v], 0, reedMix[v], 3); \
  AudioConnection pm_##v(reedMix[v], 0, voiceMix[v], 0); \
  AudioConnection pq_##v(reedSmp[v], 0, voiceMix[v], 1); \
  AudioConnection pb_##v(voiceMix[v], bellows[v]);
REED_PATCH(0) REED_PATCH(1) REED_PATCH(2) REED_PATCH(3)
REED_PATCH(4) REED_PATCH(5) REED_PATCH(6) REED_PATCH(7)
AudioConnection pa0(bellows[0], 0, accA, 0);
AudioConnection pa1(bellows[1], 0, accA, 1);
AudioConnection pa2(bellows[2], 0, accA, 2);
AudioConnection pa3(bellows[3], 0, accA, 3);
AudioConnection pa4(bellows[4], 0, accB, 0);
AudioConnection pa5(bellows[5], 0, accB, 1);
AudioConnection pa6(bellows[6], 0, accB, 2);
AudioConnection pa7(bellows[7], 0, accB, 3);
AudioConnection pe0(accA, 0, engines, 0);
AudioConnection pe1(accB, 0, engines, 1);
AudioConnection pd(engines, 0, master, 0);              // dry
AudioConnection pv(engines, 0, room, 0);
AudioConnection pw(room, 0, master, 1);                 // reverb
AudioConnection pl(master, 0, i2sOut, 0);
AudioConnection pr(master, 0, i2sOut, 1);

// Reed waveforms for the synthesised fallback (additive, band-limited; never raw saw/square).
static int16_t tableOpen[256], tableCassotto[256], tablePiccolo[256];
static int16_t tableOpenHigh[256], tableCassottoHigh[256], tablePiccoloHigh[256];
static const int HIGH_TABLE_FROM = 73;          // sounding notes above C5 use tables with fewer harmonics (no aliasing)
static void buildReedTable(int16_t *table, int harmonics, float rolloff, float ripple) {
  float buf[256], peak = 0;
  for (int i = 0; i < 256; i++) buf[i] = 0;
  for (int n = 1; n <= harmonics; n++) {
    float amp = powf((float)n, -rolloff) * (1.0f + ripple * cosf(n * 1.3f));
    float phase = 0.7f * n * n;
    for (int i = 0; i < 256; i++) buf[i] += amp * sinf(2.0f * PI * n * i / 256.0f + phase);
  }
  for (int i = 0; i < 256; i++) peak = max(peak, fabsf(buf[i]));
  for (int i = 0; i < 256; i++) table[i] = (int16_t)(buf[i] / peak * 30000.0f);
}

struct Voice { int note; unsigned long age; };
static Voice voices[NUM_VOICES];
static unsigned long voiceCounter = 0;
static uint8_t registerMask = 0b0110;            // bit0 16', bit1 8' M1, bit2 8' M2, bit3 4'
static const float wetCents = 0;                 // tremolo off (the classic dry MM); CC 27 is not used by the Slim
static float reedGain[NUM_REEDS] = {0.42f, 0.42f, 0.42f, 0.30f};
// Rank balance of the sampled reeds (the samples are stored at one loudness; the four together stay under full scale).
static const float SAMPLED_REED_GAIN[NUM_REEDS] = {0.30f, 0.30f, 0.30f, 0.22f};
static const float BANK_GAIN = 0.16f, SAMPLED_BANK_GAIN = 0.80f;
static const float ATTACK_MS = 24.0f, RELEASE_MS = 82.0f;     // = the eTuttino's CC 73 = 14, CC 72 = 21
static byte ambience = 25;

// Velocity stands for the bellows pressure: 24 dB of loudness, plus (sampled reeds) a low-pass from 700 Hz to 16 kHz, never under 3x the note.
static const float ACCORDION_DYNAMIC_DB = 24.0f;
static float noteToFreq(float note) { return 440.0f * powf(2.0f, (note - 69.0f) / 12.0f); }
static float accordionLevel(byte velocity) { return powf(10.0f, -ACCORDION_DYNAMIC_DB / 20.0f * (1.0f - velocity / 127.0f)); }
static float accordionBrightness(byte velocity, int note) { return max(700.0f * powf(2.0f, 4.5f * velocity / 127.0f), 3.0f * noteToFreq(note)); }

static void tuneVoice(int v, int note) {         // synthesised fallback
  reed[REED_16][v].arbitraryWaveform(note - 12 >= HIGH_TABLE_FROM ? tableCassottoHigh : tableCassotto, 16000.0f);
  reed[REED_M1][v].arbitraryWaveform(note >= HIGH_TABLE_FROM ? tableOpenHigh : tableOpen, 16000.0f);
  reed[REED_M2][v].arbitraryWaveform(note >= HIGH_TABLE_FROM ? tableCassottoHigh : tableCassotto, 16000.0f);
  reed[REED_4][v].arbitraryWaveform(note + 12 >= HIGH_TABLE_FROM ? tablePiccoloHigh : tablePiccolo, 16000.0f);
  reed[REED_16][v].frequency(noteToFreq(note - 12));
  reed[REED_M1][v].frequency(noteToFreq(note));
  reed[REED_M2][v].frequency(noteToFreq(note + wetCents / 100.0f));
  reed[REED_4][v].frequency(noteToFreq(note + 12));
}
static void applyGains() {
  for (int v = 0; v < NUM_VOICES; v++)
    for (int r = 0; r < NUM_REEDS; r++) {
      bool on = registerMask & (1 << r);
      reedMix[v].gain(r, on ? reedGain[r] : 0.0f);
      reedSmp[v].gain(r, on ? SAMPLED_REED_GAIN[r] : 0.0f);
    }
  for (int ch = 0; ch < 4; ch++) {
    accA.gain(ch, HAVE_REED_SAMPLES ? SAMPLED_BANK_GAIN : BANK_GAIN);
    accB.gain(ch, HAVE_REED_SAMPLES ? SAMPLED_BANK_GAIN : BANK_GAIN);
  }
}
static void setRegister(uint8_t mask) {
  registerMask = mask & 0x0F;
  AudioNoInterrupts(); applyGains(); AudioInterrupts();
}
static void setAmbience(byte value) {
  float wet = value / 127.0f;
  master.gain(0, 1.0f - 0.35f * wet);
  master.gain(1, 0.6f * wet);
}
static bool voiceBusy(int i) { return bellows[i].isActive(); }
static int findVoiceForNote(int note) {
  for (int i = 0; i < NUM_VOICES; i++) if (voices[i].note == note) return i;
  for (int i = 0; i < NUM_VOICES; i++) if (voices[i].note < 0 && !voiceBusy(i)) return i;
  int oldest = 0; bool oldestReleasing = false;
  for (int i = 0; i < NUM_VOICES; i++) {
    bool releasing = voices[i].note < 0;
    if ((releasing && !oldestReleasing) || (releasing == oldestReleasing && voices[i].age < voices[oldest].age)) { oldest = i; oldestReleasing = releasing; }
  }
  return oldest;
}
static void soundOn(int note, int velocity) {
  int v = findVoiceForNote(note);
  voices[v].note = note; voices[v].age = ++voiceCounter;
  float amp = accordionLevel(velocity);
  AudioNoInterrupts();
  if (HAVE_REED_SAMPLES) reedSmp[v].noteOn(note, wetCents, amp, accordionBrightness(velocity, note));
  else { tuneVoice(v, note); for (int r = 0; r < NUM_REEDS; r++) reed[r][v].amplitude(amp); }
  bellows[v].noteOn();
  AudioInterrupts();
}
static void soundOff(int note) {
  for (int i = 0; i < NUM_VOICES; i++)
    if (voices[i].note == note) { bellows[i].noteOff(); reedSmp[i].noteOff(RELEASE_MS); voices[i].note = -1; }
}
static void allSoundOff() {
  AudioNoInterrupts();
  for (int i = 0; i < NUM_VOICES; i++) {
    for (int r = 0; r < NUM_REEDS; r++) reed[r][i].amplitude(0);
    reedSmp[i].stop(); bellows[i].noteOff(); voices[i].note = -1;
  }
  AudioInterrupts();
  memset(noteHolders, 0, sizeof noteHolders);
  for (int r = 0; r < NROWS; r++) for (int c = 0; c < NCOLS; c++) keys[r][c].on = keys[r][c].armed = false;
}
static bool anyNoteDown() { for (int i = 0; i < NUM_VOICES; i++) if (voices[i].note >= 0) return true; return false; }

// A key goes down / up (real or simulated): sound + MIDI out.
static uint32_t lastActivity = 0;
static void keyDown(int note, int vel) {
  if (noteHolders[note]++ == 0) { usbMIDI.sendNoteOn(note, vel, 1); soundOn(note, vel); }
  lastActivity = millis();
}
static void keyUp(int note) {
  if (noteHolders[note] && --noteHolders[note] == 0) { usbMIDI.sendNoteOff(note, 0, 1); soundOff(note); }
  lastActivity = millis();
}

// ---------------------------------------------------------------- registers: 7 positions
static const uint8_t REG_MASK[7] = {0b0001, 0b0011, 0b0010, 0b0110, 0b1010, 0b1001, 0b1000};  // L, LM, M, MM, MH, LH, H
static const char *const REG_NAME[7] = {"L Bassoon", "ML Bandoneon", "M Clarinet", "MM Violin", "MH Oboe", "LH Organ", "H Piccolo"};
static int regPos = 3;                           // MM (the classic accordion) until the knob or the EEPROM says otherwise

// ---------------------------------------------------------------- EEPROM: register position + the learnt bottom of every key
#define EE_MAGIC  0xE7570001u                    // bump when the key count or order changes
#define EE_ADDR_MAGIC 0
#define EE_ADDR_REG   4
#define EE_ADDR_BOT   8
static bool bottomsDirty = false;
static uint32_t bottomsChangedAt = 0;
static bool eeValid() { uint32_t m; EEPROM.get(EE_ADDR_MAGIC, m); return m == EE_MAGIC; }
static void eeLoad() {
  if (!eeValid()) return;
  uint8_t p = EEPROM.read(EE_ADDR_REG);
  if (p < 7) regPos = p;
  for (int r = 0; r < NROWS; r++) for (int c = 0; c < NCOLS; c++) {
    float b; EEPROM.get(EE_ADDR_BOT + 4 * (r * NCOLS + c), b);
    if (b > 20.0f && b < 4000.0f) keys[r][c].bottom = b;
  }
}
static void eeInit() { if (!eeValid()) { EEPROM.put(EE_ADDR_MAGIC, (uint32_t)EE_MAGIC); EEPROM.write(EE_ADDR_REG, regPos); } }
static void eeSaveReg() { eeInit(); EEPROM.update(EE_ADDR_REG, regPos); }
static void eeSaveBottoms() {
  eeInit();
  for (int r = 0; r < NROWS; r++) for (int c = 0; c < NCOLS; c++) EEPROM.put(EE_ADDR_BOT + 4 * (r * NCOLS + c), keys[r][c].bottom);   // put() writes only changed bytes
  bottomsDirty = false;
}

// ---------------------------------------------------------------- knobs (R15SL): commercial parts read by the ADC, no I2C
// Volume: Alps RK09L1140A2U, 10 k linear, no switch. Wiper -> 10 k -> pin 17 (VOL_ADC), 100 nF. With the 3.3 V on, the top of the pot sits at
//   3.3 V minus the D212 drop (~3.05 V): the full-scale reading is ~86 % of 4095 (~3520). ASSUMPTION (PINOS.md): pin 1 (anticlockwise) = GND = 0,
//   so clockwise = louder. If the real part turns out the other way, build with -DVOL_INVERT=1.
//   OFF (option T) is decided here: x < VOL_OFF_BELOW = off, x > VOL_OFF_ABOVE = back on (hysteresis).
// Registers: Alps SRBV170501, 7 positions, resistor ladder on pin 22 (REG_ADC): see PINOS.md for the voltages.
//   Between two positions the contact opens: 3.3 V (> 3.0 V) = invalid, the last valid position stays.
#ifndef VOL_INVERT
#define VOL_INVERT   0
#endif
#define VOL_ADC_LO   15.0f    // counts (12 bit) at the OFF end of the travel (the wiper reaches ~GND through the 10 k only into a high-Z pin)
#ifndef VOL_ADC_HI
#define VOL_ADC_HI   3500.0f  // counts at the far end (~86 % of 4095 = 3520 expected; confirm with the real part)
#endif
#define VOL_HYST     10.0f    // counts: the smoothed reading must move this far from the value last used
#define VOL_OFF_BELOW 0.03f   // fraction of the travel: under this = OFF
#define VOL_OFF_ABOVE 0.06f   // above this = out of OFF
#define REG_ADC_BITS 4095.0f
#define REG_HYST_V   0.10f    // volts past the decision limit before a position changes (the smallest margin of the ladder is 0.18 V)
#define REG_INVALID_V 3.00f
static const float REG_LIMIT_V[6] = {0.47f, 0.91f, 1.29f, 1.67f, 2.07f, 2.49f};   // midpoints between the ideal voltages 0.217 .. 2.690 V
static int readAvg(uint8_t pin, int n) { uint32_t s = 0; for (int i = 0; i < n; i++) s += analogRead(pin); return (int)(s / n); }
static void updateRegister() {
  float v = readAvg(PIN_REG_ADC, 4) * 3.3f / REG_ADC_BITS;
  static int cand = -1, candCount = 0;
  int p = -1;
  if (v <= REG_INVALID_V) {                                       // open contact (between positions) = 3.3 V: keep the last one
    p = 0;
    while (p < 6 && v > REG_LIMIT_V[p]) p++;
    float lo = p == 0 ? -1.0f : REG_LIMIT_V[p - 1] + REG_HYST_V;  // hysteresis: well inside the zone of the NEW position
    float hi = p == 6 ? REG_INVALID_V : REG_LIMIT_V[p] - REG_HYST_V;
    if (p != regPos && !(v >= lo && v <= hi)) p = -1;
  }
  if (p < 0 || p == regPos) { cand = -1; candCount = 0; return; }
  if (p != cand) { cand = p; candCount = 1; return; }
  if (++candCount < 2) return;                                    // two readings in a row (40 ms): debounce of the contact
  regPos = p; cand = -1; candCount = 0;
  setRegister(REG_MASK[p]); eeSaveReg();
  usbMIDI.sendControlChange(26, registerMask, 1);
  lastActivity = millis();
}
static float volSm = 0;
static float volRaw = -1, volUsed = -1;                           // smoothed counts, and the value last passed on
static bool readVolume(float &out) {
  float c = readAvg(PIN_VOL_ADC, 4);
  volRaw = volRaw < 0 ? c : volRaw + 0.25f * (c - volRaw);
  if (volUsed < 0 || fabsf(volRaw - volUsed) > VOL_HYST) volUsed = volRaw;
  float x = (volUsed - VOL_ADC_LO) / (VOL_ADC_HI - VOL_ADC_LO);   // linear: the loudness law is digital (codec.volume, CC 7)
  x = x < 0 ? 0 : (x > 1 ? 1 : x);
#if VOL_INVERT
  x = 1.0f - x;
#endif
  volSm = x;
  out = x;
  return true;
}

// ---------------------------------------------------------------- battery, knob, power
#if SLIM_BANCADA
static float batteryV() { return 3.9f; }
static bool usbPresent() { return true; }
static bool charging() { return false; }
static void pulsePin(uint8_t, uint32_t) {}       // no latch on the bench: never touch the pins
#else
static float batteryV() { return analogRead(PIN_VBAT_S) * 3.3f / 4095.0f * 2.0f; }
static bool usbPresent() { return digitalRead(PIN_PGOOD_N) == LOW; }
static bool charging() { return digitalRead(PIN_CHG_STAT) == LOW; }
static void pulsePin(uint8_t pin, uint32_t ms) { digitalWrite(pin, HIGH); delay(ms); digitalWrite(pin, LOW); }
#endif
static uint32_t bootMs = 0, lowSince = 0, lastKill = 0;
static int lastCC = -1;
static float volSm0 = 0.5f;                      // last volume used while on (fade start)
static bool softOff = false;                     // knob OFF with the cable in: silent, charging, MIDI still alive
static bool autoOff = false;                     // switched off by the idle/empty timers: stay off until the knob goes through OFF
static bool knobOff = false;                     // volume knob in the OFF zone (firmware decides, R17SL option T)
static bool rulerFault = false;

// Watchdog (WDOG1, 2 s): mandatory since R17SL, the hardware no longer cuts the battery with the knob in OFF while the instrument runs.
// A hung firmware resets, boots, reads the volume and (knob in OFF, no USB) pulses KILL. Fed in loop() and in every long step.
static void wdogStart() {
  WDOG1_WMCR = 0;                                // no power-down counter
  WDOG1_WCR = WDOG_WCR_WT(3) | WDOG_WCR_WDA | (1 << 4) | WDOG_WCR_WDE;   // (3+1) x 0.5 s = 2 s; WDA/SRS written 1 = no WDOG_B assertion
}
static inline void wdogFeed() { WDOG1_WSR = 0x5555; WDOG1_WSR = 0xAAAA; }

// Confirmation tick when the instrument comes on: 1 kHz, ~40 ms, through the master mixer (volume knob level).
AudioSynthWaveformSine   tickOsc;
AudioEffectEnvelope      tickEnv;
AudioConnection          ptk0(tickOsc, tickEnv);
AudioConnection          ptk1(tickEnv, 0, master, 2);
static void playTick() { tickEnv.noteOn(); }

// ---------------------------------------------------------------- LED (R/G, orange = both), COMMON ANODE: pin LOW = lit
static void led(bool r, bool g) { digitalWriteFast(PIN_LED_R, r ? LOW : HIGH); digitalWriteFast(PIN_LED_G, g ? LOW : HIGH); }
static bool codecOk = false;
static void updateLed(uint32_t now) {
  bool sensorFault = !codecOk || rulerFault || false;
  if (sensorFault) { led((now / 150) & 1, false); return; }                                            // fast red: codec or ruler silent
  if (batteryV() < 3.45f && !usbPresent()) { led(((now / 1000) % 3) == 0, false); return; }            // slow red: low battery
  if (now - bootMs < 600) { led(true, true); return; }                                                 // orange: reading the keys at start
  if (usbPresent() && charging()) { led(true, true); return; }                                         // orange: charging
  if (softOff) { led(false, usbPresent() && !charging()); return; }                                    // cable, knob off: green when full
  if (anyNoteDown()) { led(false, true); return; }                                                     // green: playing
  led(false, (now % 2000) < 60);                                                                       // short green every 2 s at rest
}

// ---------------------------------------------------------------- key processing (real scan)
static void processKeys() {
  for (int r = 0; r < NROWS; r++) for (int c = 0; c < NCOLS; c++) {
    Key &k = keys[r][c];
    if (!k.present) continue;
    float dev = fabsf((float)rawNow[r][c] - k.rest);
    if (dev > 0.6f * k.bottom && dev > k.bottom * 1.02f && dev < 4000) { k.bottom = dev; bottomsDirty = true; bottomsChangedAt = millis(); }   // learn the bottom
    float t = travel(k, dev);
    uint32_t us = micros();
    if (!k.on) {
      if (t >= VEL_START && !k.armed) { k.armed = true; k.tStart = us; }
      if (t < VEL_START * 0.5f) k.armed = false;
      if (k.armed && t >= NOTE_ON_AT) {
        float ms = (us - k.tStart) / 1000.0f;
        if (ms < FAST_MS) ms = FAST_MS;
        float x = logf(ms / FAST_MS) / logf(SLOW_MS / FAST_MS);
        if (x > 1) x = 1;
        int vel = 127 - (int)(126.0f * x);
        k.on = true; k.armed = false;
        keyDown(NOTE[r][c], vel);
      }
    } else if (t <= NOTE_OFF_AT) {
      k.on = false;
      keyUp(NOTE[r][c]);
    }
  }
}

static void calibrateRest() {                    // every key at rest at power-up: 16 frames averaged
  static float acc[NROWS][NCOLS];
  memset(acc, 0, sizeof acc);
  for (int f = 0; f < 16; f++) { scanFrame(); for (int r = 0; r < NROWS; r++) for (int c = 0; c < NCOLS; c++) acc[r][c] += rawNow[r][c]; }
  int alive = 0;
  for (int r = 0; r < NROWS; r++) for (int c = 0; c < NCOLS; c++) {
    Key &k = keys[r][c];
    k.rest = acc[r][c] / 16.0f;
    k.present = k.rest > 100 && k.rest < 4000;   // a rail reading = no sensor on the line
    k.on = k.armed = false;
    alive += k.present;
  }
  rulerFault = alive < NROWS * NCOLS;            // any silent sensor: fast red (SPEC 4)
}
static void defaultBottoms() { for (int r = 0; r < NROWS; r++) for (int c = 0; c < NCOLS; c++) keys[r][c].bottom = (BOTTOM_GS - REST_GS) * COUNTS_PER_GS; }
static bool recalRequested = false;

// ---------------------------------------------------------------- bench: simulated keys and knob (SLIM_BANCADA)
#if SLIM_BANCADA
// Segments of BENCH_SEG_MS: the 7 registers in knob order, then the 8th = all four ranks at once (worst case for the CPU).
// Inside a segment, an arpeggio of 4 notes (velocity 30..127) and then 4 more together: 8 notes at once.
#define BENCH_SEG_MS 7000
static const uint8_t BENCH_NOTE[8] = {55, 62, 69, 76, 57, 64, 71, 78};
static const uint8_t BENCH_VEL[8]  = {30, 70, 110, 127, 20, 60, 95, 127};
static int benchSeg = -1;
static bool benchOn[8];
static uint32_t benchT0 = 0;
static bool benchStarted = false;
static void benchTick(uint32_t now) {
  if (!benchStarted) { benchStarted = true; benchT0 = now; benchSeg = -1; }
  uint32_t t = now - benchT0;
  int seg = (t / BENCH_SEG_MS) % 8;
  uint32_t u = t % BENCH_SEG_MS;
  if (seg != benchSeg) {                         // the "knob" moves to the next register
    for (int i = 0; i < 8; i++) if (benchOn[i]) { benchOn[i] = false; keyUp(BENCH_NOTE[i]); }
    benchSeg = seg;
    if (seg < 7) { regPos = seg; setRegister(REG_MASK[seg]); } else { regPos = -1; setRegister(0b1111); }
    usbMIDI.sendControlChange(26, registerMask, 1);
  }
  for (int i = 0; i < 8; i++) {
    uint32_t on = i < 4 ? 400 + 500 * i : 3000 + 400 * (i - 4);
    bool want = u >= on && u < 6200;
    if (want && !benchOn[i]) { benchOn[i] = true; keyDown(BENCH_NOTE[i], BENCH_VEL[i]); }
    if (!want && benchOn[i]) { benchOn[i] = false; keyUp(BENCH_NOTE[i]); }
  }
}
#endif

// ---------------------------------------------------------------- MIDI in
static void onCC(byte ch, byte cc, byte val) {
  (void)ch;
  if (cc == 26) { setRegister(val); }
  else if (cc == 14 && val >= 64) recalRequested = true;       // forget the learnt bottoms and the rest, learn again
  else if (cc == 120) allSoundOff();
  else if (cc == 123) { for (int i = 0; i < NUM_VOICES; i++) { bellows[i].noteOff(); reedSmp[i].noteOff(RELEASE_MS); voices[i].note = -1; } }
#if SLIM_BANCADA
  else if (cc == 7) codec.volume(0.8f * val / 127.0f);
#endif
}
#if SLIM_BANCADA
static void onNoteOn(byte ch, byte note, byte vel) { (void)ch; if (vel == 0) keyUp(note); else keyDown(note, vel); }
static void onNoteOff(byte ch, byte note, byte vel) { (void)ch; (void)vel; keyUp(note); }
#endif

// USB at 12 Mbit/s, forced (SPEC 4: the 30-35 mm pair is not controlled-impedance). The core calls this hook 300 ms after usb_init()
// (core 1.62: 20 ms + 280 ms of delay); by then a host has long finished its first reset and the port runs at High Speed, so setting
// PFSC alone changes nothing (measured on the bench: PSPD still 2 = High Speed). The hook therefore does a soft disconnect (RS = 0),
// sets PFSC and reconnects: the host enumerates again, now at 12 Mbit/s (64-byte MIDI packets, which the core handles).
// The device shows up twice on the bus during the first ~0.4 s; the Student V4 sketch's plain "PFSC |= " is not enough.
extern "C" void startup_late_hook(void) {
  USB1_USBCMD &= ~USB_USBCMD_RS;
  USB1_PORTSC1 |= USB_PORTSC1_PFSC;
  uint32_t t = millis();
  while (millis() - t < 60) {}
  USB1_USBCMD |= USB_USBCMD_RS;
}

#if !SLIM_BANCADA
// Switch off: fade the codec, save what must be saved, silence, then pulse KILL (the latch drops, SYSOFF opens, the battery goes).
// With USB the board keeps running from the cable (KILL only disarms the latch), the loop then stays in soft OFF.
static void powerDown(float fromVol) {
  for (int i = 9; i >= 0; i--) { if (codecOk) codec.volume(fromVol * i / 10.0f); delay(15); wdogFeed(); }
  allSoundOff();
  if (bottomsDirty) eeSaveBottoms();
  wdogFeed();
  pulsePin(PIN_KILL, 50);
}
#endif

void setup() {
#if !SLIM_BANCADA
  pinMode(PIN_KILL, OUTPUT); digitalWrite(PIN_KILL, LOW);
  pinMode(PIN_SET, OUTPUT); digitalWrite(PIN_SET, LOW);
  pinMode(PIN_CHG_STAT, INPUT); pinMode(PIN_PGOOD_N, INPUT);
  pinMode(PIN_SCAN_DATA, OUTPUT); pinMode(PIN_SCAN_CLK, OUTPUT); pinMode(PIN_SCAN_LATCH, OUTPUT);
  digitalWriteFast(PIN_SCAN_CLK, LOW); digitalWriteFast(PIN_SCAN_LATCH, LOW);
  analogReadResolution(ADC_BITS);
  analogReadAveraging(1);
#endif
  digitalWrite(PIN_LED_R, HIGH); digitalWrite(PIN_LED_G, HIGH);   // common anode: HIGH = dark; set the level before the pin becomes an output
  pinMode(PIN_LED_R, OUTPUT); pinMode(PIN_LED_G, OUTPUT);
  bootMs = millis();
  led(true, true);
  AudioMemory(60);                               // measured peak: 8 blocks with sampled reeds (32 with the synthesised ones: see FIRMWARE.md)
  Wire.begin(); Wire.setClock(400000);
#if !SLIM_BANCADA
#endif
#if !SLIM_BANCADA
  { float v0 = 0; for (int i = 0; i < 12; i++) { readVolume(v0); delay(2); }   // settle the filter on the pot
    knobOff = v0 < VOL_OFF_BELOW;
    if (!knobOff && usbPresent()) pulsePin(PIN_SET, 10);   // started from USB with the knob out of OFF: arm the latch so the battery takes over when the cable goes
  }
#endif
  codecOk = codec.enable();                      // I2C 0x0A; false if the codec does not answer
  codec.volume(0.0f);
  buildReedTable(tableOpen, 20, 1.05f, 0.25f);
  buildReedTable(tableCassotto, 14, 1.85f, 0.20f);
  buildReedTable(tablePiccolo, 10, 1.20f, 0.20f);
  buildReedTable(tableOpenHigh, 12, 1.05f, 0.25f);
  buildReedTable(tableCassottoHigh, 12, 1.85f, 0.20f);
  buildReedTable(tablePiccoloHigh, 6, 1.20f, 0.20f);
  const int16_t *tables[NUM_REEDS] = {tableCassotto, tableOpen, tableCassotto, tablePiccolo};
  for (int v = 0; v < NUM_VOICES; v++) {
    voices[v].note = -1; voices[v].age = 0;
    for (int r = 0; r < NUM_REEDS; r++) { reed[r][v].arbitraryWaveform(tables[r], 16000.0f); reed[r][v].begin(0.0f, 440.0f, WAVEFORM_ARBITRARY); }
    bellows[v].attack(ATTACK_MS); bellows[v].hold(0); bellows[v].decay(0); bellows[v].sustain(1.0f); bellows[v].release(RELEASE_MS);
    voiceMix[v].gain(0, 1.0f); voiceMix[v].gain(1, 1.0f);
  }
  engines.gain(0, 0.5f); engines.gain(1, 0.5f);
  room.roomsize(0.55f); room.damping(0.6f);
  setAmbience(ambience);
  master.gain(2, 0.5f);
  tickOsc.frequency(1000.0f); tickOsc.amplitude(0.35f);
  tickEnv.attack(2.0f); tickEnv.hold(15.0f); tickEnv.decay(25.0f); tickEnv.sustain(0.0f); tickEnv.release(5.0f);
  defaultBottoms();
#if !SLIM_BANCADA
  eeLoad();
#endif
  setRegister(REG_MASK[regPos < 0 ? 3 : regPos]);
  usbMIDI.setHandleControlChange(onCC);
#if SLIM_BANCADA
  usbMIDI.setHandleNoteOn(onNoteOn); usbMIDI.setHandleNoteOff(onNoteOff);
  codec.volume(0.35f);                           // bench: moderate fixed volume (CC 7 changes it)
#else
  scanClear();
  calibrateRest();
#endif
#if SLIM_BENCH_PRINT
  Serial.begin(115200);
#endif
  lastActivity = millis();
  wdogStart();
#if !SLIM_BANCADA
  if (knobOff && !usbPresent()) pulsePin(PIN_KILL, 50);   // woke with the knob in OFF and no cable (e.g. after a watchdog reset): switch off again
#endif
  if (!knobOff) playTick();
}

#if SLIM_BENCH_PRINT
static void benchPrint(uint32_t now) {
  static uint32_t last = 0;
  static float peakSeg = 0;
  float pk = outPeak.available() ? outPeak.read() : 0;
  if (pk > peakSeg) peakSeg = pk;
  if (now - last < 1000) return;
  last = now;
  int regIdx = regPos;
  Serial.printf("t=%lus seg=%d reg=%s mask=%X cpu=%.1f/%.1f mem=%d/%d peak=%.3f(seg max %.3f) usbspeed=%d eeprom=%u samples=%d\n",
                (unsigned long)(now / 1000),
#if SLIM_BANCADA
                benchSeg,
#else
                0,
#endif
                regIdx >= 0 ? REG_NAME[regIdx] : "ALL 4 ranks", registerMask,
                AudioProcessorUsage(), AudioProcessorUsageMax(), AudioMemoryUsage(), AudioMemoryUsageMax(), pk, peakSeg,
                (int)((USB1_PORTSC1 >> 26) & 3), (unsigned)EEPROM.length(), (int)REED_SAMPLES_PER_RANK);
  peakSeg = 0;
}
#endif

void loop() {
  uint32_t now = millis();
  wdogFeed();
  while (usbMIDI.read()) {}
#if SLIM_BANCADA
  benchTick(now);
#else
  if (!knobOff) { scanFrame(); processKeys(); }
  if (recalRequested && !anyNoteDown()) { recalRequested = false; defaultBottoms(); calibrateRest(); bottomsDirty = true; bottomsChangedAt = now; }
  if (bottomsDirty && now - bottomsChangedAt > 5000 && !anyNoteDown()) eeSaveBottoms();   // flash is written only after the playing stops
#endif
  static uint32_t slow = 0;
  if (now - slow >= 20) {                        // 50 Hz: knobs, power, LED
    slow = now;
#if !SLIM_BANCADA
    if (!knobOff) updateRegister();
    float v = volSm;
    if (readVolume(v) && !knobOff) {
      int cc = (int)(v * 127.0f + 0.5f);
      if (cc != lastCC) { if (lastCC >= 0) lastActivity = now; lastCC = cc; usbMIDI.sendControlChange(7, cc, 1); }
    }
    bool usb = usbPresent();
    if (!knobOff && v < VOL_OFF_BELOW) {         // knob into OFF (R17SL option T): fade, save, KILL
      knobOff = true; lastKill = now;
      powerDown(codecOk ? 0.8f * volSm0 : 0.0f);
    } else if (knobOff && v > VOL_OFF_ABOVE && !autoOff) {   // knob out of OFF while the cable (or a late battery) keeps us alive: arm the latch, tick
      knobOff = false; lastCC = -1;
      pulsePin(PIN_SET, 10);
      calibrateRest(); lastActivity = now; playTick();
    }
    if (v < VOL_OFF_BELOW) autoOff = false;
    softOff = knobOff;
    if (knobOff) {
      if (!usb && now - lastKill > 2000) { lastKill = now; pulsePin(PIN_KILL, 50); }   // still alive on battery in OFF: insist
      if (codecOk) codec.volume(0.0f);
    } else {
      volSm0 = v;
      if (codecOk) codec.volume(v * 0.8f);
    }
    // automatic switch-off (15 min idle, or empty battery for 5 s), only without USB; the volume knob in OFF is handled above
    bool idle = !usb && (now - lastActivity > 15UL * 60UL * 1000UL);
    if (batteryV() < 3.3f && !usb) { if (!lowSince) lowSince = now; } else lowSince = 0;
    bool empty = lowSince && (now - lowSince > 5000);
    if ((idle || empty) && !usb && !knobOff) { knobOff = true; autoOff = true; lastKill = now; powerDown(0.8f * volSm0); }
#endif
    updateLed(now);
  }
#if SLIM_BENCH_PRINT
  benchPrint(now);
#endif
  usbMIDI.send_now();
}
