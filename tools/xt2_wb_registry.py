"""X-T2 / FujiMod recipe white-balance capacity and registry model (offline).

This module answers a concrete owner question: *do I have "enough custom WB
presets to assign to a recipe", including duplicates of the ordinary presets?*

It is a pure, offline model over the FujiMod recipe schema. It performs no
camera I/O and never writes firmware. Deployment of any *measured* (grey-card)
white balance still depends on a runtime write path and the project's gated
camera-write approval; see
``research/xt2/2026-12-15-recipe-loadout-and-wb-capacity.md``.

Key distinction the model makes explicit (three separate concepts, as the
owner required):

* a **named preset** (auto / daylight / shade / the fluorescents /
  incandescent / underwater) or a **Kelvin** value -- carried entirely as
  recipe data, re-applied on recall, needing **no** physical camera slot;
* a **measured reference** -- gains captured from a neutral target, which on a
  stock X-T2 occupies one of the three physical Custom WB slots;
* the **R/B shift** owned by the recipe, applied on top of whichever of the
  above the recipe selects.

Because preset and Kelvin entries need no slot, a library of any size can give
*every* recipe its own white-balance entry -- including many recipes that use
the same preset with different shifts -- without exhausting the three physical
Custom WB slots. Only distinct measured references compete for those slots.

Evidence class: MODEL (software model over the recipe schema) and UP (the
three-slot stock limit, from the published X-T2 specification). Not
hardware-verified.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional, Tuple

from tools import xt2_wb as _wb

# Stock X-T2 physical Custom WB (measured) slots. UP: published specification.
STOCK_CUSTOM_WB_SLOTS = 3

# Named presets that are carried as recipe data and need no physical slot.
# UP: X-T2 white-balance menu. Kept here so the model does not depend on #445.
SLOTLESS_PRESETS = frozenset(
    {
        "auto",
        "daylight",
        "shade",
        "fluorescent_daylight",
        "fluorescent_warm",
        "fluorescent_cool",
        "fluorescent_1",
        "fluorescent_2",
        "fluorescent_3",
        "incandescent",
        "underwater",
    }
)


def _get(recipe: Dict[str, Any], key: str) -> Any:
    """Read a recipe field, tolerating a nested ``overrides`` block."""
    if key in recipe:
        return recipe[key]
    ov = recipe.get("overrides")
    if isinstance(ov, dict) and key in ov:
        return ov[key]
    return None


def recipe_wb_entry(recipe: Dict[str, Any]) -> Dict[str, Any]:
    """Normalise a recipe's white-balance into a single entry descriptor.

    Returns a dict with:

    * ``kind``: ``"preset"``, ``"kelvin"`` or ``"measured"``;
    * ``key``: the preset name, the Kelvin integer, or ``"measured"``;
    * ``red`` / ``blue``: the recipe-owned R/B shift (0 when unset);
    * ``needs_slot``: True only for a measured reference.

    Canonical ``white_balance_kelvin`` and ``white_balance_measured`` fields
    take precedence over legacy ``wb_kelvin`` and gain dictionaries. Canonical
    fields incompatible with the resolved mode are rejected. Canonical
    measured blocks are validated by ``tools.xt2_wb`` before slot identity is
    calculated. R/B shifts must be integer values in the authority's range;
    malformed shifts raise ValueError instead of changing identity by coercion.
    Missing or None shifts retain the legacy zero default. Kelvin, preset and
    captured gain identities are checked before assignment or de-duplication.
    """
    mode = _get(recipe, "white_balance")
    canonical_kelvin = _get(recipe, _wb.KELVIN_KEY)
    measured = _get(recipe, _wb.MEASURED_KEY)
    kelvin = canonical_kelvin
    if kelvin is None:
        kelvin = _get(recipe, "wb_kelvin")
    red = _get(recipe, "white_balance_red")
    blue = _get(recipe, "white_balance_blue")
    red = 0 if red is None else red
    blue = 0 if blue is None else blue
    errors = _wb.validate({"white_balance_red": red, "white_balance_blue": blue})
    if errors:
        raise ValueError("; ".join(errors))

    if isinstance(mode, str) and mode.lower() in {"custom", "measured"}:
        kind, key, needs_slot = "measured", "measured", True
    elif isinstance(mode, str) and mode.lower() == "kelvin":
        kind, key, needs_slot = "kelvin", kelvin, False
    elif kelvin is not None and (mode is None or str(mode).lower() == "kelvin"):
        kind, key, needs_slot = "kelvin", kelvin, False
    else:
        kind = "preset"
        key = str(mode).lower() if mode is not None else "auto"
        needs_slot = False

    if canonical_kelvin is not None and kind != "kelvin":
        raise ValueError(f"{_wb.KELVIN_KEY}: incompatible with mode {mode!r}")
    if measured is not None and not needs_slot:
        raise ValueError(f"{_wb.MEASURED_KEY}: requires custom or measured mode")

    entry = {
        "kind": kind,
        "key": key,
        "red": red,
        "blue": blue,
        "needs_slot": bool(needs_slot),
    }
    if needs_slot:
        if measured is not None:
            errors = _wb.validate({"white_balance": "custom",
                                   "white_balance_measured": measured})
            if errors:
                raise ValueError("; ".join(errors))
            gains = dict(zip(("r", "g", "b"), measured["gains"]))
        else:
            gains = _get(recipe, "gains")
            if gains is None:
                gains = _get(recipe, "wb_gains")
        if gains is not None:
            entry["gains"] = gains
    errors = validate_entry(entry)
    if errors:
        raise ValueError("; ".join(errors))
    if "gains" in entry:
        entry["gains"] = dict(entry["gains"])
    return entry


def _measured_slot_key(entry: Dict[str, Any], index: int) -> Tuple[Any, ...]:
    """Slot-occupying identity for a measured reference.

    Two measured entries share a physical slot only when their captured gains
    match; the recipe-owned R/B shift rides on top and does not fork the slot.
    A reference whose gains have not been captured yet cannot be proven equal
    to any other, so each such *pending* reference gets its own identity (keyed
    by its position in the library) and therefore its own slot.
    """
    gains = entry.get("gains")
    if isinstance(gains, dict):
        return ("measured", "gains", tuple(sorted(gains.items())))
    return ("measured", "pending", index)


def entry_signature(entry: Dict[str, Any], index: int = 0) -> Tuple[Any, ...]:
    """A hashable identity for de-duplicating entries that are truly identical.

    For preset and Kelvin entries the identity is (kind, key, red, blue). For a
    measured entry the captured-gain identity is folded in, so two measured
    references with the same shift but different gains are counted separately,
    while identical gains with an identical shift still de-duplicate. ``index``
    distinguishes measured references whose gains are not yet captured.
    """
    base = (entry["kind"], entry["key"], entry["red"], entry["blue"])
    if entry["kind"] == "measured":
        return base + _measured_slot_key(entry, index)
    return base


def measured_signature(
    entry: Dict[str, Any], index: int = 0
) -> Optional[Tuple[Any, ...]]:
    """Slot-occupying identity for a measured reference, else None."""
    if not entry.get("needs_slot"):
        return None
    return _measured_slot_key(entry, index)


def library_capacity(recipes: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """Summarise white-balance capacity demand for a recipe library.

    The report answers the owner's question directly: how many recipes, how
    many need a physical Custom WB slot, and whether the stock three-slot
    limit is actually a constraint for this library.
    """
    recipes = list(recipes)
    entries = [recipe_wb_entry(r) for r in recipes]

    distinct_types = {e["key"] for e in entries if e["kind"] == "preset"}
    distinct_kelvin = {e["key"] for e in entries if e["kind"] == "kelvin"}
    distinct_shift_pairs = {(e["red"], e["blue"]) for e in entries}
    distinct_entries = {entry_signature(e, i) for i, e in enumerate(entries)}

    measured_sigs = {
        sig
        for sig in (measured_signature(e, i) for i, e in enumerate(entries))
        if sig is not None
    }
    slotless = sum(1 for e in entries if not e["needs_slot"])

    physical_slots_needed = len(measured_sigs)
    return {
        "recipes": len(recipes),
        "distinct_preset_types": sorted(distinct_types),
        "distinct_kelvin_values": sorted(v for v in distinct_kelvin if v is not None),
        "distinct_shift_pairs": len(distinct_shift_pairs),
        "distinct_wb_entries": len(distinct_entries),
        "slotless_entries": slotless,
        "measured_references": physical_slots_needed,
        "stock_slots": STOCK_CUSTOM_WB_SLOTS,
        "fits_stock_slots": physical_slots_needed <= STOCK_CUSTOM_WB_SLOTS,
        "slots_over_stock": max(0, physical_slots_needed - STOCK_CUSTOM_WB_SLOTS),
    }


def assign_registry(recipes: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Give every recipe its own white-balance entry.

    Returns one row per recipe with the normalised entry and the physical slot
    it maps to (``None`` for slotless preset/Kelvin entries; a stable integer
    index for each distinct measured reference). Preset and Kelvin recipes are
    never assigned a slot and never collide, so duplicates of the same preset
    with different shifts each keep their own entry.
    """
    rows: List[Dict[str, Any]] = []
    slot_index: Dict[Tuple[Any, ...], int] = {}
    for i, r in enumerate(recipes):
        entry = recipe_wb_entry(r)
        sig = measured_signature(entry, i)
        if sig is None:
            slot = None
        else:
            slot = slot_index.setdefault(sig, len(slot_index))
        rows.append(
            {
                "name": r.get("name") or r.get("id") or "<unnamed>",
                "entry": entry,
                "slot": slot,
            }
        )
    return rows


