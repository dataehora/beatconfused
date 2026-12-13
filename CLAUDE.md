# BeatConfused.com — project notes for Claude

Static site, no build step: plain HTML/CSS/vanilla JS with the Web Audio
API. Hosted on GitHub Pages (`CNAME` → beatconfused.com). Repo:
`dataehora/beatconfused`. See [README.md](README.md) for the user-facing
tool descriptions and repo layout — this file is developer/agent context
that doesn't belong there.

## Architecture

- `index.html` / `styles.css` — home page (tool cards, decorative SVG
  icons built by inline `<script>`, no shared code).
- `metronome/` — fully independent, no shared code, has its own opt-in
  cache-busting scheme (see Caching section below).
- `tuner/`, `strobetuner/` (Octave Strobe Tuner), `multistrobe/`
  (Chromatic Strobe Tuner) — the three "tuner-family" pages. Each has its
  own `index.html` / `script.js` / `styles.css`, but share:
  - `shared/tuner-common.js` + `shared/tuner-common.css` — Reference
    Pitch, Tuning Standard/temperament math, Spectrum Analyser, Input
    Monitor, **Test Tone** (`createTestTone`, `updateTestToneVariance`,
    `frequencyToNote`), the Octave Frequency Table
    (`buildOctaveFrequencyTable` / `updateOctaveFrequencyTableRings` /
    `resetOctaveFrequencyTable`), collapsible-panel wiring, transport
    shortcuts (Space/arrows).
  - `shared/strobe-disc.js` — the reusable strobe-disc engine used by both
    `/strobetuner/` (one large hero disc) and `/multistrobe/` (twelve
    small ones): `buildStageGeometry` (shared 180°/thin-bezel proportions,
    scale to any case radius), `ringRadiusForOctave` (fixed 9-slot radius
    math — every disc reserves radius space for octaves 0-8 regardless of
    which octaves a given note actually has, so the visual scale never
    changes between notes), `buildDisc`, `addBezelDecoration` (ticks,
    ♭/♯ glyphs, vignette, glass highlight), Goertzel ring analysis
    (`analyzeDisc`/`analyzeRing`), `renderDisc`.
  - A future look/behavior change to either shared file applies to all
    three pages automatically — that's the intended design, lean on it
    rather than re-forking page-local copies.
