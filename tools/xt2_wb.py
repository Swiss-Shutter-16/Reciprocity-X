"""Recipe-owned white balance for FujiMod X-T2 recipes.

Goal (owner directive, 2026-12-15): let each named recipe carry its *own* complete
white-balance definition — mode or Kelvin value, and its own Red/Blue shift — so that

  * two recipes using the same WB mode can still keep *different* shifts, and
  * switching recipes never mutates another recipe's WB.

This module is the single authority for the WB fields of a recipe dict. It is pure
Python (no camera, no numpy, no FujiMod binary) and operates only on the recipe JSON
format documented in ``research/xt2/2026-12-14-fujimod-recipe-schema.md``.

Why "recipe-owned" is not automatic on the stock body
-----------------------------------------------------
On the X-T2 generation (X-Processor Pro, same as the X-Pro2) the camera stores **one WB
shift per WB *type***; pre-X-Pro3 bodies cannot save a shift inside a custom preset
(UP: Fujifilm X-Pro2 manual + Fuji X Weekly). So on the raw body, two recipes both set
to "Auto" share a single Auto shift — editing one silently changes the other. Carrying
the shift *in the recipe* and re-applying it on recall is what makes per-recipe shifts
independent; that is the feature this module models.

Evidence classes
----------------
* UP  — the X-T2 WB mode list is from Fujifilm's official X-T2 manual (Auto, Custom
        [measure], Color temperature, Direct sunlight, Shade, Daylight/Warm-white/
        Cool-white fluorescent, Incandescent, Underwater). The ±9 Red/Blue shift grid is
        corroborated by the existing recipe schema; the 2500–10000 K color-temperature
        range is the X-Processor Pro generation spec (confirm against the owner's X-T2
        PDF manual if an exact edge ever matters).
* MODEL — ``resolve_applied`` models what the camera would consume. Whether a
        recipe-owned *measured* WB can be applied without occupying a Custom WB slot
        depends on a runtime interface the installed build does not expose; that path is
        reported as not-yet-applicable rather than assumed to work. Saving such a recipe
        is always fine; applying it is the gated step.
"""
from __future__ import annotations

import copy
import math

# --- grounded constants (UP) -------------------------------------------------
KELVIN_MIN = 2500
KELVIN_MAX = 10000
SHIFT_MIN = -9
SHIFT_MAX = 9

# Canonical mode key -> (display label, flags). ``measured`` modes carry a recipe-owned
# neutral reference; ``kelvin`` requires a color-temperature value; presets are fixed.
MODES = {
    'auto':                 {'label': 'Auto',                 'kelvin': False, 'measured': False, 'preset': False},
    'kelvin':               {'label': 'Kelvin',               'kelvin': True,  'measured': False, 'preset': False},
    'custom':               {'label': 'Custom (measured)',    'kelvin': False, 'measured': True,  'preset': False},
    'daylight':             {'label': 'Daylight',             'kelvin': False, 'measured': False, 'preset': True},
    'shade':                {'label': 'Shade',                'kelvin': False, 'measured': False, 'preset': True},
    'fluorescent_daylight': {'label': 'Fluorescent (day)',    'kelvin': False, 'measured': False, 'preset': True},
    'fluorescent_warm':     {'label': 'Fluorescent (warm)',   'kelvin': False, 'measured': False, 'preset': True},
    'fluorescent_cool':     {'label': 'Fluorescent (cool)',   'kelvin': False, 'measured': False, 'preset': True},
    'incandescent':         {'label': 'Incandescent',         'kelvin': False, 'measured': False, 'preset': True},
    'underwater':           {'label': 'Underwater',           'kelvin': False, 'measured': False, 'preset': True},
}

# Recipe keys this module owns.
MODE_KEY = 'white_balance'
RED_KEY = 'white_balance_red'
BLUE_KEY = 'white_balance_blue'
KELVIN_KEY = 'white_balance_kelvin'
MEASURED_KEY = 'white_balance_measured'
WB_KEYS = (MODE_KEY, RED_KEY, BLUE_KEY, KELVIN_KEY, MEASURED_KEY)


class WhiteBalanceError(ValueError):
    """A recipe's white-balance block that cannot be accepted."""


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def extract(recipe: dict) -> dict:
    """Read a recipe's WB sub-state into a self-contained dict (defaults applied).

    Never mutates ``recipe``. The returned dict is a copy that is safe to pass around;
    switching the active recipe is a *read* of each recipe, so one recipe's WB can never
    leak into another.
    """
    if not isinstance(recipe, dict):
        raise WhiteBalanceError('recipe must be an object')
    measured = recipe.get(MEASURED_KEY)
    wb = {
        'mode': recipe.get(MODE_KEY, 'auto'),
        'red': recipe.get(RED_KEY, 0),
        'blue': recipe.get(BLUE_KEY, 0),
        'kelvin': recipe.get(KELVIN_KEY),
        'measured': copy.deepcopy(measured) if isinstance(measured, dict) else measured,
    }
    return wb


