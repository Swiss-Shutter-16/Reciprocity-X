"""Cross-feature X-T2 state contracts; these are offline models, not camera runs."""

from copy import deepcopy

from tools import xt2_action_mode as action
from tools import xt2_rawjpeg_arm as rawjpeg
from tools import xt2_wb as wb


def _recipe(name, red, blue):
    return {'name': name, 'film_simulation': 'Provia',
            'white_balance': 'auto', 'white_balance_red': red,
            'white_balance_blue': blue}


def _state(recipes):
    state = {**action.default_state(), **rawjpeg.default_state()}
    state['film_recipe'] = 'A'
    state['recipe_wb'] = wb.switch_active(recipes, 'A')
    return state


def test_wb_switch_during_action_and_rawjpeg_arm_preserves_each_feature():
    recipes = {'A': _recipe('A', 2, -1), 'B': _recipe('B', -3, 4)}
    original_recipes = deepcopy(recipes)
    original = _state(recipes)
    state = rawjpeg.arm(action.toggle(original), 3)
    assert action.is_action_mode(state)
    assert rawjpeg.remaining(state) == 3
    assert state['face_detection'] is True
    assert action.readout(state) == 'A · auto · ACTION'
    assert 'ACTION' in action.readout(state, wb_text=wb.format_wb(state['recipe_wb']))

    state['film_recipe'] = 'B'
    state['recipe_wb'] = wb.switch_active(recipes, 'B')
    assert (state['recipe_wb']['red'], state['recipe_wb']['blue']) == (-3, 4)
    assert 'R-3 B+4' in action.readout(state, wb_text=wb.format_wb(state['recipe_wb']))
    state = rawjpeg.on_capture(state, success=False)
    state = rawjpeg.on_capture(rawjpeg.on_capture(state))
    assert rawjpeg.remaining(state) == 1

    state = action.toggle(state)
    assert not action.is_action_mode(state)
    assert all(state[field] == original[field] for field in action.MENU_FIELDS)
    assert all(state[field] == original[field] for field in action.PHYSICAL_FIELDS)
    assert state['film_recipe'] == 'B'
    assert state['recipe_wb'] == wb.switch_active(recipes, 'B')
    assert rawjpeg.remaining(state) == 1
    assert 'ACTION' not in action.readout(state, wb_text=wb.format_wb(state['recipe_wb']))

    state = rawjpeg.on_capture(state)
    assert not rawjpeg.is_armed(state)
    assert state['image_quality'] == original['image_quality'] == 'FINE'
    assert state['film_recipe'] == 'B'
    assert state['recipe_wb'] == wb.switch_active(recipes, 'B')
    state['film_recipe'] = 'A'
    state['recipe_wb'] = wb.switch_active(recipes, 'A')
    assert state['recipe_wb'] == original['recipe_wb']
    assert recipes == original_recipes


def test_cancel_and_action_restore_commute_for_disjoint_state():
    recipes = {'A': _recipe('A', 2, -1)}
    original = _state(recipes)
    original['image_quality'] = 'NORMAL'
    entered = action.toggle(rawjpeg.arm(original, 1))
    cancel_then_exit = action.toggle(rawjpeg.cancel(entered))
    exit_then_cancel = rawjpeg.cancel(action.toggle(entered))
    assert cancel_then_exit == exit_then_cancel == original
