"""Tests for tools.xt2_wb_registry (offline WB capacity / registry model)."""

import unittest
import copy

from tools import xt2_wb_registry as reg


def _r(name, wb, red=0, blue=0, kelvin=None, **extra):
    d = {"name": name, "white_balance": wb,
         "white_balance_red": red, "white_balance_blue": blue}
    if kelvin is not None:
        d["wb_kelvin"] = kelvin
    d.update(extra)
    return d


class EntryNormalisation(unittest.TestCase):
    def test_conflicting_canonical_fields_cannot_disappear_during_assignment(self):
        measured = {"white_balance_measured": {"gains": [1, 1, 2]}}
        temperature = {"white_balance_kelvin": 5500}
        for mode, extra, conflict in (
            ("auto", {}, temperature),
            ("daylight", {}, measured),
            ("custom", measured, temperature),
            ("measured", {}, temperature),
            ("kelvin", temperature, measured),
            (None, {}, measured),
        ):
            base = {"white_balance": mode, **extra}
            recipe = {**base, **conflict}
            for candidate in (recipe, {"overrides": recipe}, {**base, "overrides": conflict}):
                with self.subTest(recipe=candidate):
                    field = next(iter(conflict))
                    with self.assertRaisesRegex(ValueError, field):
                        reg.recipe_wb_entry(candidate)
                    for reader in (reg.assign_registry, reg.library_capacity):
                        with self.assertRaisesRegex(ValueError, field):
                            reader([_r("good", "auto"), candidate])

    def test_implicit_temperature_and_pending_measurements_remain_distinct(self):
        rows = reg.assign_registry([
            {"wb_kelvin": 4500}, {"white_balance_kelvin": 4500},
            {"white_balance": "MEASURED", "white_balance_kelvin": None},
            {"white_balance": "custom", "white_balance_measured": None},
        ])
        self.assertEqual([row["entry"]["key"] for row in rows[:2]], [4500, 4500])
        self.assertEqual([row["slot"] for row in rows], [None, None, 0, 1])

    def test_invalid_kelvin_and_unknown_presets_rejected_before_hashing(self):
        bad = [_r("k", "kelvin", kelvin=k)
               for k in (None, [], {}, 5000.0, "5000", False, 2499, 10001)]
        bad.append(_r("p", "unknown"))
        for recipe in bad:
            with self.subTest(recipe=recipe):
                with self.assertRaises(ValueError):
                    reg.library_capacity([recipe])
                with self.assertRaises(ValueError):
                    reg.assign_registry([{"overrides": recipe}])

    def test_legacy_measured_malformed_captures_never_share_slots(self):
        good = _r("valid", "custom", gains={"r": 1, "b": 1})
        for gains in ([], {}, {"r": 1}, {"r": 1, "b": 1, "other": 1},
                      *({"r": v, "b": 1} for v in
                        (True, [], "1", 0, -1, float("nan"), float("inf")))):
            for field in ("gains", "wb_gains"):
                bad = _r("bad", "custom", **{field: gains})
                with self.subTest(gains=gains, field=field):
                    with self.assertRaisesRegex(ValueError, "gains"):
                        reg.assign_registry([good, bad])
                    with self.assertRaisesRegex(ValueError, "gains"):
                        reg.library_capacity([good, bad])

    def test_valid_legacy_pairs_stay_distinct_from_full_triples(self):
        pair = {"r": 1, "b": 1.1}
        rows = reg.assign_registry([_r("a", "custom", gains=pair),
                                    _r("b", "custom", wb_gains=pair),
                                    _r("c", "custom", gains={**pair, "g": 1}),
                                    _r("d", "custom")])
        self.assertEqual([row["slot"] for row in rows], [0, 0, 1, 2])
        pair["r"] = 2
        self.assertEqual(rows[0]["entry"]["gains"]["r"], 1)

    def test_invalid_shifts_cannot_change_recipe_identity_by_coercion(self):
        for axis in ('white_balance_red', 'white_balance_blue'):
            for value in (1.5, True, False, '', '2', float('inf'), -10, 10):
                recipe = {'white_balance': 'auto', axis: value}
                for field in (recipe, {'overrides': recipe}):
                    for reader in (reg.recipe_wb_entry, lambda r: reg.library_capacity([r]),
                                   lambda r: reg.assign_registry([r])):
                        with self.subTest(axis=axis, value=value, reader=reader):
                            with self.assertRaisesRegex(ValueError, axis):
                                reader(field)

    def test_direct_entry_validator_rejects_boolean_shifts(self):
        entry = {'kind': 'preset', 'key': 'auto', 'red': False, 'blue': True}
        self.assertEqual(len(reg.validate_entry(entry)), 2)

    def test_canonical_kelvin_takes_precedence_over_legacy(self):
        recipe = {"white_balance": "kelvin", "white_balance_kelvin": 5000,
                  "wb_kelvin": 4000}
        self.assertEqual(reg.recipe_wb_entry(recipe)["key"], 5000)

    def test_canonical_measured_references_share_only_matching_gains(self):
        recipes = [
            {"white_balance": "custom", "white_balance_measured": {"gains": gains},
             "white_balance_red": shift}
            for gains, shift in [([1, 1, 1.2], 1), ([1, 1, 1.2], -2),
                                 ([1.3, 1, 1.2], 1)]
        ]
        before = copy.deepcopy(recipes)
        self.assertEqual(reg.library_capacity(recipes)["measured_references"], 2)
        self.assertEqual([r["slot"] for r in reg.assign_registry(recipes)], [0, 0, 1])
        self.assertEqual(recipes, before)

    def test_nested_canonical_fields_and_fluorescent_presets(self):
        entry = reg.recipe_wb_entry({"overrides": {
            "white_balance": "kelvin", "white_balance_kelvin": 4200}})
        self.assertEqual(entry["key"], 4200)
        for mode in ("fluorescent_daylight", "fluorescent_warm", "fluorescent_cool"):
            self.assertEqual(reg.validate_entry(reg.recipe_wb_entry({"white_balance": mode})), [])

    def test_malformed_canonical_measurement_does_not_fall_back(self):
        for gains in ([1, 0, 1], [1, float('nan'), 1], [1, 1]):
            with self.assertRaises(ValueError):
                reg.recipe_wb_entry({"white_balance": "custom",
                                    "white_balance_measured": {"gains": gains},
                                    "gains": {"r": 1, "g": 1, "b": 1}})

    def test_preset_entry_needs_no_slot(self):
        e = reg.recipe_wb_entry(_r("a", "daylight", 2, -4))
        self.assertEqual(e["kind"], "preset")
        self.assertEqual(e["key"], "daylight")
        self.assertEqual((e["red"], e["blue"]), (2, -4))
        self.assertFalse(e["needs_slot"])

    def test_kelvin_entry_from_mode(self):
        e = reg.recipe_wb_entry(_r("k", "kelvin", 0, 0, kelvin=4000))
        self.assertEqual(e["kind"], "kelvin")
        self.assertEqual(e["key"], 4000)
        self.assertFalse(e["needs_slot"])

    def test_measured_entry_needs_slot(self):
        e = reg.recipe_wb_entry(_r("m", "custom", 1, 1))
        self.assertEqual(e["kind"], "measured")
        self.assertTrue(e["needs_slot"])

    def test_missing_mode_defaults_to_auto(self):
        e = reg.recipe_wb_entry({"name": "x"})
        self.assertEqual(e["kind"], "preset")
        self.assertEqual(e["key"], "auto")

    def test_reads_from_overrides_block(self):
        e = reg.recipe_wb_entry({"name": "o", "overrides": {
            "white_balance": "shade", "white_balance_red": 3, "white_balance_blue": -1}})
        self.assertEqual(e["key"], "shade")
        self.assertEqual((e["red"], e["blue"]), (3, -1))


