"""Arcana set bonuses (0.2.552): two and four cards of one set give its bonuses. The damage ones count: Primal Vigor's
PvE Attack and Punishing Overture's PvE Attack and Boss Damage Boost, at 70 % HP or more, which the model takes as all
of a boss fight. Whether a 4-piece bonus adds to the 2-piece one is open (``arcana_sets.TIERS_ADD``, False: it
replaces it)."""
import copy

import pytest

from aion2calc.model import arcana_sets as S

VIGOR4 = ["Chalice of Vigor", "Parchment of Vigor", "Compass of Vigor", "Mirror of Vigor", "Bell of Magic",
          "Scales of Punishment"]


def test_a_cards_set_is_the_word_after_of():
    assert [S.set_of(n) for n in ("Chalice of Vigor", "Scales of Indomitability", "Bell of Magic", "Book", None)] == [
        "Vigor", "Indomitability", "Magic", None, None]


def test_the_damage_bonuses_of_the_sets_worn():
    assert S.bonuses(VIGOR4) == ({"pve_atk": 150.0}, ["Primal Vigor (4): PvE Attack +150"])
    assert S.bonuses(VIGOR4[:2])[0] == {"pve_atk": 60.0}
    assert S.bonuses(VIGOR4[:1]) == ({}, [])
    punish = ["Chalice of Punishment", "Bell of Punishment", "Compass of Punishment", "Scales of Punishment"]
    assert S.bonuses(punish) == ({"pve_atk": 100.0, "amp_boss": 0.05},
                                 ["Punishing Overture (4): PvE Attack +100, Boss Damage Boost +5%"])
    assert S.bonuses(punish[:2]) == ({}, [])                                   # +5 % PvE Damage Tolerance only
    assert S.bonuses(["Chalice of Magic"] * 4 + ["Mirror of Protection"] * 2) == ({}, [])
    assert S.component(VIGOR4[:1]) is None


def test_the_4_piece_bonus_adds_to_the_2_piece_one_when_that_reading_is_chosen(monkeypatch):
    monkeypatch.setattr(S, "TIERS_ADD", True)
    assert S.bonuses(VIGOR4) == ({"pve_atk": 210.0}, ["Primal Vigor (2): PvE Attack +60",
                                                      "Primal Vigor (4): PvE Attack +150"])


def _sorcerer_with(names):
    from test_app import _profile
    ch = _profile()
    rows = ch["equipment"]["equipmentList"]
    rows[:] = [r for r in rows if not r["slotPosName"].startswith("Arcana")]
    for i, name in enumerate(names):
        pos = 41 + i
        rows.append({"slotPos": pos, "slotPosName": f"Arcana{i + 1}", "id": 100 + i, "name": name, "grade": "Unique",
                     "enchantLevel": 0})
        ch["items"][str(pos)] = {"mainStats": [{"id": "Time", "value": "20"}]}
    return ch


def test_an_imported_characters_sets_count_in_its_loadout():
    from aion2calc.model.character import loadout_stats
    from aion2calc.sources.character import from_profile
    with_sets = from_profile(_sorcerer_with(VIGOR4))
    comp = next(c for c in with_sets.loadout["components"] if c["slot"] == S.COMPONENT)
    assert comp["stats"] == {"pve_atk": 150.0} and comp["item"] == "Primal Vigor (4): PvE Attack +150"
    without = from_profile(_sorcerer_with(["Chalice of Vigor", "Bell of Magic"]))
    assert not any(c["slot"] == S.COMPONENT for c in without.loadout["components"])
    assert loadout_stats(with_sets.loadout).pve_atk - loadout_stats(without.loadout).pve_atk == pytest.approx(150.0)


def test_the_planner_rebuilds_the_sets_as_cards_change_and_the_advice_weighs_them(home):
    from aion2calc.plan import inventory
    from aion2calc.plan.arcana import set_value
    from aion2calc.plan.context import PlanContext
    from aion2calc.sources.character import from_profile
    imp = from_profile(_sorcerer_with(VIGOR4))
    inv = inventory.from_character(imp, keep={"class": "sorcerer", "items": []})
    ctx = PlanContext.from_character(imp, inv, evaluation={"class": "sorcerer", "build": {}, "weights": []})
    chalice = ctx.equipped["Arcana Chalice"]
    magic = dict(copy.deepcopy(chalice), name="Chalice of Magic", id="other")
    lo = ctx.assemble({"Arcana Chalice": magic})
    assert next(c for c in lo["components"] if c["slot"] == S.COMPONENT)["stats"] == {"pve_atk": 60.0}
    assert set_value(ctx, "Arcana Chalice", "Chalice of Vigor") == pytest.approx(0.0)
    assert set_value(ctx, "Arcana Chalice", "Chalice of Magic") < 0                # Primal Vigor falls to 2 pieces
    assert set_value(ctx, "Arcana Bell", "Bell of Vigor") == pytest.approx(0.0)      # a fifth adds nothing


@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path))
    return tmp_path