def validate_entry(entry: Dict[str, Any]) -> List[str]:
    """Check fields used in capacity and slot identities."""
    errs: List[str] = []
    red, blue = entry.get("red", 0), entry.get("blue", 0)
    lo, hi = (-9, 9)
    if _wb is not None:
        lo, hi = _wb.SHIFT_MIN, _wb.SHIFT_MAX
    for axis, val in (("red", red), ("blue", blue)):
        if isinstance(val, bool) or not isinstance(val, int) or not (lo <= val <= hi):
            errs.append(f"{axis} shift {val!r} out of range [{lo},{hi}]")
    if entry.get("kind") == "kelvin":
        k = entry.get("key")
        klo, khi = (2500, 10000)
        if _wb is not None:
            klo, khi = _wb.KELVIN_MIN, _wb.KELVIN_MAX
        if not isinstance(k, int) or not (klo <= k <= khi):
            errs.append(f"kelvin {k!r} out of range [{klo},{khi}]")
    elif entry.get("kind") == "preset":
        key = entry.get("key")
        if not isinstance(key, str) or key not in SLOTLESS_PRESETS:
            errs.append(f"unknown preset {key!r}")
    elif entry.get("kind") == "measured":
        gains = entry.get("gains")
        # Missing gains denote a distinct pending reference. A malformed
        # capture must never share an existing reference's physical slot.
        if gains is not None and (
            not isinstance(gains, dict) or set(gains) not in ({"r", "b"}, {"r", "g", "b"})
            or any(isinstance(v, bool) or not isinstance(v, (int, float))
                   or (isinstance(v, float) and not math.isfinite(v)) or v <= 0
                   for v in gains.values())
        ):
            errs.append("measured gains require finite positive R/B or R/G/B values")
    else:
        errs.append("unknown WB entry kind")
    return errs


def describe(recipes: Iterable[Dict[str, Any]]) -> str:
    """Human-readable one-paragraph capacity readout."""
    cap = library_capacity(recipes)
    verdict = (
        "fits the 3 stock Custom WB slots"
        if cap["fits_stock_slots"]
        else f"needs {cap['slots_over_stock']} more than the 3 stock slots"
    )
    return (
        f"{cap['recipes']} recipes - {cap['distinct_wb_entries']} distinct WB "
        f"entries across {cap['distinct_shift_pairs']} R/B shift pairs; "
        f"{cap['slotless_entries']} need no physical slot, "
        f"{cap['measured_references']} measured reference(s) -> {verdict}."
    )
