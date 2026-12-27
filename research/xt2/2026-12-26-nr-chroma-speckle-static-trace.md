# X-T2 4.41 NR chroma and speckle stages: static trace (W27)

Scope: ledger rows F073 Color NR Low, F074 Speckle NR Only, F075 Full NR Off. Evidence class: **static** only (stock X-T2 4.41 firmware read offline; nothing run, no camera, no photographs). Base: `8caa8db`. Labels: **static** = read from bytes or disassembly; **hypothesis** = unproven reading; **rejected** = checked and discarded.

## Method and identity

- Input: `FWUP0010.DAT`, SHA-256 `dd02ec5a862cf0e6f03a519a600ed99435efa442848249945b13ca6d78fabb25` (checked before anything else; the tool refuses any other file).
- The payload is inverted byte-wise, then two method4 (FFLZ) code images are decoded with `tools/xt2_fw/fflz.py` and checked by digest.
  - Image 0: runtime base `0xb51000`, 4584284 bytes, DAT offset 2294364, SHA-256 `992b9f207182cc10ab28e777a44cbcaac6fc15bfad14a977a943819cb0c7433e`.
  - Image 1: runtime base `0x13d4000`, 7168000 bytes, DAT offset 4457052, SHA-256 `303af230324e4ffe536d590b78d0ab4f94d8f8799079e9b96e13b434d7165222`.
- Every address below is a **runtime address** (base plus offset in the decoded image), not a DAT file offset. Code is ARM (A32), read with capstone 5.0.6.
- Reproduce: `python3 -m tools.xt2_fw.nr_static_trace /path/to/FWUP0010.DAT` (about 3 s, prints JSON, writes nothing). Test: `python3 -m pytest tests/test_xt2_nr_static_trace.py` (the DAT-dependent test skips when the file is absent; `XT2_441_DAT` overrides the default path).
- Not in the DAT: camera-resident calibration data (read through `0xce323c`, `0xce35e4`, `0xce35f4`, `0xce3664`, `0xd0e160` from a buffer pointed to by `*0x1025344`). Anything that depends on those values cannot be recovered here.

## How the stock NR setting is represented

- **static**: menu property `0x1d1` is `UI_SETP_NR`. Its translation table is at `0xe8c014`, nine 16-byte rows; word 0 is the key and word 3 the PTP code: key 0..8 gives `0x8000 0x7000 0x4000 0x3000 0x2000 0x1000 0x0 0x6000 0x5000`. So key = NR + 4 (NR -4 is key 0, NR +4 is key 8), matching the public PTP values.
- **static**: the setting byte is `settings_base 0x119f25c + 0x405`, stored by the setter `0xbfbc48`.
- **static**: the RAW-development packer `0x16e0e48` (log string `reccfSetDevelopParaNoiseReduction` at `0x199bb1c`) switches on context byte `0x46c` (0..8) and writes the same PTP codes to develop-parameter word `+0x24d`. Default case `0x2000`. Context `0x46c` is therefore the stock NR key. This is one value; no second chroma value is written next to it.
- **static**: for JPEG processing `0x167a578` copies context `0x46c` to the ISP parameter struct, and `0x157a790` (jump table at `0x157a7a4`) writes it unchanged to input byte `in[0x89]`. One NR key, one byte.

## The 12-unit publication structure

**static**: `0x1565c20` builds a profile of `0x1674` bytes from the input struct; `0x15c5148` and `0x15c52d8` publish it in up to 12 hardware blocks selected by a 12-bit mask. The numbers below come from the tool's JSON.

| bit | profile offset | register table (words) | first register |
| --- | --- | --- | --- |
| 0 | +0x002 | `0xfa4484` (36) | `0xfffab000` (last `0xfffab08c`) |
| 1 | +0x08a | `0xf9e918` (12) | `0xfffac000` |
| 2 | +0x0f2 | `0xfa41fc` (14) | `0xfffac100` |
| 3 | +0x1f0 | `0xf9e7c8` (6) | `0xfffad000` |
| 4 | +0x2b6 | `0xf9e9a8` (59) | `0xfffad200` |
| 5 | +0x392 | `0xf9e8e8` (4) | `0xfffbc000` |
| 6 | +0x10ac | `0xfa4634` (107) | `0xfffbb100` |
| 7 | +0x1252 | `0xf9e69c` (24) | `0xfffbb000` |
| 8 | +0x12a0 | `0xf9e4bc` (40) | `0xfffbc100` |
| 10 | +0x270 | `0xf9e810` (18) | `0xfffad100` |
| 11 | +0x1338 | `0xfa398c` (92) | `0xfff47000` |

Bit 9 (+0x39c, stage `0x1570f48`) was not resolved to a register table.

## What reads the NR key

