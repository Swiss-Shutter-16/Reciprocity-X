# X-T2 Recipe Builder: user guide

*Recipe Builder created by Swiss-Shutter-16 (MIT). Unofficial; not affiliated with or endorsed by Fujifilm or the FujiMod authors.*

## What it is

A single web page that lets you build and edit film-simulation "recipe" files (`.JSN`) for the Fujifilm X-T2 with the FujiMod community firmware, using a screen that looks like the camera's own menu. It runs in your browser, works **offline**, needs **no install** and no account, and sends nothing anywhere.

It does not include any firmware and no third-party recipe samples. It never touches your SD card by itself: you copy the files over yourself.

## Before you start: what to expect

- The recipe file format was worked out **offline** from a third-party sample set. It matches what those samples look like.
- **We have never loaded a recipe made by this tool into a camera.** The owner reports that the builder itself works in the browser. Nothing has been confirmed on a camera by us.
- Use it at your own risk, keep a copy of your original `FUJIMOD/RECIPES` folder, and check a new recipe on the camera before relying on it.
- The tool will warn you about values it considers out of range. Those warnings are guesses from the samples, not camera rules.

## Step by step

1. **Get the file.** Pick one of these (all free, no account needed):
   - **Easiest:** download [recipe_editor.html](https://github.com/Swiss-Shutter-16/Reciprocity-X/releases/latest/download/recipe_editor.html) from the [latest release](https://github.com/Swiss-Shutter-16/Reciprocity-X/releases/latest) (a single file). If your browser shows it as a page instead of saving it, press **Ctrl+S** (Mac: **Cmd+S**) and save it as `recipe_editor.html` (choose "Webpage, HTML only" if asked).
   - Or the same file straight from the source tree: [raw file](https://github.com/Swiss-Shutter-16/Reciprocity-X/raw/main/tools/recipe_editor/recipe_editor.html).
   - On GitHub, open `tools/recipe_editor/recipe_editor.html` and click the **Download raw file** button (the downward arrow at the top right of the file view).
   - Or on the repository's front page click **Code, then Download ZIP**, unzip it, and use `tools/recipe_editor/recipe_editor.html` from the folder.
2. **Open it.** Double-click the saved `recipe_editor.html` (it is one file; keep it anywhere). It opens in your default browser. **Microsoft Edge or Google Chrome** are recommended; Firefox works with limits (see Troubleshooting).
3. **Load your recipes, or start fresh.**
   - Put your SD card in the computer, click **Open folder** and pick the card's `FUJIMOD/RECIPES` folder. Or click **Open files** and choose one or more `.JSN` files, or drag them onto the page.
   - Or click **New** to start a recipe from scratch.
4. **Edit.** The middle panel is an X-T2 style menu with three pages (Image Quality page 1, Image Quality page 2, recipe info).
   - Keyboard: **Up/Down** change row, **Left/Right** change the value, **PageUp/PageDown** change page, **Delete** clears an optional value.
   - Mouse: click a row, use the arrows on it, or scroll the mouse wheel over it.
   - The right panel shows live checks (errors, warnings, info) and the exact text that will be saved.
   - Other buttons: **Duplicate**, **Rename file**, **Delete** (this only removes the recipe from the list in the page, not from your card).
5. **Save.**
   - **Save** writes the one recipe you are editing.
   - **Export folder** writes every recipe into a folder you choose (Chrome/Edge), or downloads a `RECIPES.zip` (other browsers).
6. **Copy to the card.** Put the `.JSN` files into `FUJIMOD/RECIPES/` on the SD card.
   - File names must be **8.3 style**: up to 8 letters or digits, then `.JSN` (for example `CINEGOLD.JSN`). The Rename button helps.
   - The list holds at most **72 recipes**.
7. **Try it on the camera** with the FujiMod firmware you installed yourself. Check the recipe appears and looks as expected.

## The "artifact" version

`tools/recipe_editor/recipe_editor_artifact.html` is the same editor adapted to run inside a claude.ai artifact (a sandboxed page), for people who prefer to use it online.

- Public link: https://claude.ai/artifact/BTbx674jDBWpe6gJCuXJrq
- In that version a single recipe is saved as `NAME.json` (the sandbox does not allow `.JSN`). **Rename it to `NAME.JSN`** before copying it to the card.
- **Export ZIP** keeps the real `.JSN` names inside the zip, so the ZIP route avoids the rename.
- If you see "Downloads not available here", the sandbox blocked the save; use the standalone file above instead.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| Save opens a browser dialog, or just downloads a file | Normal. Browsers differ. Check your Downloads folder if no dialog appeared. |
| No "pick a folder" window for Export folder | Folder pickers exist only in Chrome and Edge. Elsewhere you get `RECIPES.zip`; unzip it and copy the files. |
| Firefox saves by download instead of a dialog | Expected; Firefox cannot write to a chosen folder. Use the zip. |
| A recipe is listed but cannot be edited | Files in the other format (`schema_version: 2`, from the X-T20 2.11 build) are shown but not editable; they are saved back unchanged. |
| The file saved as `.json`, not `.JSN` | You used the artifact version. Rename it, or use Export ZIP. |
| The camera ignores or rejects a recipe | Not confirmed to work on a camera by us. Check names (8.3), the 72-recipe limit, and compare against a recipe the camera already accepts. |

## Checking the tool itself (optional, needs Node.js)

From the repository root:

```sh
node tools/recipe_editor/test_recipe_editor.js
```

This runs 58 offline checks on the editor logic and should end with `synthetic checks passed: 58`. Without recipe samples it reports the sample round trip as `UNRUN`. If you have your own `.JSN` files you can add:

```sh
node tools/recipe_editor/test_recipe_editor.js --samples "<folder with your .JSN files>"
```

More technical detail: `tools/recipe_editor/README.md` and `research/xt2/2026-12-27-w47-recipe-json-schema.md`.

## Credit and licence

Recipe Builder created by **Swiss-Shutter-16**, MIT licence (see `LICENSE`). Thanks to the FujiMod community, whose recipe format this interoperates with. See `THIRD_PARTY.md`.