def validate(recipe: dict) -> list[str]:
    """Return a list of human-readable WB problems (empty = valid).

    Rejects, clearly: an unknown mode; a Red/Blue shift outside ±9 or non-integer; a
    Kelvin value present without ``kelvin`` mode, missing/out-of-range for it, or
    non-integer; a measured block present without ``custom`` mode, missing for it, or
    malformed (``gains`` must be three positive numbers, optional string ``label``).
    """
    errs: list[str] = []
    if not isinstance(recipe, dict):
        return ['recipe must be an object']
    mode = recipe.get(MODE_KEY, 'auto')
    if not isinstance(mode, str) or mode not in MODES:
        errs.append(f'{MODE_KEY}: {mode!r} not one of {sorted(MODES)}')
        meta = None
    else:
        meta = MODES[mode]

    for key in (RED_KEY, BLUE_KEY):
        if key in recipe:
            v = recipe[key]
            if not _is_int(v) or not SHIFT_MIN <= v <= SHIFT_MAX:
                errs.append(f'{key}: must be int in [{SHIFT_MIN},{SHIFT_MAX}], got {v!r}')

    has_kelvin = KELVIN_KEY in recipe and recipe[KELVIN_KEY] is not None
    if meta is not None and meta['kelvin']:
        if not has_kelvin:
            errs.append(f'{KELVIN_KEY}: required when {MODE_KEY} is "kelvin"')
        elif not _is_int(recipe[KELVIN_KEY]) or not KELVIN_MIN <= recipe[KELVIN_KEY] <= KELVIN_MAX:
            errs.append(f'{KELVIN_KEY}: must be int in [{KELVIN_MIN},{KELVIN_MAX}] K, got {recipe[KELVIN_KEY]!r}')
    elif has_kelvin:
        errs.append(f'{KELVIN_KEY}: only allowed when {MODE_KEY} is "kelvin"')

    has_measured = MEASURED_KEY in recipe and recipe[MEASURED_KEY] is not None
    if meta is not None and meta['measured']:
        if not has_measured:
            errs.append(f'{MEASURED_KEY}: required when {MODE_KEY} is "custom"')
        else:
            errs += _validate_measured(recipe[MEASURED_KEY])
    elif has_measured:
        errs.append(f'{MEASURED_KEY}: only allowed when {MODE_KEY} is "custom"')
    return errs


def _validate_measured(m) -> list[str]:
    if not isinstance(m, dict):
        return [f'{MEASURED_KEY}: must be an object with "gains"']
    gains = m.get('gains')
    if (not isinstance(gains, list) or len(gains) != 3
            or any(isinstance(x, bool) or not isinstance(x, (int, float))
                   or (isinstance(x, float) and not math.isfinite(x)) or x <= 0 for x in gains)):
        # Reject NaN/Infinity too: those slip past ``x <= 0`` and would persist as
        # non-standard JSON (Infinity) through write_recipe.
        return [f'{MEASURED_KEY}.gains: must be 3 finite positive numbers (R,G,B neutral-patch gains)']
    if 'label' in m and not isinstance(m['label'], str):
        return [f'{MEASURED_KEY}.label: must be a string']
    return []


def _sign(v: int) -> str:
    return f'{v:+d}'


def format_wb(recipe_or_wb: dict) -> str:
    """One-line, colour-independent text for the active WB, e.g. ``4000 K · R-1 B-4``.

    Presets and Auto read as ``Auto · R+1 B-1``; Kelvin as ``4000 K · R-1 B-4``; a
    recipe-owned measured WB as ``Custom (measured) · R0 B0`` (plus its label if any).
    The shift is always shown so the readout is never ambiguous.
    """
    # Accept either a recipe dict (has ``white_balance``) or an already-extracted wb dict
    # (has ``mode``). An extracted dict is used as-is; a recipe is read via ``extract``.
    wb = recipe_or_wb if 'mode' in recipe_or_wb else extract(recipe_or_wb)
    mode = wb['mode']
    meta = MODES.get(mode) if isinstance(mode, str) else None
    if meta is None:
        head = f'?{mode}'
    elif meta['kelvin']:
        k = wb.get('kelvin')
        head = f'{k} K' if k is not None else 'Kelvin (unset)'
    elif meta['measured']:
        head = meta['label']
        label = (wb.get('measured') or {}).get('label') if isinstance(wb.get('measured'), dict) else None
        if label:
            head = f'{head} "{label}"'
    else:
        head = meta['label']
    red = wb['red'] if _is_int(wb['red']) else 0
    blue = wb['blue'] if _is_int(wb['blue']) else 0
    return f'{head} · R{_sign(red)} B{_sign(blue)}'


