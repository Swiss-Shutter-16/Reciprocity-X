# Contributing

Thanks for your interest. This is a small, solo-maintained hobby project, so replies may be slow.

## Please do NOT post or commit

- Camera firmware files (`.DAT`, update packages), firmware dumps, backups or extracted images.
- RAW files (`.RAF`, `.NEF` and similar) and camera dumps.
- Third-party recipe packs or community test builds you did not make yourself.
- Serial numbers, personal paths, email addresses, tokens or passwords.

If you are not sure whether something is allowed, describe it in words and ask first. Anything that
looks like proprietary or personal material will be removed.

## Ways to help

- Report a bug in the recipe builder or a helper tool (use the bug report form).
- Ask a question (use Discussions or the question form).
- Send a pull request: keep it small, explain what and why, and run the checks below.

## Checks

```sh
node tools/recipe_editor/test_recipe_editor.js
python -m pytest tests -q
```

## Scope

Offline research, documentation and host-side tools only. Flashing instructions, service-mode
procedures and anything that touches other people's devices are out of scope. See
`SECURITY-AND-SCOPE.md`.

## Licence

By contributing you agree your contribution is licensed under the MIT licence in `LICENSE`.
Only submit work you wrote yourself or that is clearly under a compatible licence (say which).
