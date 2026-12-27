"""Tests for recipe-owned white balance (tools/xt2_wb.py).

Covers the owner's acceptance points for the smallest working slice:
  * recipe-owned WB with independent R/B shifts;
  * reject invalid values clearly;
  * A -> B -> A switch between two recipes with the same mode and different shifts;
  * persistence across a save/reload round trip;
  * stock Custom WB slots left intact (apply targets no slot);
  * save vs. apply distinguished; colour-independent text readout and mismatch indicator.
"""
import json
import tempfile
import unittest
from pathlib import Path

from tools import xt2_wb as WB


def _recipe(name, **wb):
    r = {'name': name, 'film_simulation': 'Provia',
         WB.MODE_KEY: 'auto', WB.RED_KEY: 0, WB.BLUE_KEY: 0}
    r.update(wb)
    return r


class ValidateTests(unittest.TestCase):
    def test_defaults_valid(self):
        self.assertEqual(WB.validate(_recipe('x')), [])

    def test_all_modes_valid(self):
        for mode, meta in WB.MODES.items():
            r = _recipe('x', **{WB.MODE_KEY: mode})
            if meta['kelvin']:
                r[WB.KELVIN_KEY] = 4000
            if meta['measured']:
                r[WB.MEASURED_KEY] = {'gains': [1.02, 1.0, 0.98], 'label': 'grey card'}
            self.assertEqual(WB.validate(r), [], mode)

    def test_unknown_mode_rejected(self):
        errs = WB.validate(_recipe('x', **{WB.MODE_KEY: 'tungsten'}))
        self.assertTrue(any('not one of' in e for e in errs))

    def test_shift_out_of_range_rejected(self):
        for bad in (10, -10, 1.5, True):
            errs = WB.validate(_recipe('x', **{WB.RED_KEY: bad}))
            self.assertTrue(errs, bad)

    def test_kelvin_requires_mode(self):
        # Kelvin value with a non-kelvin mode is rejected.
        errs = WB.validate(_recipe('x', **{WB.MODE_KEY: 'auto', WB.KELVIN_KEY: 4000}))
        self.assertTrue(any(WB.KELVIN_KEY in e for e in errs))

    def test_kelvin_mode_requires_value(self):
        errs = WB.validate(_recipe('x', **{WB.MODE_KEY: 'kelvin'}))
        self.assertTrue(any('required' in e for e in errs))

    def test_kelvin_range_enforced(self):
        for bad in (2000, 12000, 2499, 10001):
            errs = WB.validate(_recipe('x', **{WB.MODE_KEY: 'kelvin', WB.KELVIN_KEY: bad}))
            self.assertTrue(errs, bad)
        for ok in (WB.KELVIN_MIN, 5000, WB.KELVIN_MAX):
            self.assertEqual(WB.validate(_recipe('x', **{WB.MODE_KEY: 'kelvin', WB.KELVIN_KEY: ok})), [], ok)

    def test_measured_requires_mode_and_shape(self):
        # measured block without custom mode -> rejected
        errs = WB.validate(_recipe('x', **{WB.MEASURED_KEY: {'gains': [1, 1, 1]}}))
        self.assertTrue(any(WB.MEASURED_KEY in e for e in errs))
        # custom mode without measured block -> rejected
        errs = WB.validate(_recipe('x', **{WB.MODE_KEY: 'custom'}))
        self.assertTrue(any('required' in e for e in errs))
        # malformed gains -> rejected
        for bad in ([1, 1], [1, 1, 0], [1, 1, -1], 'x', {'gains': 'no'}):
            r = _recipe('x', **{WB.MODE_KEY: 'custom', WB.MEASURED_KEY: ({'gains': bad} if isinstance(bad, list) else bad)})
            self.assertTrue(WB.validate(r), bad)

    def test_measured_gains_must_be_finite(self):
        # NaN / Infinity / 1e309 (-> inf) must be rejected, not slip past the x<=0 check.
        for bad in ([float('nan'), 1, 1], [float('inf'), 1, 1], [1e309, 1, 1], [1, 1, float('-inf')]):
            r = _recipe('x', **{WB.MODE_KEY: 'custom', WB.MEASURED_KEY: {'gains': bad}})
            self.assertTrue(WB.validate(r), bad)