class DuplicatePresetsDistinctShifts(unittest.TestCase):
    """The core owner ask: many recipes, same preset, different shifts, no slot."""

    def test_many_auto_recipes_each_keep_own_shift_without_slots(self):
        recipes = [_r(f"auto{i}", "auto", red=i, blue=-i) for i in range(-9, 10)]
        cap = reg.library_capacity(recipes)
        self.assertEqual(cap["recipes"], 19)
        # all distinct shifts preserved as distinct entries
        self.assertEqual(cap["distinct_wb_entries"], 19)
        # none need a physical slot
        self.assertEqual(cap["measured_references"], 0)
        self.assertTrue(cap["fits_stock_slots"])

    def test_assign_registry_gives_no_slot_to_presets(self):
        recipes = [_r("a", "auto", 1, 1), _r("b", "auto", 2, 2),
                   _r("c", "daylight", 0, 0)]
        rows = reg.assign_registry(recipes)
        self.assertTrue(all(row["slot"] is None for row in rows))
        self.assertEqual(len({(row["entry"]["key"], row["entry"]["red"],
                               row["entry"]["blue"]) for row in rows}), 3)


class MeasuredSlotContention(unittest.TestCase):
    def test_distinct_measured_gains_take_distinct_slots(self):
        recipes = [
            _r("m1", "custom", gains={"r": 1.0, "b": 1.2}),
            _r("m2", "custom", gains={"r": 1.1, "b": 1.3}),
            _r("m3", "custom", gains={"r": 1.0, "b": 1.2}),  # same as m1
        ]
        rows = reg.assign_registry(recipes)
        slots = [row["slot"] for row in rows]
        self.assertEqual(slots[0], slots[2])  # identical gains share a slot
        self.assertNotEqual(slots[0], slots[1])
        cap = reg.library_capacity(recipes)
        self.assertEqual(cap["measured_references"], 2)

    def test_more_than_three_measured_overflows_stock(self):
        recipes = [_r(f"m{i}", "custom", gains={"r": 1.0 + i * 0.1, "b": 1.0})
                   for i in range(5)]
        cap = reg.library_capacity(recipes)
        self.assertEqual(cap["measured_references"], 5)
        self.assertFalse(cap["fits_stock_slots"])
        self.assertEqual(cap["slots_over_stock"], 2)

    def test_shift_on_measured_does_not_fork_slot(self):
        recipes = [
            _r("m1", "custom", red=1, blue=2, gains={"r": 1.0, "b": 1.2}),
            _r("m2", "custom", red=-3, blue=4, gains={"r": 1.0, "b": 1.2}),
        ]
        cap = reg.library_capacity(recipes)
        self.assertEqual(cap["measured_references"], 1)

    def test_unresolved_measured_refs_each_take_own_slot(self):
        # No captured gains: cannot be proven equal, so each is its own slot.
        recipes = [_r(f"m{i}", "custom") for i in range(4)]
        cap = reg.library_capacity(recipes)
        self.assertEqual(cap["measured_references"], 4)
        self.assertFalse(cap["fits_stock_slots"])
        self.assertEqual(cap["slots_over_stock"], 1)
        rows = reg.assign_registry(recipes)
        self.assertEqual(len({row["slot"] for row in rows}), 4)

    def test_same_shift_different_gains_counted_separately(self):
        recipes = [
            _r("m1", "custom", red=1, blue=1, gains={"r": 1.0, "b": 1.2}),
            _r("m2", "custom", red=1, blue=1, gains={"r": 1.5, "b": 1.1}),
        ]
        cap = reg.library_capacity(recipes)
        self.assertEqual(cap["measured_references"], 2)
        self.assertEqual(cap["distinct_wb_entries"], 2)

    def test_identical_gains_and_shift_deduplicate(self):
        recipes = [
            _r("m1", "custom", red=2, blue=-1, gains={"r": 1.0, "b": 1.2}),
            _r("m2", "custom", red=2, blue=-1, gains={"r": 1.0, "b": 1.2}),
        ]
        cap = reg.library_capacity(recipes)
        self.assertEqual(cap["measured_references"], 1)
        self.assertEqual(cap["distinct_wb_entries"], 1)


class Validation(unittest.TestCase):
    def test_shift_out_of_range_rejected(self):
        self.assertTrue(reg.validate_entry(
            {"kind": "preset", "key": "auto", "red": 10, "blue": 0}))

    def test_kelvin_out_of_range_rejected(self):
        self.assertTrue(reg.validate_entry(
            {"kind": "kelvin", "key": 99999, "red": 0, "blue": 0}))

    def test_unknown_preset_rejected(self):
        self.assertTrue(reg.validate_entry(
            {"kind": "preset", "key": "nope", "red": 0, "blue": 0}))

    def test_valid_entry_passes(self):
        self.assertEqual(reg.validate_entry(
            {"kind": "kelvin", "key": 5500, "red": -1, "blue": 2}), [])


class Describe(unittest.TestCase):
    def test_describe_reports_fit(self):
        recipes = [_r("a", "auto", 1, 1), _r("b", "daylight", 2, -4)]
        text = reg.describe(recipes)
        self.assertIn("2 recipes", text)
        self.assertIn("fits the 3 stock", text)


if __name__ == "__main__":
    unittest.main()