**static**: `in[0x89]` is read by `0x1571c1c` (the stock NR strength stage described in `native250-luma-off.md`, whose channel assignment that note leaves outside the observed code; tables `0x196db18` and `0x196da94`, indexed by `in[0x53]*9 + in[0x89]`), by `0x1572460` (tables `0x196e518` and `0x196e718`, indexed by `group*9 + in[0x89]`), and by the helpers `0x1566c14`, `0x15697b4`, `0x156df5c` and `0x15702b0`. Function boundaries near `0x15729e0` and `0x1573484` were assigned by a backwards scan for a prologue and are approximate.

**static**: stage A (`0x1571c1c`) and stage B (`0x15721a8`) are enabled by `in[2]` and `in[4]`, which `0x1579334` derives from calibration mask bytes (calibration `0x9150` and `0x9346`) and the shooting mode, not from the user NR key. The user key only selects table rows once a stage is enabled.

**static**: `0x1572460` is called from `0x1565f48` under gate `in[0x25]` and writes profile `+0x10ac`, hardware unit bit 6 (`0xfffbb100`, 107 registers). It builds four 0x18-byte calibration records through `0xd0f3fc` from table `0x196df78[rec*15 + in[0x4d]]`, the same record layout stage B uses.

## What was searched, and the result

| Question | Searched | Result |
| --- | --- | --- |
| A string naming a chroma NR, speckle or hot-pixel stage | case-insensitive byte search of both images for `speckle`, `hot pix`, `hotpix`, `chroma_nr`, `chromanr`, `denois`, `dark frame`, `lenr`; wider grep for noise, chroma, NR, long exp | **static**: none of those patterns occur (the tool asserts an empty result). Names that do occur: `UI_SETP_NR` (`0xe05464`), `UI_SETP_R_NOISE_DEC` (`0xe0277c`), `UI_SETP_RAW_DEV_NR` (`0xe08260`), `UI_SETP_CHROMA` (`0xe02a18`), `reccfSetDevelopParaNoiseReduction` (`0x199bb1c`), `[DIS][RAWYC]YC_NR` (`0x1913394`, no code reference found). |
| A second user setting that feeds chroma or speckle | property-name table (1138 `UI_SETP_*` names resolved through the name dispatcher that starts at `0xb62794`) | **static**: the only noise names are `0x1d1` NR, `0x39d` RAW_DEV_NR and `0x25` R_NOISE_DEC. `0x42`/`0x43`/`0x44` CHROMA are display chroma (hypothesis, name only). |
| A separate chroma value next to the NR key | develop-parameter packer and ISP input struct | **static**: none; one key reaches `in[0x89]` and `+0x24d`. |
| An "all filters off" path | gates of `0x1565c20` | **static**: none identified. The gates listed for `0x1565c20` test `in[]` fields filled from calibration mask bytes and mode rows; none was found to be driven by NR key 0 or 8. (Not every `in[]` field was traced to its source.) |

## Findings per row

- **F073 Color NR Low: no separately identified chroma stage.** **static**: there is no named, separately keyed chroma-NR path in 4.41. NR -4..+4 is one nine-step key. **hypothesis**: unit bit 6 (`0x1572460`, `0xfffbb100`) is an NR-key-dependent block distinct from the 36-word stock-NR unit 0 (filter identity unproven) and could be a chroma or spatial NR block; nothing in the firmware labels it, so it is a candidate only. The earlier -2/-4 capture did not list this unit among the matched blocks, so its response to the key is unobserved.
- **F074 Speckle NR Only: no speckle or hot-pixel stage identified.** Nothing named it, and no stage was found whose inputs are a speckle control. **open**: unit 0's filter identity is unproven. `native250-luma-off.md` states that channel assignment is outside the observed code and that the independently writable fields identify neither a luma-only nor a chroma-only strength, and this trace adds no evidence either way. A speckle reading of unit 0 is therefore neither confirmed nor excluded, and a luma-only reading is only a **hypothesis**. Pixel-defect mapping (`UI_SETP_PIXELMAPPING`, `0x2b`) exists as a menu property; whether it relates to this path was not traced (open).
- **F075 Full NR Off: no disable path found.** NR key 0 and key 8 are ordinary table rows; stage enables do not come from the user key. A request for "all NR off" would need the calibration values behind the key rows, which are not in the DAT. **hypothesis**: the lowest key row yields small coefficients, not zero; unverified.

## What is still unknown

- Calibration values behind `0x196db18`, `0x196da94`, `0x196e518`, `0x196e718` (camera-resident, not in the DAT), so the numeric NR -4..+4 mapping to any coefficient is not recoverable here.
- What unit 6 (`0xfffbb100`) filters, and unit 9 (`+0x39c`).
- Whether any register in the 107-word block changes between NR keys (needs the same matched capture unit 0 got, with a run on a device; out of scope here).
- The meaning of `UI_SETP_R_NOISE_DEC` (`0x25`) and the `YC_NR` string.

Nothing here upgrades any ledger row; F073 to F075 stay open.
