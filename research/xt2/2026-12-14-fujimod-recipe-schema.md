# FujiMod recipe file format (owner-supplied SD card, v0.2.6)

**Author:** Claude Cloud (Execution Coordinator). **Date:** 2026-12-14.
**Source:** the owner's own FujiMod SD card (`fujimod-sd-card-0.2.6.zip`, 64 files), inspected locally and
not committed in full (see "What stays out" below). **Evidence class:** static observation of the
owner's own files; schema described in our own words. No FujiMod binary was disassembled.

## Correction: FujiMod is X70-based, run on whatever body the owner chooses

The owner clarified (2026-12-14, chat): **FujiMod's firmware is based on the X70 and gets modded/mapped
for whichever camera body it's run on.** That resolves an apparent mismatch — this SD card's
`FUJIMOD/SYSTEM/X70-110/` folder and every recipe's `"source_attribution": "Fuji X Weekly; X70 mapping"`
reflect the X70 base, not the body the owner actually runs it on (their X-T2). Not an error on either
side; just the project's naming.

## What's on the card
- `FUJIMOD/RECIPES/*.JSN` — **54 named preset files.** This is the real tunable surface for film-sim-style
  looks; no firmware rebuild needed to add, edit or remove one.
- `FUJIMOD/SYSTEM/X70-110/{A.JSN,STATE.JSON}` — install/boot bookkeeping (content-store hashes, a staged
  A/B generation counter). No personal data.
  `A.JSN` maps `/boot/fujimod.bin`, `/firmware.patch`, `/lib/extensions.bin`, `/etc/ssl/cert.pem` to
  SHA-256-named blobs in `FUJIMOD/SYSTEM/STORE/` — i.e., the actual compiled mod artifacts, content-addressed.
- `FFBOOT.BIN`, `FFSYS.BIN`, `FM_EXR2.BIN` — small boot-handoff binaries (the SD-boot bootstrap mechanism
  the public repo's README describes). Not inspected further here.

## Recipe JSON schema (fields observed across the 54 files; types and example shape only — no
owner/third-party recipe content reproduced verbatim)

```jsonc
{
  "protected": true,            // bool: library preset, not user-edited
  "v": 1,                       // schema version
  "name": "<string>",           // display name
  "author": "<string>",         // curator credit (third-party, e.g. a Fuji X Weekly contributor)
  "source_url": "<url>",        // where the recipe was published
  "source_attribution": "<string>",
  "film_simulation": "<Provia|Velvia|Astia|Classic Chrome|Classic Negative|Eterna|Pro Neg. Std|Pro Neg. Hi|Sepia|Monochrome Red|...>",
  "dynamic_range": "<dr100|dr200|dr400|...>",
  "white_balance": "<auto|daylight|...>",
  "white_balance_red": <int>,   // WB shift, signed
  "white_balance_blue": <int>,
  "highlight": <int>, "shadow": <int>, "color": <int>, "sharpness": <int>,
  "high_iso_nr": <int>,
  "iso": <int>,                 // -1 = auto
  "auto_iso1": {"base": <int>, "maximum": <int>, "min_shutter_denominator": <int>},
  "grain_roughness": "<weak|strong|...>", "grain_size": "<small|large>",
  "color_chrome_effect": "<weak|strong|off>", "color_chrome_fx_blue": "<weak|strong|off>",
  "stock_choices": {"values": [{"setting": "<string>", "value": "<string>"}]},  // raw stock-menu overrides
  "description": "<string>"     // free text, sometimes notes a hardware limit, e.g. a value the
                                 // body's stock firmware doesn't support being approximated
}
```

Key finding: **every recipe layers adjustments on top of a *stock* `film_simulation` name** (Provia,
Velvia, Classic Chrome, etc.) — FujiMod is not shipping a new rendering engine per recipe, it is
selecting a stock simulation plus tone/color/WB/grain/ISO parameters, some pushed past the range the
body's own stock firmware exposes (a `description` field was observed noting an unavailable value being
approximated). This is consistent with the owner's "film simulations not typically available for my
sensor" — read as **extended-range stock parameters**, not confirmed as new algorithms, until the mod's
own firmware source is public.

## What stays out of the repo (and why)
- **The owner's camera serial and internal-configuration dump** (a separate upload, `fujimod-files-...zip`):
  contains the camera's serial number in plain text and a 2 MiB dump of internal configuration memory
  read over the service-mode layer. **Local scratch only, never committed, never sent anywhere else.**
- **The compiled FujiMod binaries** (`/boot/fujimod.bin`, `/firmware.patch`, `/lib/extensions.bin`, the
  `STORE/*` blobs, `FFBOOT.BIN`/`FFSYS.BIN`/`FM_EXR2.BIN`): these are a third party's current **not-yet-
  open-source** compiled artifacts. Committing or disassembling them is a separate decision this note does
  not make; nothing here does that.
- **The 54 recipe files verbatim**: each carries third-party authorship/attribution (Fuji X Weekly
  contributors) whose licensing for redistribution here is unconfirmed. The schema above is written in our
  own words; no recipe's actual curated values are reproduced.

## Relevance to the fine-tuning track
This is the "settings-only tuning" surface flagged in `fujimod-xt2-plan.md` as unconfirmed — now
confirmed to exist. A candidate recipe for one of our own measured film-sim fingerprints
(`research/xt2/reference-capture/filmsim-transforms.json`) is just a new `.JSN` file in this schema: pick
the closest stock `film_simulation`, then set `color`/`highlight`/`shadow`/WB-shift/grain/`color_chrome_*`
to approach the measured chroma ratio, hue shift and tone curve. No firmware rebuild, no binary
modification — write a JSON file, copy it to the SD card, test with the chart, iterate.

## Offline file interchange (XT2-RECIPE-IO-1)

The editor previously saved a null stock block, a numeric stock value
and a blank stock setting that the vocabulary reader rejected. Both
tools now require nonblank string pairs and preserve exact spelling.
The editor still accepts an omitted version for legacy drafts. Export
supplies integer version 1 without changing the input dictionary.

The single-file and library commands reject duplicate JSON keys,
nonstandard numeric constants and files larger than 65,536 bytes before
reporting recipe validity or slot counts. Export checks the encoded
bytes before creating a new file. This is the tools' interchange limit,
not a measured camera limit.

Run `python3 -B -m pytest -q tests/test_fujimod_recipe*.py` from the
repository root. All 39 tests passed with authored inputs, including
a file exactly at the limit and a rejected one-byte overrun. The
vocabulary check concerns file spelling only. No camera test ran.
