import hashlib
import json

import pytest

from tools.xt2_calibration_steps import compare, main


def _report():
    highlight = [79, 84, 90, 94, 103, 104, 113]
    shadow = [131, 126, 120, 119, 114, 111, 97]
    return {'quantiles': [0.25, 0.9],
            'highlight_luma': [[40, value] for value in highlight],
            'shadow_luma': [[value, 180] for value in shadow]}


def test_nonuniform_steps_are_compared_against_axis_zero():
    result = compare(_report(), 'highlight', 0.9, 12)
    assert result['baseline_luma'] == 90
    assert result['selected_step'] == 2
    assert result['absolute_error'] == 1
    assert [row['luma_delta'] for row in result['steps']] == [-11, -6, 0, 4, 13, 14, 23]
    shadow = compare(_report(), 'shadow', 0.25, -8)
    assert shadow['baseline_luma'] == 120
    assert shadow['selected_step'] == 3


def test_tie_prefers_step_closest_to_zero():
    assert compare(_report(), 'highlight', 0.9, 2)['selected_step'] == 0


def test_fails_closed_on_absent_quantile_or_invalid_luma():
    report = _report()
    with pytest.raises(ValueError, match='absent'):
        compare(report, 'highlight', 0.75, 0)
    report['highlight_luma'][1][0] = float('nan')
    with pytest.raises(ValueError, match='finite'):
        compare(report, 'highlight', 0.9, 0)


def test_cli_pins_report_and_leaves_color_uncalibrated(tmp_path, capsys):
    source = tmp_path / 'report.json'
    source.write_text(json.dumps(_report()))
    main([str(source), '--axis', 'color', '--quantile', '0.9', '--target-delta', '5'])
    result = json.loads(capsys.readouterr().out)
    assert result['status'] == 'uncalibrated'
    assert result['report_sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()
    assert 'selected_step' not in result