- `luthier/` (Luthier Tuning) — a live spectrogram: decaying live
  spectrum + peak-hold background curve on a log-frequency axis, a 12 s
  waterfall underneath, full-range/audible toggle, peak-hold mode
  On/Temporary/Off (Temporary = per-bin 2 s hold, then falls at the live
  curve's Decay rate). Loads
  `shared/tuner-common.css` (page chrome, power switch, style-toggle,
  panels) and `shared/tuner-common.js` (only for `setMicStatusFactory`,
  `MIC_MESSAGES`, `wireCollapsibles`, `noteNameForMidi`) — none of the
  pitch/temperament/strobe machinery. Its own `script.js`/`styles.css`
  carry their own `?v=` (independent of the tuner pages' value). No Test
  Tone; for in-browser verification, monkeypatch
  `navigator.mediaDevices.getUserMedia` to return a
  `MediaStreamAudioDestinationNode` stream of synthesized partials.
- **eTutti**: o projeto saiu deste repositório (sessão M1, 13 dez 2026) e mora no repositório
  **privado** `dataehora/batschaueraudio`. Não recriar `etutti/` aqui; o `.gitignore` ignora a pasta
  porque os clones antigos ainda têm nela arquivos que nunca podem ser publicados.
- `binfacevsfarage/` — standalone browser game, deliberately **not**
  linked from the studio nav, blocked in `robots.txt`, and absent from
  `sitemap.xml`. Leave it that way unless told otherwise.

- `shared/site-title.css` — the "beatconfused.com" wordmark link back to
  home (`<a class="site-title" href="/">`) that sits first inside
  `<main>` on every page except the home page itself (which has it as its
  own h1). Same colour in every link state by design. Loaded with its own
  `?v=` on all six pages (five tools + `404.html`).

### Hosting headers / 404 / SEO

- `404.html` (root) is served for unknown URLs by both GitHub Pages and
  Cloudflare Pages (without it, Cloudflare Pages falls back to serving
  `index.html` with a 200). It uses absolute paths only, since it can be
  served at any depth.
- `_headers` is Cloudflare Pages syntax (GitHub Pages ignores it).
  **Keep `microphone=(self)`** in its Permissions-Policy — `microphone=()`
  would block `getUserMedia` on all three tuners. Its CSP is
  `Report-Only`; the only third parties are GA4 (gtag.js) and Google
  Fonts. If a new third-party script/API is added, add it there.
- `og-image.png` (1200×630) is a screenshot of the home hero, shared by
  every page's `og:image`/`twitter:image`. Re-render it if the home icons
  change noticeably.
- The home page's `meta.description` i18n key is the short visible
  tagline; the `<meta>` tags use `meta.pageDescription` (140-160 chars).
  Keep `<lastmod>` in `sitemap.xml` current when a page's content changes.

### Section order convention (tuner-family pages)

All three pages follow the same order: Title → Toggle → Display →
"Input Monitor and Test Tone - Setting up your Microphone" (one merged
panel, collapsed by default) → Spectrum Analyser → "Tuning Standard and
Reference Pitch" (one merged panel) → Frequency Table. This is identical
on all three pages now — Test Tone lives inside the Input Monitor panel
everywhere, not as a separate block.

## ⚠️ Caching gotcha — read before editing shared files or any page script

GitHub Pages (behind Cloudflare) serves `.js`/`.css` with
`Cache-Control: public, max-age=14400, must-revalidate` (4 hours) and
**no version in the URL** by default. The HTML documents themselves are
`max-age=0, must-revalidate` (always revalidated), but each `<script>` /
`<link>` tag's own target is cached independently for up to 4 hours.

This caused two real, live production bugs in one session (see
[PR #52](https://github.com/dataehora/beatconfused/pull/52) and
[PR #53](https://github.com/dataehora/beatconfused/pull/53)): a browser
that had `shared/tuner-common.js` (or a page's own `script.js`) cached
from before a deploy kept using the stale copy — even on a "fresh" page
load — because the file's own cache window hadn't expired yet. A
function added in one file but called from a freshly-fetched sibling
file threw `TypeError: ... is not a function` (or silently resolved to
`undefined`), breaking the whole page's `<script>` from that line down.

**The fix in place**: every `<script src>` / `<link href>` for
`shared/tuner-common.js`, `shared/tuner-common.css`, `shared/strobe-disc.js`,
and each tuner page's own `script.js`/`styles.css` carries a
`?v=20260913` query string across `tuner/index.html`,
`strobetuner/index.html`, `multistrobe/index.html`.

**When you touch any of those files again**: bump the `?v=` value (a
`YYYYMMDD` string is fine) on *every* reference to that specific file,
across all pages that load it. Grep for the old value first:

```bash
grep -rn "v=20260913" --include="*.html" .
```

If you forget, the change will still work for brand-new visitors but can
silently break the page for anyone with a stale cached copy of just one
of the files, for up to 4 hours after deploy — exactly what happened
above. This is a manual, easy-to-forget step; a more permanent fix (a
build script that content-hashes filenames, or automating the version
bump) would remove the footgun entirely and is worth doing eventually.

Note `metronome/index.html` already has its own *different*,
**opt-in** versioning scheme (only kicks in if the page URL itself has a
`?__v=` param — see the `loadVersionedAssets` IIFE there). It predates
this session's fix and hasn't been touched or unified with it.

### Local dev server

`.claude/launch.json` runs `.claude/nocache_server.py` (not
`python -m http.server`) on port 5849 — a tiny wrapper that adds
`Cache-Control: no-store` to every response. Plain `http.server` sends no
caching headers at all, which let the *browser* heuristically cache
scripts for a surprisingly long time and made local edits appear not to
apply without a manual hard-refresh — this bit hard during development
this session. If local preview ever again seems to be running stale code
despite the file on disk being correct, suspect the browser's own cache
first (try a brand new tab, or bump the preview port) rather than the
code.

## Recent history (earlier session: PRs #47–#53, in order)

1. **#47** — reverted the home page's Tuner card icon back to needle-only
   (removed a since-unwanted strobe/meter thumbnail trio).
2. **#48** — redesigned the Chromatic Strobe Tuner home-icon as three
   overlapping "fan" dials (A, B♭, B); changed Octave Strobe's home-icon
   badge "A4" → "A"; **fixed a real pitch-detection bug**: `detectPitch`'s
   clarity score divided by a fixed full-buffer energy figure even though
   the numerator only summed `(size - lag)` samples, systematically
   penalizing low notes — a clean ~110 Hz tone could already fail the
   confidence threshold from lag length alone. Replaced with a proper
   per-lag-normalized autocorrelation (NSDF / McLeod Pitch Method) plus
   first-peak picking (to avoid octave-down misreads on clean tones' exact
   harmonic ties). This is shared logic duplicated in `tuner/script.js`
   and `strobetuner/script.js` — if you ever touch pitch detection, fix
   both (or, better, finally extract it to `shared/`).
3. **#49** — unified section order across all three tuner pages and
   replaced `/tuner/`'s and `/multistrobe/`'s old "one column per
   reference-pitch standard" Frequency Table with the octave-by-note grid
   `/strobetuner/` already had (now the one shared implementation, see
   Architecture above). Removed the per-table duplicate Standard/Key
   selector; added a live text line naming the standard/pitch currently
   shown.
4. **#50** — Octave Strobe Tuner: restored 180° arc (was drifted to 160°
   in earlier work), fixed the "display rescales when a different note
   plays" bug (ring radius now depends on a fixed 9-octave-slot layout,
   not on how many octaves *that specific note* happens to have — see
   `ringRadiusForOctave`), repositioned the octave legend to line up with
   true ring radii (fixed position, note-before-number). Moved the disc's
   full shared appearance/geometry into `shared/` and switched
   Chromatic Strobe's 12 discs to build from it too — they're now
   "adapted copies" of the Octave Strobe disc (180°, thin bezel, ticks,
   monochrome wedges) instead of a separate smaller/colored design.
5. **#51** — merged "Input Monitor" and "Test Tone" into one panel,
   collapsed by default, positioned right after the display on all three
   pages. **Ported Test Tone to `/strobetuner/` and `/multistrobe/`**
   (previously Tuner-only) via a new shared `T.createTestTone` — a real
   oscillator routed to both the speakers and the page's own analyser, so
   it exercises the same detection pipeline a microphone would.
   Octave Strobe bypasses autocorrelation for the *known* test frequency
   (matching Tuner's own approach) purely for note identification; its
   disc's Goertzel rings still analyze the real synthesized audio.
   Chromatic Strobe needs no bypass at all — no single "detected note"
   concept there, so the twelve discs just light up correctly on their
   own. Fixed a genuine bug along the way: a second `.panel-header`
   inside one collapsible block stayed visible while collapsed (the
   collapse-hide CSS rule exempts *every* `.panel-header`) — introduced
   `.panel-subheader` for non-collapsing sub-headings.
6. **#52, #53** — the caching fix described above, found and fixed during
   this session's own final live-site review.
7. **#55** — **fixed a real Goertzel spectral-leakage bug** reported by a
   user: playing a single pure test tone (e.g. A440) on `/multistrobe/`
   lit up several *neighboring semitones'* discs (G♯, A♯, B, G — not
   harmonics, which correctly stayed dark) at close to full strength, and
   the correct A disc's own reading looked jittery. Root cause: each
   ring's Goertzel window (`shared/strobe-disc.js`) was only
   `GOERTZEL_MIN_CYCLES = 6` cycles long with no window function applied —
   a rectangular window's main lobe at that length is ≈±17% of the target
   frequency, several times wider than the ~6% gap between adjacent
   semitones, so a clean tone landed well inside a neighbor's passband.
   Confirmed by simulation (not just the formula) before touching code —
   see the constant's own comment in `shared/strobe-disc.js` for the
   numbers. Fix: apply a Hann window inside `goertzel()` and raise
   `GOERTZEL_MIN_CYCLES` to 36 (verified to push adjacent-semitone leakage
   under ~0.3% almost everywhere on the keyboard); doubled
   `ANALYSER_BUFFER_SIZE` to 32768 (the Web Audio API's own max fftSize)
   so the longer window doesn't get clamped down again for the bottom
   octave; halved `MIN_RING_MAGNITUDE` to compensate for Hann's ~0.5
   coherent-gain factor so mic sensitivity is unchanged. Same fix, no
   separate work needed: `/strobetuner/`'s single hero disc uses the exact
   same shared engine. Also bumped the Test Tone **Fine Tuning** slider
   from 1¢ to 0.1¢ steps (`shared/tuner-common.js` + all three
   `index.html`s) per the same report, to match the Frequency Table's
   hundredths-of-a-Hz display precision.

## Testing notes / caveats

- This environment cannot grant real microphone permission, so "mic"
  functionality was verified structurally (no console errors, correct
  wiring) but never with real live audio input. **Test Tone** (a
  synthesized oscillator, no permission needed) *was* verified
  end-to-end on the live production site for all three pages, including
  confirming the correct disc/ring lights up with ~0¢ deviation.
- The local dev server caching issue (see above) means: if a future
  session's local testing shows unexplained stale behavior, try a brand
  new browser tab or bump the dev server's port before assuming the code
  is wrong.
- The #55 Goertzel leakage fix was verified two ways: a standalone Python
  simulation of the exact windowed-Goertzel math (sweeping every semitone
  offset 0-12 at several candidate cycle counts) before touching the code,
  then structurally on the local dev server — driving Test Tone at 440 Hz
  and reading each disc's `is-active`/`in-tune` classes via
  `javascript_tool` confirmed only the `A` disc lit up, where before the
  fix several neighbors would have too. Not yet re-confirmed on the live
  production site the way #51's Test Tone rollout was.
- A user report that Chromatic Strobe's Frequency Table appeared "empty"
  was investigated thoroughly and could not be reproduced anywhere
  (local dev, then the live site) — the table was correctly populated in
  every check. Almost certainly a stale-cache symptom on the reporter's
  end (see the caching section above — this was *before* the #52/#53
  fixes existed, so it's very plausible). Worth a quick re-check if it's
  ever reported again, but treat it as resolved by the caching fix unless
  a concrete repro shows up.

## Possible follow-ups (not done, not blocking)

- Pitch detection (`detectPitch`) is still duplicated between
  `tuner/script.js` and `strobetuner/script.js`. Low urgency, but if it's
  touched again, consider finally moving it into `shared/`.
- `shared/strobe-disc.js`'s `DEFAULT_GEOMETRY` is now effectively dead —
  both real callers (`tuner-family` pages) always pass explicit geometry
  via `buildStageGeometry`. Harmless to leave, fine to remove if it's
  ever confusing.
- `metronome/`'s opt-in `?__v=` cache-busting scheme predates and is
  inconsistent with the static `?v=` scheme now used on the tuner pages.
  Worth unifying if metronome's own assets ever need a forced-refresh fix
  like #52/#53.
- No automated tests exist anywhere in this repo; all verification is
  manual/in-browser. If a testing setup is ever wanted, there isn't one
  to extend — it'd be new infrastructure.
- Even after #55's fix, the bottom octave (A0/A♯0/B0, and to a lesser
  extent A1-ish) still gets less semitone selectivity than the rest of
  the keyboard, because their rings' desired 36-cycle window would exceed
  `ANALYSER_BUFFER_SIZE` (32768, already the Web Audio API's max fftSize)
  and gets clamped shorter. Not reported as a problem by any user yet —
  flagging it here since it's an inherent, understood limitation rather
  than an oversight, in case very-low-note leakage is ever reported.

### Later sessions (summary)

- **#63–#67** — Luthier Tuning (`/luthier/`): spectrogram, home card,
  og-image re-render, site-title link on every page, peak-hold modes
  (Temporary default).

## Workflow conventions observed this session

- The user writes in Portuguese (pt-BR). Reply in Portuguese.
- User wants autonomous commit → PR → merge after finishing a unit of
  work, without asking first (confirmed repeatedly).
- Commits/PRs end with the Claude Code attribution lines currently in use
  (see any recent commit/PR for the exact wording — it's supplied
  per-session and may change).
- Prefer small, reviewable PRs over one giant one; this session shipped 7
  separate PRs (#47–#53) rather than one mega-PR, and that was well
  received implicitly (no pushback).

## Liebling / Minimic (R4MIC + R5MIC, 29 Nov 2026) — USB-C microphone, two-way capture

`minimic/` (product **Liebling**, brand Batschauer): one-board USB-C class-compliant mic for accordion bayan (live / small home studio),
72 x 22 x 1.0 mm, plug USB-C at the centre of the long side (the board is the phone's "chin"), no case. Concept = `minimic/SPEC.md`
(Chat owns it; agents never edit it; **the R4MIC block at the top is the base case**, the R3MIC block and the old sections below it
are history, valid only where R4MIC says nothing). Agents `mic-eletronica`, `mic-firmware`, `mic-design` (`.claude/agents/`) each own a
folder + report (`ELETRONICA.md`, `FIRMWARE.md`, `FIT_CHECK.md`; reports in Portuguese, each ends with "Perguntas para o design"; the newest
section is at the top). **Nothing is bought, quoted on a portal or routed until J says so** (phase 2 = purchases; **never route** before J
asks explicitly: also in memory). **Placement gate P is APPROVED (R5MIC 1, 29 Nov night)** for `pcb/kicad_r4/liebling_r4.kicad_pcb`, but **routing starts only when J asks**: the rules are written in `minimic/pcb/ROTEAMENTO_R4.md` (R1-R14, with distances and open placement questions); the `roteamento` agent never moves a part and nothing has been routed.
- **R4MIC base case:** per channel two capture paths. **Mid/high: Primo EM297M1Z1** (cardioid electret, 10 x 4.5, rear pads HOT/GND,
  rear ports on P.C.D. 4.86) on the front face; **bass: IM72D128V01** (omni, PDM, STEP from Infineon is J's, kept OUT of the repo) beside it.
  Converter **TLV320ADC5120** (pin-for-pin + register-compatible with the ADC3120, stock 581 on JLCPCB vs 37, cheaper; ADC3120 = fallback):
  ch1/ch2 analog differential (Primo, 10 k, AC), ch3/ch4 PDM (MEMS, one data line on the old MICBIAS pin = GPI2, clock on GPIO1). **With
  2 analog + 2 PDM the MICBIAS pin becomes the PDM input, so the capsules are biased from filtered +3V3A through RL 2.2 k** (datasheet SBASA91A
  8.3.9). The PGA (0-42 dB, 0.5 dB) acts only on the analog channels; the MEMS gain is digital in the DSP (`G - 12 dB`, equal acoustic level at G = 12 dB).
  RP2350A (153.6 MHz, 12 MHz xtal) is the **TDM master**: BCLK = clk_sys / 25 = 6.144 MHz (exact 128 x 48 kHz), 4 slots x 32 bits.
  **USB UAC1** (2 ch, 24 bit, 48 kHz; TinyUSB 0.18 has only UAC2, so it is an app class driver). Foam sleeve **E1** (straight) over each
  tip up to the ENIG zone contour at x = 13 / 59 (3.5 mm chamfers into the 0.7 mm edge line), rigid chin.
- **R4MIC files:** schematic `minimic/pcb/schematic_r4.py` -> `pcb/kicad_r4/` (ERC 0/0, netlist check; derived by script from the frozen
  V1 `schematic.py`) + `footprints_r4.py` (WQFN-20 RTE0020A read from TI's drawing, Primo footprint with the Edge.Cuts D6 cut and tab; **pad
  positions read from the datasheet image, to confirm with the part**), `PINOS_R4.md` (contract with the firmware), `bom_r4.csv`,
  `custo_r4.py` (10 / 100 units: about US$ 47-52 / 28-29 per board, Primo ~half at 100), `ganho_r4.py` (gain structure), placement
  `posiciona_r4.py` (KiCad python, derived from `build_board.py`; DRC 0 violations, parity 0, nothing routed; envelope `design/pcb_envelope_v5.json`,
  art `design/arte_d7.json` from `gerar_d7.py`, foam CAD `luva_e1.py`); renders `design/render_r4.sh` -> `render_realista/cena_r4.py` (Blender 5.3 Steam
  install; **always one tip with foam, the other without**); firmware `minimic/firmware/liebling_r4/` (CMake, `LIEBLING_TARGET=board|pico2`,
  `tools/build.ps1` builds both, `tools/host_test.ps1` = DSP/flow tests on the PC, `tools/check_pins_r4.py`; **`dist/liebling_r4_pico2_test.uf2` =
  the Pico 2 build with a 440 Hz L / 880 Hz R test tone, for J's phone tests; the purchase exception of the SPEC**). V1 firmware
  (`firmware/liebling/`, UAC2 + PDM) and V1 files stay frozen.
- **R5MIC (F5/E7):** high-pass 25 Hz is **2nd order** (-0.57 dB at 41 Hz); UAC1 has an optional **Feature Unit** (host mute + volume = digital OUTPUT gain after the DSP, -60..0 dB, never the PGA; CMake `LIEBLING_FU`, default ON for the board); `tools/build.ps1` writes `dist/liebling_r4_pico2_test_fu.uf2` and `dist/liebling_r4_pico2_test_sem_fu.uf2` (product names say the variant); the phone test table J fills is in `FIRMWARE.md` F5 5.2 and decides FU vs no FU; `host_test.ps1` runs the PC tests with and without the unit. J's purchase exception: Pico 2 + OTG cable + 2 Primo capsules (DigiKey UK). VID/PID are provisional (before selling: Raspberry Pi PID, VID 0x2E8A).
- **Gotchas:** the Chat's render scripts expect a pip `bpy`; here run `blender.exe -b --python script -- args` (they read `sys.argv` after `--`);
  GLB node names of plug/buttons are indices, so `cena_r4.py` classifies parts by position; after a Boolean `me.materials.clear()` resets
  every face's material index to 0 (assign indices AFTER the slots exist); EasyEDA's API refuses after ~15 requests and WebFetch returns
  PDFs as raw files (the harness note gives the path; extract text with `pdftotext`/`pymupdf`); Bash heredocs lose backslashes (use Write/Edit
  for C strings with `\n`). The Primo and TI datasheets were fetched only to read them (kept out of the repo).
- **Open (all in the reports' "Perguntas"):** Primo pad geometry and foam insertion over a 4.5 mm capsule (need the part and a foam sample);
  UAC1 never ran against a host (the Pico 2 test is the first one); TDM bit alignment and a few ADC register bits are datasheet-only; EQ of the
  Primo and the 150 Hz crossover are first guesses until measured; the V1's plug risks (GCT plug limited to 1.0 mm, ESD distance, stock) still apply because the plug did not change.
