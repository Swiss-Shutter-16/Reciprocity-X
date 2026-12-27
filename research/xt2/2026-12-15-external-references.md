# External Fujifilm-modding references and cross-validation of the X-T2 decode

Owner-directed survey (2026-12-15) of the public Fujifilm firmware-modding ecosystem, and where it
corroborates this project's X-T2 4.41 decode. **Evidence class UP (upstream/third-party report)** unless a
line is marked SO (verified against the local firmware image here). Public-web and open-source reading only;
no third-party code is copied into this repository, and no camera, service mode or flash is involved.

## Resources

- **FujiMod** — https://fujimod.com, repo https://github.com/justjake/fujimod (GPL-2.0). An SD-card
  dual-boot firmware mod (it never writes a stock FPUPDATE.DAT). Open-source tooling: a stock `camera-sdk`,
  a USB service/debug protocol crate, a `catalog` of firmware facts, and an emulator (Dynarmic by default)
  whose "native camera startup supports EXR II, X-Processor Pro, XP4, and XP5". The firmware mod itself is
  "not yet open source". Its Dev Tools page notes a camera **service mode** over an "ff80 USB connection"
  (a gated operation here — recorded, not acted on). Shares a Discord with FujiHack.
- **FujiHack** — https://fujihack.org, https://github.com/fujihack (GPL-3.0). Reverse-engineering project:
  RAM/ROM dumps, patched-firmware code execution, a hidden scripting path (`autoactscr`). Hacked models are
  the X-A2 and XF1; the X-T2 is not among them. The wiki (https://wiki.fujihack.org/) returned HTTP 503 on
  every attempt and is unread.
- **libfuji** — https://github.com/petabyt/libfuji (MIT). Fuji PTP property/opcode definitions in
  `lib/fujiptp.h`, plus X Raw Studio profile formats in `fp/` (FP1/FP2/FP3 XML; the `d185` PTP data
  structure exchanged with X Raw Studio). Relevant PTP device-property codes (external USB space, distinct
  from the internal config-store IDs decoded here): FilmSimulation 0xD001, FilmSimulationTune 0xD002,
  DRangeMode 0xD007, WideDynamicRange 0xD02E, HighLightTone 0xD320, ShadowTone 0xD321, ColorMode 0xD008,
  GrainEffect 0xD023. This confirms Fuji treats **Film Simulation, Dynamic Range, Highlight Tone and Shadow
  Tone as separate controls**, supporting the decode's hypothesis that the curve selector's axes are
  Highlight/Shadow Tone with Dynamic Range separate.
- **fffw** — https://github.com/tiredboffin/fffw. Fuji firmware research tools: `ffcompress` implements
  **fflz** ("Fujifilm's LZ of the X-series", closest to Fiala-Greene Algorithm A1, an LZ77 variant, with a
  16K-page hardware decompressor) and `lzss`; `ffun dat2elf` converts a .DAT into an ELF for Ghidra/IDA.
  This project's "method-4 / FFLZ" is the same family; "method 4" is this project's own label.

## Independent corroboration of this project's X-T2 4.41 decode

From FujiMod's open catalog (`catalog/bodies/xt2/body.json`, `catalog/soc/xpp/soc.json`,
`catalog/firmware/xt2/4.41/firmware.json`). FujiMod's X-T2 record borrows many values from the X-T20
("xt20-discovery"), so the agreement is on **structure and addresses**, not borrowed measurements.

- **SoC**: X-Processor Pro (catalog id `xpp`), two Cortex-A7 cores (armv7a). Matches this project's finding.
- **Unit-6 runtime base 0x13d4000 — VERIFIED locally (SO).** FujiMod records: "X-T2 4.41 section 5 at
  0xcf8200 sets the attribute of 0x13d4000-0x3fffffff to 3." Disassembling the local image at 0xcf8200
  confirms it exactly: `movw/movt r0 = 0x13d4000; mov r1 = 0x40000000; mov r2 = 3; bl 0xcf7cf0`. Two
  independent decodes agree on the unit-6 base address this project uses.
- **Tone-curve record format**: FujiMod's development tone curve is "28 u16 values rising evenly from 0x800",
  matching this project's 28-u16 14-bit curve records (stride 0x48) at unit-5 0xfa2b00.
- **DAT provenance (UP)**: X-T2 4.41 update sha256
  `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25`, size 53543964; boot ROM at 0xFFF00000,
  size 32768, sha256 `632445259ac679bf36281ea3f707b127759e0802bd507ba2b8d5b926492fd59f`; a cfgdata pointer
  at 0x1025344.

## New leads to verify locally (UP → SO to-do)

- cfgdata pointer at 0x1025344 (relate to the config store read here via `store[id]` / 0xce323c).
- Still-development color unit at 0xfff47000; still-only tone stage at 0xfffac000 with a matrix at +0x204 and
  "tone slots" at +0x21c / +0x258 / +0x294 — candidate destination of the blended curve.
- Routine 0x160cd28 copies a 28-u16 calibration curve from store offset 0x1cc000 into development parameters
  programmed at 0xfffa9048..0xfffa9088; 0x334C000 is the flash location **backing** that calibration data (the
  source side), not a destination — this is a development-parameter path, not a persistent flash write.
  (FujiMod marks this `flash_calibration` entry as borrowed from X-T20 2.11, not measured on an X-T2.)

## Boundaries

Owner-directed public reading. FujiHack/FujiMod/libfuji/fffw are GPL/MIT third-party projects; none of their
code is copied into this private repository. No camera operation, service mode, or flash is implied or taken;
the service-mode note above is recorded only. The X-T2 firmware image and derived units stay in local custody
as before.
