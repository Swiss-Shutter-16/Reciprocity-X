"""Tests for the temporary Family Action mode (tools/xt2_action_mode.py).

Owner acceptance for the core slice: one toggle recalls the Action Auto-ISO bank
(min shutter 1/500 s) + face detection + ACTION indicator; a second press restores the
exact previous settings; film recipe, recipe WB and back-button focus stay intact; the
physical dials and AF selector are respected (never written).
"""
import copy
import json
import unittest

from tools import xt2_action_mode as A


class EnterTests(unittest.TestCase):
    def test_enter_applies_action_overlay(self):
        s0 = A.default_state()
        s1 = A.enter(s0)
        # Action bank selected and it really is the 1/500s bank.
        self.assertTrue(A.is_action_mode(s1))
        self.assertEqual(s1['auto_iso_bank'], A.find_action_bank(s0))
        bank = s1['auto_iso_banks'][s1['auto_iso_bank']]
        self.assertGreaterEqual(bank['min_shutter_denominator'], A.ACTION_MIN_SHUTTER_DENOM)
        self.assertTrue(s1['face_detection'])
        self.assertEqual(A.action_indicator(s1), 'ACTION')

    def test_enter_preserves_recipe_wb_bbf(self):
        s0 = A.default_state()
        s0['film_recipe'] = 'Velvia'
        s0['recipe_wb'] = {'white_balance': 'kelvin', 'white_balance_kelvin': 4000}
        s1 = A.enter(s0)
        for k in A.PRESERVED_FIELDS:
            self.assertEqual(s1[k], s0[k], k)

    def test_enter_respects_physical(self):
        s0 = A.default_state()
        s1 = A.enter(s0)
        for k in A.PHYSICAL_FIELDS:
            self.assertEqual(s1[k], s0[k], k)

    def test_enter_does_not_mutate_input(self):
        s0 = A.default_state()
        before = json.dumps(s0, sort_keys=True, default=str)
        A.enter(s0)
        self.assertEqual(json.dumps(s0, sort_keys=True, default=str), before)


class RestoreTests(unittest.TestCase):
    def test_exact_restoration_arbitrary_values(self):
        s0 = A.default_state()
        s0['auto_iso_bank'] = 2
        s0['face_detection'] = False
        s1 = A.toggle(s0)            # enter
        s2 = A.toggle(s1)            # restore
        self.assertFalse(A.is_action_mode(s2))
        self.assertEqual(s2['auto_iso_bank'], 2)
        self.assertFalse(s2['face_detection'])

    def test_toggle_is_its_own_inverse(self):
        s0 = A.default_state()
        s2 = A.toggle(A.toggle(s0))
        self.assertEqual(json.dumps(s2, sort_keys=True, default=str),
                         json.dumps(s0, sort_keys=True, default=str))

    def test_restoration_preserves_everything_else(self):
        s0 = A.default_state()
        s0['film_recipe'] = 'Acros'
        s0['back_button_focus'] = True
        s2 = A.toggle(A.toggle(s0))
        for k in A.PRESERVED_FIELDS + A.PHYSICAL_FIELDS:
            self.assertEqual(s2[k], s0[k], k)

    def test_inverse_holds_when_menu_field_absent(self):
        # An input that omits a menu field must still round-trip exactly (the field stays absent).
        for missing in A.MENU_FIELDS:
            s0 = A.default_state()
            del s0[missing]
            s2 = A.toggle(A.toggle(s0))
            self.assertNotIn(missing, s2, missing)
            self.assertEqual(json.dumps(s2, sort_keys=True, default=str),
                             json.dumps(s0, sort_keys=True, default=str), missing)

    def test_restore_even_if_face_detection_was_on(self):
        # If face detection was already on, restoration still returns the recorded value.
        s0 = A.default_state()
        s0['face_detection'] = True
        s0['auto_iso_bank'] = 1
        s2 = A.toggle(A.toggle(s0))
        self.assertTrue(s2['face_detection'])
        self.assertEqual(s2['auto_iso_bank'], 1)


class GuardTests(unittest.TestCase):
    def test_exit_rejects_foreign_fields_in_either_snapshot_section(self):
        for field in (*A.PHYSICAL_FIELDS, *A.PRESERVED_FIELDS, 'remaining', A.SAVE_KEY):
            for section in ('values', 'absent'):
                with self.subTest(field=field, section=section):
                    active = A.enter(A.default_state())
                    saved = active[A.SAVE_KEY]
                    if section == 'values':
                        saved['values'][field] = 'stale'
                    else:
                        saved['absent'].append(field)
                    before = copy.deepcopy(active)
                    with self.assertRaises(A.ActionModeError):
                        A.toggle(active)
                    self.assertEqual(active, before)

    def test_snapshot_must_cover_each_menu_field_once(self):
        for snapshot in (
            None, {}, {'values': [], 'absent': []}, {'values': {}, 'absent': None},
            {'values': {}, 'absent': ['face_detection']},
            {'values': {}, 'absent': ['face_detection', 'face_detection']},
            {'values': {'face_detection': True}, 'absent': ['face_detection']},
            {'values': {}, 'absent': ['auto_iso_bank', []]},
        ):
            with self.subTest(snapshot=snapshot):
                active = A.enter(A.default_state())
                active[A.SAVE_KEY] = snapshot
                with self.assertRaises(A.ActionModeError):
                    A.exit(active)

    def test_all_menu_presence_combinations_keep_intervening_changes(self):
        for mask in range(1 << len(A.MENU_FIELDS)):
            with self.subTest(mask=mask):
                original = A.default_state()
                for i, field in enumerate(A.MENU_FIELDS):
                    if mask & (1 << i):
                        del original[field]
                active = A.enter(original)
                changes = dict(film_recipe='B', recipe_wb={'red': -2, 'blue': 3},
                               shutter_dial='250', back_button_focus=False, remaining=2)
                active.update(changes)
                self.assertEqual(A.exit(active), {**original, **changes})

    def test_no_action_bank_raises(self):
        s0 = A.default_state()
        for cfg in s0['auto_iso_banks'].values():
            cfg['min_shutter_denominator'] = 60  # none meets 1/500
        with self.assertRaises(A.ActionModeError):
            A.enter(s0)

    def test_double_enter_and_bad_exit_raise(self):
        s0 = A.default_state()
        s1 = A.enter(s0)
        with self.assertRaises(A.ActionModeError):
            A.enter(s1)
        with self.assertRaises(A.ActionModeError):
            A.exit(s0)

    def test_picks_fastest_bank(self):
        s0 = A.default_state()
        s0['auto_iso_banks'][2]['min_shutter_denominator'] = 1000
        self.assertEqual(A.find_action_bank(s0), 2)


class ReadoutTests(unittest.TestCase):
    def test_readout_shows_action_when_active(self):
        s0 = A.default_state()
        s0['film_recipe'] = 'Classic Chrome'
        self.assertIsNone(A.action_indicator(s0))
        r0 = A.readout(s0, wb_text='4000 K · R-1 B-4')
        self.assertIn('Classic Chrome', r0)
        self.assertIn('4000 K', r0)
        self.assertNotIn('ACTION', r0)
        r1 = A.readout(A.enter(s0), wb_text='4000 K · R-1 B-4')
        self.assertIn('ACTION', r1)

    def test_readout_defaults_to_mode_name(self):
        s0 = A.default_state()
        s0['recipe_wb'] = {'white_balance': 'shade'}
        self.assertIn('shade', A.readout(s0))


if __name__ == '__main__':
    unittest.main()
