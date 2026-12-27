"""Tests for complete recipe-owned X-T2 WB application plans."""
from __future__ import annotations

import unittest

from tools import xt2_wb_application as application
from tools import xt2_wb


def recipe(name: str, **values) -> dict:
    return {
        "name": name,
        "white_balance": "auto",
        "white_balance_red": 0,
        "white_balance_blue": 0,
        **values,
    }


class RecordingTarget:
    """Authored transaction target that leaves stock slots alone."""

    def __init__(self):
        self.calls: list[application.RecipeWBPlan] = []
        self.custom_slots = ((1.01, 1.0, 0.99), (1.02, 1.0, 0.98), (1.03, 1.0, 0.97))
        self.active = None
        self.rollback_count = 0
        self.bad_readback = False

    def stage_recipe_white_balance(self, plan):
        self.calls.append(plan)
        return RecordingTransaction(self, plan)


class RecordingTransaction:
    def __init__(self, target, plan):
        self.target = target
        self.plan = plan
        self.previous = target.active

    def commit(self):
        self.target.active = self.plan

    def readback(self):
        plan = self.plan
        return application.RecipeWBReadback(
            mode=plan.mode,
            kelvin=plan.kelvin,
            red=plan.red if not self.target.bad_readback else 0,
            blue=plan.blue,
            measured_gains=plan.measured_gains,
            custom_slot=plan.custom_slot,
        )

    def rollback(self):
        self.target.active = self.previous
        self.target.rollback_count += 1


