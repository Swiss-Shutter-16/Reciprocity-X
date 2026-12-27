"""Complete, recipe-owned WB application contract for X-T2 integrations.

This module turns a validated recipe into one complete activation value. A native
runtime adapter can consume that value without using the X-T2's three stock
Custom WB storage slots. The adapter boundary is deliberately explicit: this
module does not invent a firmware address, native enum, or hardware write.

An implementation of :class:`RecipeWBTarget` must apply each plan as one logical
operation. It must write both shifts every time (including zero), clear stale
Kelvin or recipe-owned gain state when those fields do not apply, and reject an
unsupported plan before partially changing active WB. An omitted WB block is a
no-op. The literal packaged ``custom_1`` mode represents the evidenced X-T2
Custom 1 selection; other ``custom_N`` values are rejected. Generic ``custom``
requires complete recipe-owned RGB gains. Such gains must be applied directly
to recipe/runtime state, not copied into a stock Custom WB slot.

This is an offline integration contract, not proof that a particular FujiMod
candidate has a native X-T2 adapter or that its WB is photographically correct.
The corrected Lite candidate in #48 uses sequential stock setters and has no
verified rollback; it cannot currently satisfy this transaction interface.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, TypeAlias

from tools import xt2_wb
from tools import xt2_wb_registry


WBNumber: TypeAlias = int | float


class WBApplicationError(ValueError):
    """A recipe or native application snapshot does not match the WB contract."""


@dataclass(frozen=True)
class RecipeWBPlan:
    """The complete WB state required for one recipe activation.

    ``kelvin`` and ``measured_gains`` are explicitly ``None`` when inapplicable,
    so an adapter knows to clear stale state instead of inheriting it from a
    previously selected recipe. ``red`` and ``blue`` are always present, with
    zero representing an explicit neutral shift. ``custom_slot`` is present
    only when the input explicitly selects the evidenced stock Custom 1 mode;
    it is never allocated for recipe-owned measured gains.
    """

    mode: str
    kelvin: int | None
    red: int
    blue: int
    measured_gains: tuple[WBNumber, WBNumber, WBNumber] | None
    custom_slot: int | None = None


@dataclass(frozen=True)
class RecipeWBReadback:
    """Effective values reported by a native adapter after one application."""

    mode: str
    kelvin: int | None
    red: int
    blue: int
    measured_gains: tuple[WBNumber, WBNumber, WBNumber] | None
    custom_slot: int | None = None


class RecipeWBTarget(Protocol):
    """Safe integration seam; the current corrected Lite API does not implement it."""

    def stage_recipe_white_balance(self, plan: RecipeWBPlan) -> RecipeWBTransaction:
        """Prepare a transaction without changing active state or stock slots."""


class RecipeWBTransaction(Protocol):
    """Staged native change with explicit rollback after a failed readback."""

    def commit(self) -> None:
        """Write the complete staged plan to active recipe WB state."""

    def readback(self) -> RecipeWBReadback:
        """Return effective values after commit."""

    def rollback(self) -> None:
        """Restore the prior active WB state; never alter stock Custom WB slots."""


_PRESET_ALIASES = {
    "fluorescent_1": "fluorescent_daylight",
    "fluorescent_2": "fluorescent_warm",
    "fluorescent_3": "fluorescent_cool",
}


def _has_recipe_wb_intent(recipe: dict) -> bool:
    """Distinguish an omitted WB block from an explicit Auto selection."""

    if not isinstance(recipe, dict):
        raise WBApplicationError("invalid recipe WB: recipe must be an object")
    keys = {
        xt2_wb.MODE_KEY,
        xt2_wb.RED_KEY,
        xt2_wb.BLUE_KEY,
        xt2_wb.KELVIN_KEY,
        xt2_wb.MEASURED_KEY,
        "wb_kelvin",
        "wb_gains",
    }
    if keys.intersection(recipe):
        return True
    overrides = recipe.get("overrides")
    return isinstance(overrides, dict) and bool(keys.intersection(overrides))


def _effective_recipe_mode(recipe: dict) -> object:
    """Read the registry-precedence mode without coercing unsupported values."""

    if xt2_wb.MODE_KEY in recipe:
        return recipe[xt2_wb.MODE_KEY]
    overrides = recipe.get("overrides")
    if isinstance(overrides, dict):
        return overrides.get(xt2_wb.MODE_KEY)
    return None


def _with_canonical_custom_mode(recipe: dict) -> tuple[dict, bool]:
    """Normalize only literal ``custom_1`` for this X-T2-specific consumer.

    The general registry intentionally remains unchanged. The narrow
    alias is justified by the observed PORTRA4F record only; custom_2/3 are not
    inferred from the three-slot stock capacity.
    """

    mode = _effective_recipe_mode(recipe)
    overrides = recipe.get("overrides")
    nested_mode = overrides.get(xt2_wb.MODE_KEY) if isinstance(overrides, dict) else None
    if (
        xt2_wb.MODE_KEY in recipe
        and recipe[xt2_wb.MODE_KEY] is None
        and isinstance(nested_mode, str)
        and nested_mode.lower().startswith("custom_")
    ):
        raise WBApplicationError(
            "top-level null WB mode conflicts with nested custom slot selection"
        )
    if not isinstance(mode, str) or not mode.lower().startswith("custom_"):
        return recipe, False
    normalized = mode.lower()
    if normalized != "custom_1":
        raise WBApplicationError(f"unsupported packaged WB mode {mode!r}")
    copy = dict(recipe)
    if isinstance(overrides, dict) and xt2_wb.MODE_KEY not in recipe:
        copy["overrides"] = {**overrides, xt2_wb.MODE_KEY: "custom"}
    else:
        copy[xt2_wb.MODE_KEY] = "custom"
    return copy, True


def build_plan(recipe: dict) -> RecipeWBPlan | None:
    """Build a complete WB activation value without mutating ``recipe``.

    Each call re-reads the selected recipe. In particular, neither per-mode
    native shifts nor a previous recipe's Kelvin or measured gains can leak
    into the returned plan. Unsupported or malformed intents fail before a
    target is called. An omitted WB block returns ``None`` to preserve the
    active effective value.
    """

    if not _has_recipe_wb_intent(recipe):
        return None
    normalized_recipe, explicit_custom_1 = _with_canonical_custom_mode(recipe)
    try:
        entry = xt2_wb_registry.recipe_wb_entry(normalized_recipe)
    except (TypeError, ValueError) as exc:
        raise WBApplicationError(f"invalid recipe WB: {exc}") from exc

    kind = entry["kind"]
    mode = "custom" if kind == "measured" else (
        "kelvin" if kind == "kelvin" else str(entry["key"])
    )
    if kind == "preset":
        mode = _PRESET_ALIASES.get(mode, mode)
    if mode not in xt2_wb.MODES:
        raise WBApplicationError(f"WB mode {mode!r} has no X-T2 application contract")

    kelvin = entry["key"] if kind == "kelvin" else None
    measured_gains = None
    custom_slot = None
    if kind == "measured":
        gains = entry.get("gains")
        if explicit_custom_1 and gains is not None:
            raise WBApplicationError(
                "custom_1 cannot also carry recipe-owned measured gains"
            )
        if not explicit_custom_1 and gains is None:
            raise WBApplicationError(
                "generic custom mode needs complete recipe-owned R, G, and B gains"
            )
        if gains is not None and (
            not isinstance(gains, dict) or set(gains) != {"r", "g", "b"}
        ):
            raise WBApplicationError(
                "recipe-owned measured WB needs explicit R, G, and B gains"
            )
        if gains is not None:
            measured_gains = (gains["r"], gains["g"], gains["b"])
        if explicit_custom_1:
            custom_slot = 1

    return RecipeWBPlan(
        mode, kelvin, entry["red"], entry["blue"], measured_gains, custom_slot
    )


def readback_matches(plan: RecipeWBPlan, readback: RecipeWBReadback) -> bool:
    """Return whether effective readback exactly matches the complete plan.

    Exact comparison is intentional. Until a native X-T2 conversion and
    quantization rule is verified, the adapter must not silently round a
    requested Kelvin value or treat a missing field as a match.
    """

    if not isinstance(readback, RecipeWBReadback):
        return False
    observed = {
        # Custom with no recipe gains is an explicit stock Custom-mode choice,
        # not a recipe-owned measured block to be re-created from measurements.
        xt2_wb.MODE_KEY: (
            "auto" if readback.mode == "custom" and readback.measured_gains is None
            else readback.mode
        ),
        xt2_wb.RED_KEY: readback.red,
        xt2_wb.BLUE_KEY: readback.blue,
    }
    if readback.kelvin is not None:
        observed[xt2_wb.KELVIN_KEY] = readback.kelvin
    if readback.measured_gains is not None:
        observed[xt2_wb.MEASURED_KEY] = {"gains": list(readback.measured_gains)}
    if xt2_wb.validate(observed):
        return False
    return (
        readback.mode == plan.mode
        and readback.kelvin == plan.kelvin
        and readback.red == plan.red
        and readback.blue == plan.blue
        and readback.measured_gains == plan.measured_gains
        and readback.custom_slot == plan.custom_slot
    )


def apply_recipe(recipe: dict, target: RecipeWBTarget) -> RecipeWBReadback | None:
    """Apply and verify one recipe WB through a native adapter.

    The full plan is validated before the adapter is called. The adapter receives
    a single complete value, so a caller cannot accidentally apply only the mode
    while retaining another recipe's shifts or temperature. The active state is
    committed only as one target transaction; a mismatch or exception invokes
    rollback before the error is returned.
    """

    plan = build_plan(recipe)
    if plan is None:
        return None
    transaction = target.stage_recipe_white_balance(plan)
    try:
        transaction.commit()
        readback = transaction.readback()
        if not readback_matches(plan, readback):
            raise WBApplicationError("native WB readback does not match the selected recipe")
        return readback
    except Exception as exc:
        try:
            transaction.rollback()
        except Exception as rollback_error:
            raise WBApplicationError(
                "recipe WB application failed and the adapter could not confirm rollback"
            ) from rollback_error
        if isinstance(exc, WBApplicationError):
            raise
        raise WBApplicationError("recipe WB adapter failed; prior active WB was restored") from exc
