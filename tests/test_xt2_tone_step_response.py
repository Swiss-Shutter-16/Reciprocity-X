from tools.xt2_tone_step_response import LEVELS, slope


def test_slope_exact_line():
    assert slope(LEVELS, [10 + 3 * x for x in LEVELS]) == 3


def test_slope_flat_and_negative():
    assert slope(LEVELS, [5] * 7) == 0
    assert slope(LEVELS, [-2 * x for x in LEVELS]) == -2


def test_grid_mismatch_rejected():
    import pytest

    from tools.xt2_tone_step_response import check_grids

    check_grids((100, 149), (100, 149), "ok")
    with pytest.raises(ValueError):
        check_grids((100, 149), (100, 150), "extra JPEG block column")


def test_later_pair_self_consistent_but_off_baseline_rejected():
    import pytest

    from tools.xt2_tone_step_response import check_grids

    # RAW and JPEG of a later frame agree with each other (100x149) but not with the baseline (100x150)
    check_grids((100, 149), (100, 149), "pair ok")
    with pytest.raises(ValueError):
        check_grids((100, 150), (100, 149), "later frame vs baseline")