class PlanTests(unittest.TestCase):
    def test_every_supported_mode_builds_and_applies_its_own_plan(self):
        for mode, definition in xt2_wb.MODES.items():
            values = {
                "white_balance": mode,
                "white_balance_red": -9,
                "white_balance_blue": 9,
            }
            if definition["kelvin"]:
                values["white_balance_kelvin"] = 4100
            if definition["measured"]:
                values["white_balance_measured"] = {"gains": [1.02, 1.0, 0.97]}

            target = RecordingTarget()
            readback = application.apply_recipe(recipe(mode, **values), target)
            self.assertEqual(len(target.calls), 1, mode)
            self.assertEqual(target.calls[0].mode, mode)
            self.assertEqual((target.calls[0].red, target.calls[0].blue), (-9, 9))
            self.assertTrue(application.readback_matches(target.calls[0], readback), mode)

    def test_preset_plan_carries_both_recipe_owned_shifts_without_slot(self):
        plan = application.build_plan(recipe(
            "A",
            white_balance="daylight",
            white_balance_red=4,
            white_balance_blue=-5,
        ))
        self.assertEqual(
            plan,
            application.RecipeWBPlan(
                mode="daylight", kelvin=None, red=4, blue=-5, measured_gains=None
            ),
        )
        self.assertIsNone(plan.custom_slot)

    def test_zero_shifts_are_explicit_to_clear_prior_recipe_values(self):
        plan = application.build_plan(recipe("neutral", white_balance="auto"))
        self.assertEqual((plan.red, plan.blue), (0, 0))

    def test_kelvin_value_is_preserved_without_rounding(self):
        plan = application.build_plan(recipe(
            "temperature", white_balance="kelvin", white_balance_kelvin=4100
        ))
        self.assertEqual((plan.mode, plan.kelvin), ("kelvin", 4100))

    def test_non_kelvin_plan_explicitly_clears_prior_temperature(self):
        plan = application.build_plan(recipe(
            "preset", white_balance="shade", white_balance_kelvin=None
        ))
        self.assertIsNone(plan.kelvin)

    def test_measured_recipe_keeps_gains_on_its_plan(self):
        plan = application.build_plan(recipe(
            "measured",
            white_balance="custom",
            white_balance_measured={"gains": [1.02, 1.0, 0.97]},
        ))
        self.assertEqual(plan.measured_gains, (1.02, 1.0, 0.97))
        self.assertIsNone(plan.custom_slot)

    def test_invalid_recipe_fails_before_target_call(self):
        target = RecordingTarget()
        invalid = recipe("bad", white_balance="kelvin")
        with self.assertRaises(application.WBApplicationError):
            application.apply_recipe(invalid, target)
        self.assertEqual(target.calls, [])

    def test_target_receives_one_complete_plan_and_does_not_touch_stock_slots(self):
        target = RecordingTarget()
        slots_before = target.custom_slots
        readback = application.apply_recipe(
            recipe("A", white_balance="auto", white_balance_red=1, white_balance_blue=-1),
            target,
        )
        self.assertEqual(len(target.calls), 1)
        self.assertEqual(target.calls[0], application.build_plan(
            recipe("A", white_balance="auto", white_balance_red=1, white_balance_blue=-1)
        ))
        self.assertEqual(target.custom_slots, slots_before)
        self.assertEqual(readback.red, 1)
        self.assertEqual(readback.blue, -1)

    def test_a_b_a_reapplies_each_recipes_own_values(self):
        target = RecordingTarget()
        recipes = (
            recipe("A", white_balance="auto", white_balance_red=1, white_balance_blue=-1),
            recipe("B", white_balance="auto", white_balance_red=-3, white_balance_blue=2),
            recipe("A", white_balance="auto", white_balance_red=1, white_balance_blue=-1),
        )
        for selected in recipes:
            application.apply_recipe(selected, target)
        self.assertEqual(
            [(plan.mode, plan.red, plan.blue) for plan in target.calls],
            [("auto", 1, -1), ("auto", -3, 2), ("auto", 1, -1)],
        )

    def test_mismatching_effective_readback_is_rejected(self):
        plan = application.build_plan(recipe("A", white_balance="auto", white_balance_red=2))
        wrong = application.RecipeWBReadback(
            mode="auto", kelvin=None, red=0, blue=0, measured_gains=None
        )
        self.assertFalse(application.readback_matches(plan, wrong))

    def test_exact_readback_requires_all_fields(self):
        plan = application.build_plan(recipe(
            "temperature", white_balance="kelvin", white_balance_kelvin=4100,
            white_balance_red=2, white_balance_blue=-3,
        ))
        for wrong in (
            application.RecipeWBReadback("kelvin", 4000, 2, -3, None),
            application.RecipeWBReadback("kelvin", 4100, 1, -3, None),
            application.RecipeWBReadback("kelvin", 4100, 2, 0, None),
            application.RecipeWBReadback("auto", None, 2, -3, None),
        ):
            self.assertFalse(application.readback_matches(plan, wrong))

    def test_boolean_readback_cannot_alias_numeric_recipe_values(self):
        plan = application.build_plan(recipe(
            "A", white_balance="auto", white_balance_red=1, white_balance_blue=0
        ))
        wrong = application.RecipeWBReadback(
            mode="auto", kelvin=None, red=True, blue=0, measured_gains=None
        )
        self.assertFalse(application.readback_matches(plan, wrong))

    def test_stage_does_not_mutate_and_commit_applies_complete_state(self):
        target = RecordingTarget()
        old = application.RecipeWBPlan("daylight", None, 1, -1, None)
        target.active = old
        plan = application.build_plan(recipe("A", white_balance="shade", white_balance_red=0))
        tx = target.stage_recipe_white_balance(plan)
        self.assertEqual(target.active, old)
        tx.commit()
        self.assertEqual(target.active, plan)

    def test_failed_readback_rolls_back_prior_state(self):
        target = RecordingTarget()
        old = application.RecipeWBPlan("daylight", None, 1, -1, None)
        target.active = old
        target.bad_readback = True
        with self.assertRaises(application.WBApplicationError):
            application.apply_recipe(recipe(
                "A", white_balance="shade", white_balance_red=2
            ), target)
        self.assertEqual(target.active, old)
        self.assertEqual(target.rollback_count, 1)

    def test_nested_legacy_registry_recipe_is_normalized(self):
        plan = application.build_plan({
            "name": "legacy",
            "overrides": {
                "white_balance": "fluorescent_2",
                "white_balance_red": -2,
                "white_balance_blue": 3,
            },
        })
        self.assertEqual((plan.mode, plan.red, plan.blue), ("fluorescent_warm", -2, 3))

    def test_explicit_custom_1_without_gains_maps_to_the_one_evidenced_slot(self):
        plan = application.build_plan(recipe("stock custom", white_balance="custom_1"))
        self.assertEqual(plan.mode, "custom")
        self.assertIsNone(plan.measured_gains)
        self.assertEqual(plan.custom_slot, 1)

    def test_other_custom_slot_names_are_rejected_without_mapping(self):
        for mode in ("custom_2", "custom_3"):
            with self.assertRaisesRegex(application.WBApplicationError, "unsupported packaged"):
                application.build_plan(recipe("unsupported slot", white_balance=mode))

    def test_null_top_level_mode_does_not_hide_nested_custom_1(self):
        with self.assertRaisesRegex(application.WBApplicationError, "conflicts with nested"):
            application.build_plan({
                "name": "conflicting mode",
                "white_balance": None,
                "overrides": {"white_balance": "custom_1"},
            })

    def test_generic_custom_without_gains_is_rejected(self):
        with self.assertRaisesRegex(application.WBApplicationError, "generic custom mode needs"):
            application.build_plan(recipe("ambiguous", white_balance="custom"))

    def test_recipe_owned_measured_gains_do_not_target_a_stock_slot(self):
        plan = application.build_plan(recipe(
            "measured", white_balance="custom",
            white_balance_measured={"gains": [1.02, 1.0, 0.98]},
        ))
        self.assertEqual(plan.measured_gains, (1.02, 1.0, 0.98))
        self.assertIsNone(plan.custom_slot)

    def test_omitted_wb_is_a_noop_and_does_not_default_to_auto(self):
        target = RecordingTarget()
        before = application.RecipeWBPlan("daylight", None, 2, -3, None)
        target.active = before
        self.assertIsNone(application.apply_recipe({"name": "omit WB"}, target))
        self.assertEqual(target.active, before)
        self.assertEqual(target.calls, [])

    def test_measured_recipe_with_legacy_two_channel_gains_is_rejected(self):
        with self.assertRaisesRegex(application.WBApplicationError, "R, G, and B"):
            application.build_plan({
                "name": "legacy measured",
                "white_balance": "custom",
                "gains": {"r": 1.02, "b": 0.98},
            })


if __name__ == "__main__":
    unittest.main()
