"""Temporary "Family Action" mode for the X-T2 — core toggle + exact restoration.

Owner directive (2026-12-15), Priority 2: prototype one Fn action that recalls an
"Action" Auto-ISO bank (minimum-shutter target 1/500 s), turns on face detection, and
shows a readable ``ACTION`` indicator. A second press restores the exact previous
settings. The active film recipe, recipe white balance, and back-button focus stay
intact, and the physical dials and AF selector are respected (never written).

This module is a pure, offline **state model** (no camera, no numpy). It models the
menu-settable camera state as a dict and provides a single ``toggle`` that is its own
inverse: first press enters Action mode and snapshots exactly what it changes; second
press restores that snapshot byte-for-byte. 5x5 zone AF and Boost are deliberately out
of scope here (owner: "add ... only after the core toggle and restoration are verified").

Field classes
-------------
* **menu** — settings this mode may save and restore: the selected Auto-ISO bank and
  face detection. Only these are ever written.
* **physical** — the shutter/ISO/drive dials and the S/C/M AF-mode selector lever. These
  are read-only hardware positions; the mode never writes them (it "respects the dials").
* **preserved** — the active film recipe, its recipe-owned WB, and back-button focus.
  The mode must leave these exactly as they were; tests assert they are untouched.

Evidence class: MODEL. The X-T2 has three Auto-ISO banks each with a minimum-shutter
setting, face/eye detection, and physical shutter/ISO/drive dials plus an AF-mode lever
(UP, X-T2 manual). Binding an Fn button to this toggle in firmware, and the on-screen
overlay, are the runtime surface this model would drive; that binding is a separate
hardware-dependent step, not included here.
"""
from __future__ import annotations

import copy

ACTION_MIN_SHUTTER_DENOM = 500  # 1/500 s target for the Action bank (owner's starting point)

MENU_FIELDS = ('auto_iso_bank', 'face_detection')
PHYSICAL_FIELDS = ('shutter_dial', 'iso_dial', 'drive_dial', 'af_mode_selector')
PRESERVED_FIELDS = ('film_recipe', 'recipe_wb', 'back_button_focus')
SAVE_KEY = '_action_saved'          # holds the pre-Action snapshot while Action is active
INDICATOR = 'ACTION'


class ActionModeError(ValueError):
    """A camera-state or Action-bank problem that prevents the toggle."""


def default_state() -> dict:
    """A representative X-T2 menu/physical state for modelling and tests."""
    return {
        # menu-settable
        'auto_iso_bank': 1,
        'face_detection': False,
        'auto_iso_banks': {
            1: {'base': 200, 'maximum': 3200, 'min_shutter_denominator': 60},
            2: {'base': 200, 'maximum': 6400, 'min_shutter_denominator': 125},
            3: {'base': 200, 'maximum': 12800, 'min_shutter_denominator': 500},  # the Action bank
        },
        # physical (respected, never written)
        'shutter_dial': 'A', 'iso_dial': 'A', 'drive_dial': 'S', 'af_mode_selector': 'C',
        # preserved
        'film_recipe': 'Classic Chrome', 'recipe_wb': {'white_balance': 'auto'},
        'back_button_focus': True,
    }


def is_action_mode(state: dict) -> bool:
    return isinstance(state, dict) and SAVE_KEY in state


def find_action_bank(state: dict) -> int:
    """Return the Auto-ISO bank whose minimum shutter is at least 1/500 s.

    Picks the fastest-min-shutter bank that meets the target; raises if none does, so the
    caller gets a clear reason rather than a silent no-op.
    """
    banks = state.get('auto_iso_banks')
    if not isinstance(banks, dict) or not banks:
        raise ActionModeError('no auto_iso_banks defined')
    candidates = [(num, cfg) for num, cfg in banks.items()
                  if isinstance(cfg, dict) and isinstance(cfg.get('min_shutter_denominator'), int)
                  and cfg['min_shutter_denominator'] >= ACTION_MIN_SHUTTER_DENOM]
    if not candidates:
        raise ActionModeError(
            f'no Auto-ISO bank has a minimum shutter of 1/{ACTION_MIN_SHUTTER_DENOM}s or faster; '
            'configure one before using Action mode')
    # fastest min shutter wins (largest denominator)
    return max(candidates, key=lambda kv: kv[1]['min_shutter_denominator'])[0]


def _snapshot(state: dict) -> dict:
    """Record the menu fields' pre-Action state, including which were *absent*.

    Recording absence lets ``exit()`` remove any menu key that Action mode created, so
    ``toggle(toggle(state)) == state`` holds even for an input that omits a menu field.
    """
    return {'values': {k: copy.deepcopy(state[k]) for k in MENU_FIELDS if k in state},
            'absent': [k for k in MENU_FIELDS if k not in state]}


def enter(state: dict) -> dict:
    """Enter Action mode: snapshot the menu fields, then apply the Action overlay.

    Returns a new state (the input is not mutated). Preserved and physical fields are
    copied through unchanged.
    """
    if is_action_mode(state):
        raise ActionModeError('already in Action mode')
    bank = find_action_bank(state)
    new = copy.deepcopy(state)
    new[SAVE_KEY] = _snapshot(state)
    new['auto_iso_bank'] = bank
    new['face_detection'] = True
    return new


def exit(state: dict) -> dict:
    """Leave Action mode, restoring the exact pre-Action menu settings."""
    if not is_action_mode(state):
        raise ActionModeError('not in Action mode')
    saved = state[SAVE_KEY]
    if (not isinstance(saved, dict) or not isinstance(saved.get('values'), dict)
            or not isinstance(saved.get('absent'), list)):
        raise ActionModeError('invalid Action snapshot')
    values, absent = saved['values'], saved['absent']
    # Every menu field must occur exactly once, either saved or originally absent.
    if (len(values) + len(absent) != len(MENU_FIELDS)
            or any(k not in values and k not in absent for k in MENU_FIELDS)):
        raise ActionModeError('Action snapshot must cover exactly the menu fields')
    new = copy.deepcopy(state)
    saved = new.pop(SAVE_KEY)
    for k in MENU_FIELDS:
        if k in saved['values']:
            new[k] = saved['values'][k]
        else:
            new.pop(k, None)
    return new


def toggle(state: dict) -> dict:
    """One Fn press: enter Action mode if inactive, else restore the previous settings."""
    return exit(state) if is_action_mode(state) else enter(state)


def action_indicator(state: dict) -> str | None:
    """``'ACTION'`` while Action mode is active, else ``None`` (colour-independent text)."""
    return INDICATOR if is_action_mode(state) else None


def readout(state: dict, wb_text: str | None = None) -> str:
    """A short status line: active recipe, its WB, and the ACTION indicator when active.

    ``wb_text`` is the caller's formatted WB (e.g. from ``tools/xt2_wb.format_wb``); if
    omitted, the recipe's ``white_balance`` or extracted WB ``mode`` is shown.
    Colour-independent text.
    """
    recipe = state.get('film_recipe', '?')
    if wb_text is None:
        wb = state.get('recipe_wb') or {}
        wb_text = wb.get('white_balance', wb.get('mode', '?')) if isinstance(wb, dict) else '?'
    parts = [str(recipe), str(wb_text)]
    ind = action_indicator(state)
    if ind:
        parts.append(ind)
    return ' · '.join(parts)