class IndependenceTests(unittest.TestCase):
    def test_a_b_a_same_mode_different_shift(self):
        # Two recipes, same mode (auto), different shifts. The core requirement.
        a = _recipe('A', **{WB.RED_KEY: 1, WB.BLUE_KEY: -1})
        b = _recipe('B', **{WB.RED_KEY: -3, WB.BLUE_KEY: 2})
        recipes = {'A': a, 'B': b}
        wa1 = WB.switch_active(recipes, 'A')
        wb = WB.switch_active(recipes, 'B')
        wa2 = WB.switch_active(recipes, 'A')
        self.assertEqual((wa1['red'], wa1['blue']), (1, -1))
        self.assertEqual((wb['red'], wb['blue']), (-3, 2))
        self.assertEqual(wa2, wa1)  # A unchanged after visiting B
        # neither recipe object was mutated by switching
        self.assertEqual(a[WB.RED_KEY], 1)
        self.assertEqual(b[WB.RED_KEY], -3)

    def test_extract_does_not_mutate(self):
        a = _recipe('A', **{WB.MODE_KEY: 'custom', WB.MEASURED_KEY: {'gains': [1, 1, 1]}})
        before = json.dumps(a, sort_keys=True)
        wb = WB.extract(a)
        wb['measured']['gains'][0] = 99  # mutating the extract must not touch the recipe
        self.assertEqual(json.dumps(a, sort_keys=True), before)


class PersistenceTests(unittest.TestCase):
    def test_round_trip(self):
        r = _recipe('Classic Chrome', **{WB.MODE_KEY: 'kelvin', WB.KELVIN_KEY: 4000,
                                         WB.RED_KEY: -1, WB.BLUE_KEY: -4})
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'r.json'
            p.write_text(json.dumps(r))
            back = json.loads(p.read_text())
        self.assertEqual(WB.extract(back), WB.extract(r))
        self.assertEqual(WB.validate(back), [])


