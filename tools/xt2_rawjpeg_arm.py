"""RAW+JPEG arming Fn action for the X-T2 — JPEG Fine by default.

Owner directive (2026-12-15), next features: shoot JPEG Fine by default, but let one Fn
action *arm* RAW+JPEG for the next **one or three successful captures**, showing the
remaining count. After the final armed capture — or an explicit cancel — the previous
image-quality setting is restored.

This is a pure, offline **state model** (no camera). "Successful capture" is the only
thing that decrements the counter: a failed/aborted frame does not consume an armed shot.
Binding the Fn button and reading the live quality setting are a separate runtime surface.

Evidence class: MODEL. The X-T2's IMAGE QUALITY menu offers FINE, NORMAL, and the three
RAW combinations (RAW, FINE+RAW, NORMAL+RAW) (UP, X-T2 manual). This models the arming
logic and restoration; the Fn binding and the count overlay are the runtime surface.
"""
from __future__ import annotations

DEFAULT_QUALITY = 'FINE'          # JPEG Fine by default (owner)
ARMED_QUALITY = 'RAW+FINE'        # RAW + JPEG Fine while armed
ALLOWED_COUNTS = (1, 3)           # "one or three successful captures"
QUALITIES = ('FINE', 'NORMAL', 'RAW', 'RAW+FINE', 'RAW+NORMAL')


class ArmError(ValueError):
    """An arming request that cannot be honoured."""


def default_state() -> dict:
    """Idle state: JPEG Fine, not armed."""
    return {'image_quality': DEFAULT_QUALITY, 'armed': False,
            'remaining': 0, 'saved_quality': None}


def is_armed(state: dict) -> bool:
    """Validate the snapshot before reporting or changing its arming state."""
    armed = state.get('armed', False)
    left = state.get('remaining', 0)
    saved = state.get('saved_quality')
    if type(armed) is not bool or type(left) is not int:
        raise ArmError('armed must be boolean and remaining must be an integer')
    if armed:
        if saved not in QUALITIES or state.get('image_quality') != ARMED_QUALITY:
            raise ArmError('missing or invalid saved or active quality')
        if not 1 <= left <= max(ALLOWED_COUNTS):
            raise ArmError('invalid remaining count while armed')
    elif saved is not None or left != 0:
        raise ArmError('idle state contains an unfinished arm')
    return armed


def arm(state: dict, count: int = 1) -> dict:
    """Arm RAW+JPEG for the next ``count`` successful captures (count in {1, 3}).

    Saves the current quality (to restore later) only on the first arm; re-arming while
    already armed just updates the remaining count and keeps the originally saved quality.
    Returns a new state; the input is not mutated.
    """
    if type(count) is not int or count not in ALLOWED_COUNTS:
        raise ArmError(f'count must be one of {ALLOWED_COUNTS}, got {count!r}')
    new = dict(state)
    if not is_armed(state):
        new['saved_quality'] = state.get('image_quality', DEFAULT_QUALITY)
        if new['saved_quality'] not in QUALITIES:
            raise ArmError('cannot save an unknown quality')
    new['armed'] = True
    new['remaining'] = count
    new['image_quality'] = ARMED_QUALITY
    return new


def on_capture(state: dict, success: bool = True) -> dict:
    """Record a capture. A *successful* capture while armed consumes one armed shot.

    When the last armed shot is consumed, the saved quality is restored and the action
    disarms. A failed/aborted capture (``success=False``) consumes nothing. Captures made
    while not armed pass through unchanged. Returns a new state.
    """
    if type(success) is not bool:
        raise ArmError('capture success must be boolean')
    if not is_armed(state) or not success:
        return dict(state)
    new = dict(state)
    new['remaining'] -= 1
    if new['remaining'] == 0:
        return _restore(new)
    return new


def cancel(state: dict) -> dict:
    """Explicitly cancel arming and restore the previous quality (no-op if not armed)."""
    if not is_armed(state):
        return dict(state)
    return _restore(dict(state))


def _restore(new: dict) -> dict:
    new['image_quality'] = new['saved_quality']
    new['armed'] = False
    new['remaining'] = 0
    new['saved_quality'] = None
    return new


def remaining(state: dict) -> int | None:
    """Armed shots left, or ``None`` when not armed."""
    return state.get('remaining') if is_armed(state) else None


def status(state: dict) -> str:
    """Colour-independent one-liner, e.g. ``RAW+FINE · 2 left`` or ``FINE``."""
    if is_armed(state):
        n = state.get('remaining', 0)
        return f'{state.get("image_quality", ARMED_QUALITY)} · {n} left'
    return str(state.get('image_quality', DEFAULT_QUALITY))
