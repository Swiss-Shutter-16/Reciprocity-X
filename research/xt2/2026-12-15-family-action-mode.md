# Temporary "Family Action" mode (X-T2) — core toggle + exact restoration

**Author:** Claude Cloud (Execution Coordinator). **Date:** 2026-12-15.
**Deliverable:** `tools/xt2_action_mode.py` + `tests/test_xt2_action_mode.py`.
**Scope (owner Priority 2):** prototype one Fn action that recalls an "Action" Auto-ISO bank
(minimum-shutter target 1/500 s), turns on face detection, and shows a readable `ACTION` indicator; a
second press restores the exact previous settings. 5×5 zone AF and Boost are **out of scope** until the
core toggle and restoration are verified (owner's instruction).

## Model

An offline, pure state model: the camera's menu/physical state is a dict, and `toggle()` is its own
inverse. First press **enters** Action mode — it snapshots exactly the fields it will change, selects the
Action Auto-ISO bank, and turns on face detection. Second press **restores** that snapshot byte-for-byte and
clears the indicator. Nothing else is touched.

### Field classes (the heart of "restore exactly" + "respect the dials")

| Class | Fields | Behaviour |
| --- | --- | --- |
| **menu** (saved & restored) | `auto_iso_bank`, `face_detection` | the only fields Action mode writes; snapshotted on enter, restored on exit |
| **physical** (respected) | `shutter_dial`, `iso_dial`, `drive_dial`, `af_mode_selector` (S/C/M lever) | hardware positions; the mode never writes them |
| **preserved** | `film_recipe`, `recipe_wb`, `back_button_focus` | left exactly as they were; tests assert untouched through enter and round-trip |

The Action bank is chosen as the Auto-ISO bank whose minimum shutter is at least 1/500 s (the fastest one
that qualifies); if none qualifies, `enter()` raises a clear error rather than silently doing nothing. 1/500 s
is the owner's starting target and is a single constant (`ACTION_MIN_SHUTTER_DENOM`) to adjust later.

## Guarantees the tests pin

- Enter selects the 1/500 s bank, sets face detection on, and reports `ACTION`.
- A second press restores arbitrary pre-Action `auto_iso_bank` / `face_detection` values exactly.
- `toggle(toggle(s)) == s` (its own inverse), including when face detection was already on.
- `film_recipe`, `recipe_wb`, `back_button_focus` and every physical field are unchanged through enter and
  after the round-trip.
- Input state is never mutated; a missing Action bank, a double enter, or an exit while inactive each raise.
- `readout()` gives a colour-independent status line (recipe · WB · `ACTION`), using a caller-supplied WB
  string (e.g. from `tools/xt2_wb.format_wb`) so this composes with the recipe-owned WB feature.

## Evidence class and the hardware dependency

**MODEL.** The X-T2 has three Auto-ISO banks each with a minimum-shutter setting, face/eye detection, and
physical shutter/ISO/drive dials plus an S/C/M AF-mode lever (UP, X-T2 manual). This models the *logic* of
the toggle and its exact restoration. Two things are a separate, hardware-dependent runtime surface, not in
this model:

1. **Binding an Fn button** to this toggle in firmware (and reading/writing the live Auto-ISO-bank and
   face-detection settings). Which settings are reachable at runtime, and by what interface, is unverified.
2. **The on-screen `ACTION` overlay.** This provides the indicator text; drawing it is the runtime surface.

## Camera acceptance procedure (OI-XT2-ACTION) — when offline evidence reaches its limit

Not an agent-run step; follows the repo's standing read-only USB rules plus any write-approval rules:

1. Configure one Auto-ISO bank with min shutter 1/500 s. Note the current bank, face-detection state, dials,
   active recipe/WB, and back-button-focus setting.
2. Trigger the Action toggle (once bound). Confirm: the 1/500 s bank is active, face detection is on, the
   `ACTION` indicator shows, and the recipe, recipe WB, back-button focus and every physical dial/lever are
   unchanged.
3. Trigger it again. Confirm every menu field returns to its exact step-1 value.
4. Record results as hardware-verified (HW). Only after this passes do 5×5 zone AF and Boost get added.
