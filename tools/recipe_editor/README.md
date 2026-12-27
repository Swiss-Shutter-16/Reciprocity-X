# X-T2 FujiMod recipe builder (v0)

One self-contained file, `recipe_editor.html`. No install, no admin, no network, no external libraries. Double-click it to open it in Edge or Chrome (Firefox works too but saves by download instead of the file picker).

**Schema derived offline; not verified on camera.** Nothing here is camera acceptance. A recipe the editor writes has never been loaded by a camera.

## Use

- **Open files / Open folder / drag and drop** `.JSN` recipe files (the `FUJIMOD/RECIPES` folder of the card).
- Left panel is the recipe list (up to 72, shown as `n/72`). Buttons: New, Duplicate, Rename file (8.3 name), Delete (removes it from the list only), Save (this recipe), Export folder.
- Centre is an X-T2 style menu: black screen, rows with a left label and a value with arrows, three pages (I.Q. page 1, I.Q. page 2, recipe info). Keys: Up/Down row, Left/Right change, PageUp/PageDown page, Delete clears an optional value. The mouse wheel and the arrows on a row also change values.
- Right panel shows live checks (errors, warnings, info) and the exact text that will be saved.
- **Save** uses the browser's save dialog (or downloads the file). **Export folder** writes all recipes into a folder you pick (Chrome/Edge), or downloads `RECIPES.zip` otherwise. Copy the `.JSN` files into `FUJIMOD/RECIPES/` on the card yourself; the editor never touches the card on its own.
- Files that use the other format (`schema_version: 2`, the X-T20 2.11 build) are listed but not editable; they are saved back byte for byte.

## What it writes

Same text layout as the sample set: UTF-8, no BOM, two-space indent, LF, trailing newline (`JSON.stringify(obj, null, 2) + "\n"`). Existing key order is kept; a new key goes after the nearest earlier key in the sample-derived order. Unknown keys, `stock_choices`, `overrides` and `description` are preserved. Half steps are saved as `0.5` style numbers. Details and the evidence class of each field: `research/xt2/2026-12-27-w47-recipe-json-schema.md`.

## Tests

```sh
node tools/recipe_editor/test_recipe_editor.js                       # synthetic checks only; sample round trip is reported UNRUN
node tools/recipe_editor/test_recipe_editor.js --samples "<folder with the sample .JSN files>"
python -m pytest tests/test_recipe_editor.py                         # runs the Node test; set RECIPE_SAMPLES to add the sample round trip
```

The sample set is a third-party card kept outside the repository and is not copied here. The Node test extracts the logic block from the HTML and runs it headless; the UI itself (DOM, file pickers) was only checked by loading the page in Edge and looking at a screenshot, not by an automated browser test.

## Artifact variant (`recipe_editor_artifact.html`)

For publishing as a claude.ai artifact (sandboxed frame). It shares the exact LOGIC block of `recipe_editor.html` (a test fails if they differ) and changes only the UI shell:

- In-page dialogs replace `alert`/`confirm`/`prompt` (dirty-replace, save/export with errors, delete, rename, failures).
- Files are saved through the artifact runtime: `await claude.use('downloads')` then `save({filename, data})`. If that returns null, the page says "Downloads not available here" and nothing is marked saved. There is no file-picker API.
- The downloads allowlist has no `.JSN`, so a single recipe is saved as `NAME.json` and must be renamed to `NAME.JSN`. **Export ZIP** (`RECIPES.zip`) keeps the real `.JSN` names inside.
- Open folder uses the `webkitdirectory` input; drag-drop works.
- Unofficial community tool, not endorsed by Fujifilm or the FujiMod authors. Schema derived offline; not verified on camera.

Tested (offline, nondeployable): `node test_recipe_editor.js` (58 synthetic checks incl. identical LOGIC, no native dialogs/picker/network, meta tags and notices) and a manual run in a Chromium pane from a localhost static server with a mocked `claude.use('downloads')`: fallback message, save, declined, error code, delayed-write rev guard, ZIP bytes, dirty-replace, rename, delete, error confirms. Not run: the real artifact runtime (`claude.use` is mocked), Firefox/Safari, the confirmation prompt of the real downloads capability, any camera.
