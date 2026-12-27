"""Compare a requested luma change to the seven steps in an X-T2 tone sweep.

The report must describe levels -2 through +4 in that order, with each row
holding luma at the declared quantiles. Each axis uses its own zero baseline.
Results describe the supplied scene and quantile. The editor is independent
of this command, and Color requires separate chroma measurements.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

LEVELS = (-2, -1, 0, 1, 2, 3, 4)
MAX_REPORT_BYTES = 128 * 1024


def _finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def compare(report, axis, quantile, target_delta):
    """Return per-step residuals and the closest available discrete step."""
    if axis not in ('highlight', 'shadow', 'color'):
        raise ValueError('unknown calibration axis')
    if not isinstance(report, dict) or not _finite(target_delta) or not _finite(quantile):
        raise ValueError('report, finite target and finite quantile are required')
    if axis == 'color':
        return {'axis': axis, 'status': 'uncalibrated', 'reason': 'Color requires a chroma sweep'}
    quantiles = report.get('quantiles')
    if (not isinstance(quantiles, list) or not quantiles
            or any(not _finite(q) or not 0 < q < 1 for q in quantiles)
            or any(a >= b for a, b in zip(quantiles, quantiles[1:]))):
        raise ValueError('expected strictly increasing report quantiles in (0, 1)')
    if quantile not in quantiles:
        raise ValueError('requested quantile is absent from the measured report')

    rows = report.get(axis + '_luma')
    if (not isinstance(rows, list) or len(rows) != len(LEVELS)
            or any(not isinstance(row, list) or len(row) != len(quantiles)
                   or any(not _finite(v) or not 0 <= v <= 255 for v in row) for row in rows)):
        raise ValueError(f'{axis} requires seven rows of finite 8-bit luma')
    column = quantiles.index(quantile)
    baseline = rows[LEVELS.index(0)][column]
    scores = []
    for step, row in zip(LEVELS, rows):
        delta = row[column] - baseline
        scores.append({'step': step, 'luma_delta': round(delta, 6),
                       'absolute_error': round(abs(delta - target_delta), 6)})
    best = min(scores, key=lambda item: (item['absolute_error'], abs(item['step']), item['step']))
    return {
        'axis': axis, 'status': 'comparison against supplied report',
        'quantile': quantile, 'target_luma_delta': target_delta,
        'baseline_luma': baseline, 'selected_step': best['step'],
        'absolute_error': best['absolute_error'], 'steps': scores,
        'evidence_limit': 'scene and quantile from the supplied sweep',
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    parser.add_argument('--axis', choices=('highlight', 'shadow', 'color'), required=True)
    parser.add_argument('--quantile', type=float, required=True)
    parser.add_argument('--target-delta', type=float, required=True)
    args = parser.parse_args(argv)
    try:
        with args.report.open('rb') as stream:
            data = stream.read(MAX_REPORT_BYTES + 1)
        if len(data) > MAX_REPORT_BYTES:
            raise ValueError('report exceeds 128 KiB')
        result = compare(json.loads(data), args.axis, args.quantile, args.target_delta)
    except (ValueError, OSError, RecursionError, OverflowError) as error:
        parser.error(str(error))
    result['report_sha256'] = hashlib.sha256(data).hexdigest()
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == '__main__':
    main()