def resolve_applied(recipe: dict) -> dict:
    """Model the WB the camera would actually consume (distinct from what is *saved*).

    Saving a recipe always persists its WB intent. *Applying* it is a separate step:
    mode/Kelvin/preset plus the Red/Blue shift map directly to stock camera settings, so
    they resolve as ``applicable: True``. A recipe-owned *measured* WB would otherwise
    have to occupy one of the camera's three Custom WB slots; because the installed build
    exposes no interface to push recipe-owned gains without a slot, that path resolves as
    ``applicable: False`` with a reason, and deliberately targets **no** slot — the
    stock Custom WB slots are left intact.
    """
    wb = extract(recipe)
    mode = wb['mode']
    applied = {
        'mode': mode, 'kelvin': wb.get('kelvin'),
        'red': wb['red'] if _is_int(wb['red']) else 0,
        'blue': wb['blue'] if _is_int(wb['blue']) else 0,
        'measured_gains': None, 'targets_camera_slot': False,
        'applicable': True, 'apply_note': '',
    }
    # Invalid intent must never resolve as an applicable, matching setting: validate at
    # this boundary so mismatch_indicator() surfaces the problem instead of hiding it
    # (e.g. a missing/out-of-range Kelvin or a non-integer shift silently coerced to 0).
    errs = validate(recipe)
    if errs:
        applied.update(applicable=False, apply_note='invalid WB intent: ' + '; '.join(errs))
        return applied
    if MODES[mode]['measured']:
        m = wb.get('measured') if isinstance(wb.get('measured'), dict) else {}
        applied['measured_gains'] = list(m.get('gains')) if isinstance(m.get('gains'), list) else None
        applied['applicable'] = False
        applied['apply_note'] = (
            'recipe-owned measured WB is saved in the recipe but needs a runtime interface '
            'the installed build does not expose; applying it would otherwise occupy a '
            'Custom WB slot. Shifts above still apply; the measured neutral does not yet.')
    return applied


def mismatch_indicator(recipe: dict, applied: dict | None = None) -> str | None:
    """Colour-independent text shown when the *applied* WB differs from the recipe's intent.

    Returns ``None`` when the applied WB matches the recipe. Otherwise a short, readable
    string the shooter can act on, e.g. ``APPLIED ≠ RECIPE: measured WB not applied …``
    or ``APPLIED ≠ RECIPE: shift R0 B0 (recipe R-1 B-4)``.
    """
    errors = validate(recipe)
    if errors:
        return 'APPLIED ≠ RECIPE: invalid WB intent: ' + '; '.join(errors)
    applied = applied if applied is not None else resolve_applied(recipe)
    if not isinstance(applied, dict) or type(applied.get('applicable')) is not bool:
        return 'APPLIED ≠ RECIPE: invalid application status'
    if not applied['applicable']:
        return f'APPLIED ≠ RECIPE: {applied.get("apply_note") or "not applied"}'
    observed = {MODE_KEY: applied.get('mode'), RED_KEY: applied.get('red'),
                BLUE_KEY: applied.get('blue'), KELVIN_KEY: applied.get('kelvin')}
    if applied.get('measured_gains') is not None:
        observed[MEASURED_KEY] = {'gains': applied['measured_gains']}
    if validate(observed):
        return 'APPLIED ≠ RECIPE: invalid or incomplete applied WB'
    wb = extract(recipe)
    r_rec, b_rec = wb['red'], wb['blue']
    if (applied['red'], applied['blue']) != (r_rec, b_rec):
        return (f'APPLIED ≠ RECIPE: shift R{_sign(applied["red"])} B{_sign(applied["blue"])} '
                f'(recipe R{_sign(r_rec)} B{_sign(b_rec)})')
    if applied['mode'] != wb['mode']:
        return f'APPLIED ≠ RECIPE: mode {applied["mode"]!r} (recipe {wb["mode"]!r})'
    if MODES.get(wb['mode'], {}).get('kelvin') and applied.get('kelvin') != wb.get('kelvin'):
        return f'APPLIED ≠ RECIPE: {applied.get("kelvin")} K (recipe {wb.get("kelvin")} K)'
    if wb['mode'] == 'custom' and applied['measured_gains'] != wb['measured']['gains']:
        return 'APPLIED ≠ RECIPE: measured neutral differs'
    return None


def switch_active(recipes: dict, name: str) -> dict:
    """Return the WB of the named recipe without mutating any recipe in ``recipes``.

    Modelling the "active recipe" as a pure read proves per-recipe independence: an
    A → B → A switch between two recipes with the same mode and different shifts returns
    each recipe's own shift unchanged, and leaves both recipes untouched.
    """
    if name not in recipes:
        raise WhiteBalanceError(f'no recipe named {name!r}')
    return extract(recipes[name])
