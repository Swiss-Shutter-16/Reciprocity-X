"""2.39:1 framing guide for the X-T2, with optional dimming outside the frame.

Owner directive (2026-12-15), next features: a 2.39:1 framing guide with optional dimming
of the area outside the frame. This is a pure, offline **geometry model** (no camera):
given the sensor/frame size and a target aspect ratio, it returns the largest centered
crop of that aspect, the letterbox/pillarbox regions to dim, and normalized (0..1)
coordinates an overlay can draw. The on-screen overlay itself is the runtime surface.

The X-T2 sensor is 6000x4000 (3:2). A 2.39:1 crop is wider than 3:2, so it keeps the full
width and loses height (letterbox bars top and bottom). The model handles both cases — a
target wider than the frame is width-limited (horizontal bars); a narrower target is
height-limited (vertical bars) — so other guides (16:9, 1:1, 65:24) work too.

Evidence class: MODEL (geometry). The guide math is exact; the on-camera overlay and the
Fn/menu toggle that turns it on are a separate runtime surface.
"""
from __future__ import annotations

from fractions import Fraction

X_T2_SENSOR = (6000, 4000)       # 3:2
CINEMASCOPE = Fraction(239, 100)  # 2.39:1


class FramingError(ValueError):
    """An invalid frame size or aspect ratio."""


def _as_ratio(aspect) -> Fraction:
    """Accept 2.39, '2.39:1', '16:9', (16, 9) or a Fraction; return width/height > 0."""
    if isinstance(aspect, Fraction):
        r = aspect
    elif isinstance(aspect, (tuple, list)) and len(aspect) == 2:
        r = Fraction(int(aspect[0]), int(aspect[1]))
    elif isinstance(aspect, str) and ':' in aspect:
        w, h = aspect.split(':', 1)
        r = Fraction(w.strip()) / Fraction(h.strip())
    elif isinstance(aspect, (int, float)):
        r = Fraction(aspect).limit_denominator(10000)
    else:
        raise FramingError(f'cannot read aspect {aspect!r}')
    if r <= 0:
        raise FramingError('aspect must be positive')
    return r


def guide(frame_w: int = X_T2_SENSOR[0], frame_h: int = X_T2_SENSOR[1],
          aspect=CINEMASCOPE) -> dict:
    """Largest centered crop of ``aspect`` within ``frame_w`` x ``frame_h``.

    Returns the crop as integer pixels ``(x, y, w, h)``, the list of regions **outside**
    the crop (the parts an overlay would dim), the crop in normalized 0..1 coordinates,
    and whether the crop is width- or height-limited. The crop is centred; rounding keeps
    it within the frame and symmetric to within one pixel.
    """
    if not all(isinstance(v, int) and v > 0 for v in (frame_w, frame_h)):
        raise FramingError('frame_w and frame_h must be positive integers')
    r = _as_ratio(aspect)
    frame_r = Fraction(frame_w, frame_h)
    if r >= frame_r:
        # target is wider (or equal): full width, reduced height -> horizontal bars
        crop_w = frame_w
        crop_h = int(round(frame_w / r))
        crop_h = min(crop_h, frame_h)
        x, y = 0, (frame_h - crop_h) // 2
        limited = 'width'
        outside = _hbars(frame_w, frame_h, y, crop_h)
    else:
        # target is taller: full height, reduced width -> vertical bars
        crop_h = frame_h
        crop_w = int(round(frame_h * r))
        crop_w = min(crop_w, frame_w)
        x, y = (frame_w - crop_w) // 2, 0
        limited = 'height'
        outside = _vbars(frame_w, frame_h, x, crop_w)
    crop = (x, y, crop_w, crop_h)
    return {
        'frame': (frame_w, frame_h),
        'aspect': f'{r.numerator}:{r.denominator}',
        'aspect_value': round(float(r), 4),
        'crop': crop,
        'limited': limited,
        'outside': outside,
        'crop_norm': (x / frame_w, y / frame_h, crop_w / frame_w, crop_h / frame_h),
    }


def _hbars(fw: int, fh: int, y: int, ch: int) -> list[tuple]:
    bars = []
    if y > 0:
        bars.append((0, 0, fw, y))              # top
    bottom = y + ch
    if bottom < fh:
        bars.append((0, bottom, fw, fh - bottom))  # bottom
    return bars


def _vbars(fw: int, fh: int, x: int, cw: int) -> list[tuple]:
    bars = []
    if x > 0:
        bars.append((0, 0, x, fh))              # left
    right = x + cw
    if right < fw:
        bars.append((right, 0, fw - right, fh))  # right
    return bars


def thirds(crop: tuple) -> dict:
    """Rule-of-thirds lines inside a crop ``(x, y, w, h)`` — absolute pixel coordinates."""
    x, y, w, h = crop
    return {
        'vertical': [x + w // 3, x + 2 * w // 3],
        'horizontal': [y + h // 3, y + 2 * h // 3],
    }


def describe(g: dict) -> str:
    """Colour-independent one-line summary, e.g. ``2.39:1 guide · crop 6000x2510 · 2 bars``."""
    _, _, w, h = g['crop']
    return f"{g['aspect_value']:.2f}:1 guide · crop {w}x{h} · {len(g['outside'])} dim region(s)"
