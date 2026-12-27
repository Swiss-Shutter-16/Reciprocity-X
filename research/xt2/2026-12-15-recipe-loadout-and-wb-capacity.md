# X-T2 recipe loadout and white-balance capacity

Date: 2026-12-15
Track: FujiMod X-T2 shooting features (owner priority)
Status: design + offline model; deployment steps gated (see below)
Evidence classes used: **SO** static observation · **UP** upstream/spec ·
**INT** interpretation · **MODEL** software model · **OR** owner report.
No claim here is hardware-verified (**HW**).

This note answers two owner requests:

1. *"the option to have more than 7 recipes loaded"*;
2. *"if we can't have per-recipe white balance settings, I'd like enough custom
   WB presets to assign to a recipe — enough customs to cover my recipes plus
   duplicates of the other presets."*

It separates what is already achievable as **recipe data** (no camera change)
from what needs a **gated deployment** (a runtime write path or modified
firmware, each requiring the project's camera-write approval).

---

## TL;DR

- **Per-recipe white balance is achievable** — that is exactly the recipe-owned
  WB work (PR #445). So request (2)'s premise ("if we can't") is largely moot:
  each recipe carries its own preset **or** Kelvin value **and** its own R/B
  shift, re-applied on recall. (MODEL / UP)
- Measuring over the owner's current library (OR, local analysis of the card),
  the recipes want **45 distinct WB configurations** across **34 distinct R/B
  shift pairs**, built on **9 preset/Kelvin bases**, and **0 of them are
  measured grey-card references**. Every one of the 45 is carried as recipe
  data and needs **no physical Custom WB slot**. (MODEL over OR data)
- So the owner already can have "enough customs to cover my recipes plus
  duplicates of the other presets": 45 of them, versus the 3 physical slots or
  the 7 custom banks — because they are recipe-owned data, not slots.
- The **only** thing that consumes a physical Custom WB slot is a *measured*
  (grey-card) reading. The stock X-T2 has **3** (UP). None of the current 54
  recipes use one. Expanding beyond 3 measured references, or recalling a
  recipe's own measured gains without permanently occupying a slot, needs a
  **gated** step.
- "More than 7 loaded recipes": the full library (54 today) is already **stored
  and switchable** on the card (SO). "7" is the stock camera's custom-bank count
  (UP). Whether FujiMod already surfaces all of them or caps the
  simultaneously-selectable set is a **FujiMod-layer question not yet analysed**
  (documented dependency, below).

---

## Three concepts, kept distinct

Per the owner's requirement, the model never conflates these:

| Concept | Where it lives | Needs a physical slot? |
| --- | --- | --- |
| **Named preset** (auto, daylight, shade, the three fluorescents, incandescent, underwater) | recipe field `white_balance` | No |
| **Kelvin** value (e.g. 5000 K) | recipe field `wb_kelvin` | No |
| **R/B shift** (±9 each axis) | recipe fields `white_balance_red` / `white_balance_blue` | No |
| **Measured reference** (gains captured from a neutral target) | a physical Custom WB slot | **Yes** |

The shift always rides *on top of* whichever base the recipe selects. Two
recipes can share a base (both "daylight", or both 5000 K) and still keep
different shifts, because the shift is recipe-owned.

---

## Request (2): "enough custom WB presets"

### What the library actually wants

Running `tools/xt2_wb_registry.library_capacity` over the owner's current card
(OR; analysed locally, never committed):

- **54** recipes;
- **45** distinct WB entries (base + shift);
- **34** distinct R/B shift pairs;
- **9** preset/Kelvin bases in use (auto, daylight, shade, three fluorescents,
  incandescent, underwater, plus Kelvin values);
- **0** measured references; **54** entries need no physical slot.

The library has 21 recipes on "auto" alone, with many different shifts — the
exact case a stock body cannot hold, because pre-X-Pro3 Fujifilm bodies store a
single shift per WB *type* globally (UP; X-Pro2/X-T2 generation). Recipe-owned
WB (PR #445) re-applies each recipe's own shift on recall, so all 21 keep their
own look.

### Conclusion

The owner can already have **45** distinct "custom" WB configurations — far more
than 3 slots or 7 banks — with **zero** physical slots consumed, because none
are measured. Request (2) is satisfied by PR #445 for the entire current
library. No firmware change is required for preset/Kelvin-based recipes,
including arbitrarily many duplicates of the same preset with different shifts.

### The one genuine gap: measured (grey-card) WB

A *measured* reference must be written into a physical Custom WB slot; the stock
X-T2 has 3 (UP). Two sub-cases, both gated:

- **More than 3 distinct measured references.** Needs either modified firmware
  to expand the slot count, or a runtime scheme that swaps measured gains in and
  out on recall. Either way the act of writing measured gains to the camera is a
  camera write → **gated** (owner approval + independent review; see AGENTS.md
  "Owner authorization of reviewed camera writes").
- **A recipe carrying its own measured gains, recalled without occupying a
  slot.** Needs a runtime write path to set the active measured gains per
  recall. The installed FujiMod build is **not yet confirmed** to expose such a
  path — documented dependency (below).

`tools/xt2_wb_registry` already models measured references: it assigns each
distinct set of gains a stable slot index, treats identical gains as one slot,
and reports when a library would overflow the 3 stock slots. That lets us plan
and test the mapping entirely offline; only the write is gated.

---

## Request (1): "more than 7 recipes loaded"

### What is already true

- The card stores the **whole library** (54 recipes today) as individual recipe
  files (SO). Adding more is just adding files; there is no 7-file limit.
- **"7"** is the stock X-T2's count of custom image-quality banks (C1–C7) (UP),
  not a storage or recipe-format limit. The FujiMod recipe schema has no
  slot/bank/index field (SO).

So "more than 7 recipes" in the sense of *stored and selectable over a session*
is already the case: the owner switches among all 54.

### What "loaded" could mean, and the dependency

If "loaded" means *simultaneously mapped to the camera's quick-select banks*,
the ceiling is the camera's bank count. Expanding how many recipes are
selectable **at once** (rather than switched one at a time) depends on how
FujiMod's selection layer works, which **has not been analysed** in this repo.
This is the documented dependency:

> **DEP-LOADOUT-1 (INT):** determine whether the installed FujiMod build maps
> recipes onto the 7 stock banks or presents its own selection menu, and whether
> that menu is bounded. Requires analysis of the FujiMod selection code
> (third-party; analyse offline, describe in our own words, never redistribute).
> Until then, do not assert a specific loaded-recipe ceiling.

Modelling (MODEL): a loadout manager that treats the full library as the source
of truth and the camera banks as a rotating cache (most-recently-used, or
owner-pinned) can present an arbitrarily large library through a fixed number of
banks. That is offline-modellable and testable; deploying it depends on
DEP-LOADOUT-1 and on FujiMod's extension surface (gated, since it changes
on-camera behaviour).

---

## What ships now vs what is gated

**Ships now (offline, no camera change):**

- `tools/xt2_wb_registry.py` + tests — capacity model and per-recipe WB
  registry; proves the current library needs 0 physical slots and fits.
- Recipe-owned WB (PR #445) already covers all 45 configurations.
- This note.

**Gated (needs owner-approved, independently-reviewed camera operation):**

- Writing any *measured* WB gains to the camera (G-WB-MEASURE).
- Any FujiMod-layer change that expands the simultaneously-loaded recipe set
  (G-LOADOUT), pending DEP-LOADOUT-1.

**Blocked on analysis (offline, not gated):**

- DEP-LOADOUT-1 — FujiMod selection-layer analysis.
- A firmware trace of the WB slot/gain storage (prior bounded Kelvin-table scan
  was negative; needs config-store-prop correlation or a hardware WB capture).

---

## Acceptance procedure when offline evidence reaches its limit

**OI-XT2-WBCAP (read-only, S2-class):** with the owner's X-T2 connected, read
back the active WB type, Kelvin, R/B shift and the three Custom WB slots before
and after recalling two recipes that share a base but differ in shift; confirm
each recipe's own shift is applied and the stock slots are untouched. Read-only;
follows the standing USB authorization. No write, no measured capture.

A measured-WB write (OI-XT2-WBMEAS) and any loadout-expansion deployment are
**separate gated procedures**: each needs its own candidate/operation, an
independent exact-head review, and the owner's direct approval of that specific
operation, per AGENTS.md. They are not drafted here because DEP-LOADOUT-1 and the
runtime-write-path question are unresolved.

## Registry identity checks (XT2-WB-REG-3)

The direct registry API now checks identities before calculating capacity
or assigning slots. Previously a boolean gain could compare equal to 1
and share a slot. A list-valued Kelvin entry failed during hashing, while
a floating-point temperature could alias a valid integer.

Use a recognized preset or an integer temperature in the authority's
range. Captured legacy dictionaries require finite positive numeric
`r` and `b` values, optionally with `g`. The pair stays distinct from
a triple because the missing green gain is unknown. An absent capture
still reserves its own pending slot. Supply no gains for a pending
reference. Empty dictionaries and malformed captures raise ValueError.
Canonical measured blocks still take precedence.

On the registry change alone, `python3 -B -m pytest -q tests/test_xt2_wb*.py tests/test_fujimod_recipe*.py`
passed 72 tests and 127 subtests. These checks model capacity offline.
