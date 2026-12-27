# Reciprocity-X

Offline research notes and host-side tools for the Fujifilm X-T2 (firmware 4.41) and for
FujiMod-compatible recipe files, plus a single-file recipe editor.

**Unofficial. Not affiliated with, authorised by or endorsed by Fujifilm or by the FujiMod authors.**
"Fujifilm", "X-T2" and "FujiMod" are names of their respective owners and are used only to say what
this material is about.

## Recipe Builder

A single-file, offline web page for building and editing FujiMod X-T2 recipe (`.JSN`) files with an
X-T2 style menu. No install, no account, no network. **Start here: [docs/RECIPE-BUILDER.md](docs/RECIPE-BUILDER.md)**
(step-by-step guide).

- **Use it online (no download):** https://claude.ai/artifact/BTbx674jDBWpe6gJCuXJrq
- **Download for desktop:** [recipe_editor.html](https://github.com/Swiss-Shutter-16/Reciprocity-X/releases/latest/download/recipe_editor.html) from the [latest release](https://github.com/Swiss-Shutter-16/Reciprocity-X/releases/latest) (save the file, double-click it, works offline in Edge/Chrome)

**Recipe Builder created by Swiss-Shutter-16 (MIT).** Unofficial. The file format was derived offline and
recipes it writes have never been loaded into a camera by us; see the guide's limits section.

## Status (please read)

- This is **offline research**. Nothing here has been verified on a camera, except where a note
  explicitly says the owner reported it. Treat every claim in `research/` as a claim, with the evidence
  class the note gives it.
- **No firmware is included.** There are no firmware images, dumps, RAW files, camera backups or
  vendor binaries in this repository, and none should be added. Anything that needs firmware expects
  you to supply your own, legally obtained copy.
- **Flashing, service mode and any other camera modification are out of scope** and entirely at your
  own risk. Nothing here is a procedure for them, and nothing here has been accepted on hardware.
- The recipe editor writes `.JSN` files that have **never been loaded by a camera**. Its schema was
  derived offline from a third-party sample set that is not redistributed here.
- Many notes under `research/xt2/` cite scripts, replay inputs and evidence that stayed in the
  original private working repository and are not included. Some relative links therefore do not
  resolve, and some notes cannot be reproduced from this repository alone.

## What is in here

| Path | What it is |
| --- | --- |
| `docs/RECIPE-BUILDER.md` | Plain-language user guide for the recipe builder. |
| `tools/recipe_editor/` | Single-file HTML editor for FujiMod X-T2 `.JSN` recipes, its README and an offline Node test. |
| `tools/xt2_*.py` | Host-side Python helpers (white balance, calibration steps, config survey, action mode and similar). |
| `tests/` | Offline unit tests for those helpers. |
| `research/xt2/` | Authored research notes: method, findings and addresses written as text. |

## Running the tests

```sh
node tools/recipe_editor/test_recipe_editor.js     # recipe editor, synthetic checks only
python -m pytest tests -q                           # Python helper tests (Python 3.12, pytest)
```

The recipe editor's round-trip against real sample recipes is reported as UNRUN unless you pass
`--samples <folder>` with your own copies.

## Credits

- The **FujiMod** project and community (https://fujimod.com, https://github.com/justjake/fujimod,
  GPL-2.0) for public documentation, catalog facts and the recipe format this work interoperates with.
  No FujiMod source code is copied here.
- **henrikx**, `henrikx/fujifilm-x-t2-cfw` (MIT): read for facts and addresses on X-T2 4.41 SD start.
  Credited with thanks; see `THIRD_PARTY.md`.
- **openfugaku** (`openfugaku/openfugaku-tools`) for the public emulator work referenced in the notes.
- **fffw** (tiredboffin, MIT), **libfuji** (petabyt, MIT) and the **FujiHack** project (GPL-3.0) for
  public format and method documentation, cited as references only.

See `THIRD_PARTY.md` for licences and `SECURITY-AND-SCOPE.md` for scope and reporting.

## Licence

MIT, see `LICENSE`. Third-party material keeps its own licence; see `THIRD_PARTY.md`.
