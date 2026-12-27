# W47f: FujiMod X-T2 recipe `.JSN` schema, derived offline

Status: offline, nondeployable. **Schema derived offline; not verified on camera.** Companion to `tools/recipe_editor/` (single-file recipe builder). Branch `claude/xt2-w47f-recipe-editor`, coordination #811.

## Sources and evidence classes

| Tag | Source | Notes |
| --- | --- | --- |
| **S** | Third-party sample set for X-T2 4.41, test build dated 2026-12-27: 53 files in `FUJIMOD/RECIPES/`, kept outside the repository (local path withheld). Read only; no file copied. The same package's `README.txt` and `RECIPES-CREDITS.md` give the limits quoted as **D** | Observed values and key order. Format marker `"v": 1` in all 53 |
| **D** | Statements in that package's README/credits and in an upstream reference (details withheld) | Third-party statements, not our measurement |
| **U** | Unverified by us: bounds the samples do not reach, names not seen, empty values | Warned in the editor, never claimed |
| Ours | The X-T2 recipe/NR/WB notes (`2026-12-20-upstream-xpp-recipe-nr-wb.md`, `2026-12-14-fujimod-recipe-schema.md`) and the parity matrix | Same schema family; no new capture here |

Other format seen: an X-T20 2.11 build (`schema_version: 2`, nested `white_balance`, `shooting`, `grain` objects, spellings such as `PRO Neg. Std`, `Acros+R`). The X-T2 set uses the flat `v: 1` form. The editor lists v2 files read-only and keeps their bytes. A film-name spelling caution from the feature-gap study applies: v1 samples spell `Pro Neg. Std` and `Acros Red`, the v2 set spells `PRO Neg. Std` and `Acros+R`; which one the X-T2 loader resolves correctly is not established here.

## Text layout (S, all 53 files)

UTF-8, no BOM, LF only, two-space indent, one trailing newline; equal to `JSON.stringify(obj, null, 2) + "\n"` for every file. 24 distinct key orders occur, with no pairwise conflict; they all follow one merged order (below), so the editor keeps each file's order and places new keys by it.

Merged order: `protected, v, name, author, author_url, source_url, source_attribution, film_simulation, dynamic_range, grain_roughness, grain_size, color_chrome_effect, color_chrome_fx_blue, white_balance, wb_kelvin, white_balance_red, white_balance_blue, highlight, shadow, color, sharpness, stock_choices, high_iso_nr, clarity, iso, auto_iso1, overrides, description`.

## Fields

| Key | Type | Values / range in the editor | Present | Evidence |
| --- | --- | --- | --- | --- |
| `protected` | bool | true/false | 53/53 (all true in S) | S; false for new recipes is U |
| `v` | int | 1 | 53/53 | S |
| `name` | text | up to 30 chars (warn beyond) | 53/53 | S (max seen 30; real limit U) |
| `author`, `source_url`, `source_attribution` | text | any | 53/53 | S |
| `author_url`, `description` | text | optional | 14, 46 | S |
| `film_simulation` | text | seen: Provia, Velvia, Astia, Classic Chrome, Classic Negative, Eterna, Pro Neg. Std, Pro Neg. Hi, Sepia, Monochrome Red, Acros Red. Offered but unseen: Monochrome, Monochrome Yellow, Monochrome Green, Acros, Acros Yellow, Acros Green | 53/53 | S; extras U |
| `dynamic_range` | text | `dr100`, `dr200`, `dr400`, `dr_auto` | 53/53 | S |
| `grain_roughness` / `grain_size` | text | `weak`,`strong` / `small`,`large`; absent = off; seen together 21/21 | 21 | S |
| `color_chrome_effect`, `color_chrome_fx_blue` | text | `weak`,`strong`; absent = off (`off` appears only in v2) | 16, 14 | S |
| `white_balance` | text | `auto, daylight, shade, fluorescent_1..3, incandescent, underwater, kelvin, custom_1` seen; `custom_2`, `custom_3` offered (U) | 52/53 | S |
| `wb_kelvin` | int | 2500..10000 (31 stock steps assumed, 250 K grid: U); present exactly when mode is `kelvin` (13/13) | 13 | S/D; grid U (samples are mostly off-grid and the camera is said to snap) |
| `white_balance_red`, `white_balance_blue` | int | -9..+9 (observed -5..+9 and -9..+7; stock bound U) | 52 | S/U |
| `highlight`, `shadow` | number | -2..+2 in half steps (half steps seen as 0.5 style numbers; the sample set carries whole-step `overrides` for them) | 53/53 | S/D |
| `color` | int | -4..+4 (absent in 3 monochrome files) | 50 | S |
| `sharpness` | int | -4..+2; warning outside the seen -2..+2 | 53/53 | S/D; lower bound U |
| `clarity` | int | -5..+5; absent means 0 | 9 | S/U |
| `high_iso_nr` | int | -2..+2 (README: at most -2 downward; -2 and 0 seen) | 53/53 | S/D |
| `stock_choices` | object | the editor's LUMA NR OFF toggle writes exactly `{"values":[{"setting":"noise_reduction","value":"luma_off"}]}`; other content is preserved | 20 | S |
| `iso` | int | -1 = auto in all 53; fixed values 100..12800 are U | 53/53 | S; fixed values U |
| `auto_iso1` | object | `base` 100..6400 (seen 200, 500, 640, 1600), `maximum` 400..6400 (seen 1600, 3200, 6400), `min_shutter_denominator` 1..4000 (only 60 seen); base must not exceed maximum | 53/53 | S/D; bounds U |
| `overrides` | object | preserved, not interpreted (`xprocessor4` whole-step highlight/shadow) | 7 | S |

Filename rule used: 8.3, uppercase `A-Z 0-9 _ -`, extension `.JSN`; all 53 sample names comply (10 to 12 characters). Limit 72 recipes (D). Whether the camera accepts other 8.3 characters is U.

## Proof obtained

Run on the author's Windows PC with Node 26.15.0, no network:

- Byte round trip of all 53 sample files through parse and serialize: 53 identical, 0 mismatches.
- Canonical key order check: 53 of 53; no-op edit of every field leaves all 53 files identical; 53 file names pass the 8.3 rule; validation errors 0, warnings 0 (12 informational Kelvin-grid notes).
- 58 synthetic checks (dirty-after-write rev guard, clamping, key placement, filename and 72-recipe rules, ZIP and CRC32). The ZIP produced by the tool passes `zipfile.testzip()`.

## Not shown

No recipe written by the editor has been loaded by a camera or by the mod's own parser. Ranges marked U are guesses from stock or from observed values. The UI was looked at through a headless Edge screenshot only; there is no automated browser test, no check of the browser file pickers, and no test in Firefox or Safari.