class ApplyTests(unittest.TestCase):
    def test_snapshot_cannot_hide_invalid_recipe(self):
        applied = WB.resolve_applied({})
        for bad in ({WB.RED_KEY: 0.5}, {WB.MODE_KEY: []}, {WB.MODE_KEY: {}}):
            self.assertIn('invalid WB intent', WB.mismatch_indicator(bad, applied))
            self.assertFalse(WB.resolve_applied(bad)['applicable'])
            self.assertIsInstance(WB.format_wb(bad), str)

    def test_invalid_or_stale_snapshot_cannot_match(self):
        base = WB.resolve_applied({})
        for change in ({'applicable': 'false'}, {'red': False}, {'blue': 0.0},
                       {'mode': []}, {'kelvin': 5000}, {'measured_gains': [1, 2, 3]}):
            self.assertIsNotNone(WB.mismatch_indicator({}, {**base, **change}))
        self.assertIsNotNone(WB.mismatch_indicator({}, {'applicable': True}))

    def test_measured_comparison_checks_all_gains_without_disclosing_them(self):
        recipe = {WB.MODE_KEY: 'custom', WB.MEASURED_KEY: {'gains': [1, 2, 3]}}
        snapshot = dict(WB.resolve_applied(recipe), applicable=True)
        self.assertIsNone(WB.mismatch_indicator(recipe, snapshot))
        for gains in (None, [True, 2, 3], [1, 2, 3.001], [1, 2, float('inf')], [1, 2, 10**500]):
            text = WB.mismatch_indicator(recipe, dict(snapshot, measured_gains=gains))
            self.assertIn('APPLIED', text)
            self.assertNotIn('3.001', text)
        self.assertFalse(WB.resolve_applied(recipe)['applicable'])

    def test_shift_modes_applicable_and_no_slot(self):
        for mode in ('auto', 'daylight', 'shade', 'incandescent'):
            applied = WB.resolve_applied(_recipe('x', **{WB.MODE_KEY: mode, WB.RED_KEY: 2, WB.BLUE_KEY: -3}))
            self.assertTrue(applied['applicable'], mode)
            self.assertFalse(applied['targets_camera_slot'], mode)
            self.assertEqual((applied['red'], applied['blue']), (2, -3))
            self.assertIsNone(WB.mismatch_indicator(_recipe('x', **{WB.MODE_KEY: mode, WB.RED_KEY: 2, WB.BLUE_KEY: -3})))

    def test_kelvin_applicable(self):
        r = _recipe('x', **{WB.MODE_KEY: 'kelvin', WB.KELVIN_KEY: 5600})
        applied = WB.resolve_applied(r)
        self.assertTrue(applied['applicable'])
        self.assertEqual(applied['kelvin'], 5600)
        self.assertIsNone(WB.mismatch_indicator(r, applied))

    def test_invalid_intent_is_not_applicable(self):
        # resolve_applied must not report a successful match for invalid WB intent.
        bad_recipes = [
            {WB.MODE_KEY: 'kelvin'},                               # kelvin mode, no value
            {WB.MODE_KEY: 'kelvin', WB.KELVIN_KEY: 99999},         # out of range
            {WB.MODE_KEY: 'auto', WB.RED_KEY: 50},                 # shift out of range
            {WB.MODE_KEY: 'auto', WB.RED_KEY: 1.5},                # non-integer shift
            {WB.MODE_KEY: 'tungsten'},                             # unknown mode
        ]
        for wb in bad_recipes:
            r = _recipe('x', **wb)
            applied = WB.resolve_applied(r)
            self.assertFalse(applied['applicable'], wb)
            self.assertIsNotNone(WB.mismatch_indicator(r, applied), wb)

    def test_measured_saved_but_not_applied_without_slot(self):
        # Save vs apply: the measured block persists, but apply is gated and touches no slot.
        r = _recipe('x', **{WB.MODE_KEY: 'custom', WB.MEASURED_KEY: {'gains': [1.05, 1.0, 0.95]}})
        self.assertEqual(WB.validate(r), [])            # saving is fine
        applied = WB.resolve_applied(r)
        self.assertFalse(applied['applicable'])          # applying is gated
        self.assertFalse(applied['targets_camera_slot'])  # stock slots intact
        self.assertEqual(applied['measured_gains'], [1.05, 1.0, 0.95])
        ind = WB.mismatch_indicator(r, applied)
        self.assertIsNotNone(ind)
        self.assertIn('APPLIED', ind)


class FormatTests(unittest.TestCase):
    def test_text_readouts(self):
        self.assertEqual(
            WB.format_wb(_recipe('x', **{WB.MODE_KEY: 'kelvin', WB.KELVIN_KEY: 4000,
                                         WB.RED_KEY: -1, WB.BLUE_KEY: -4})),
            '4000 K · R-1 B-4')
        self.assertEqual(
            WB.format_wb(_recipe('x', **{WB.MODE_KEY: 'auto', WB.RED_KEY: 1, WB.BLUE_KEY: -1})),
            'Auto · R+1 B-1')
        self.assertEqual(
            WB.format_wb(_recipe('x', **{WB.MODE_KEY: 'daylight'})),
            'Daylight · R+0 B+0')
        s = WB.format_wb(_recipe('x', **{WB.MODE_KEY: 'custom',
                                         WB.MEASURED_KEY: {'gains': [1, 1, 1], 'label': 'grey'}}))
        self.assertIn('Custom (measured)', s)
        self.assertIn('"grey"', s)

    def test_format_accepts_extracted(self):
        r = _recipe('x', **{WB.MODE_KEY: 'shade', WB.RED_KEY: 2})
        self.assertEqual(WB.format_wb(WB.extract(r)), WB.format_wb(r))


if __name__ == '__main__':
    unittest.main()
