"""The 25 November 2026 patch on the class data the launch sync writes (0.2.515).

The patch was applied to the shipped class data in 0.2.510, but the launch sync writes metabot.gg's copy of each class
into the user's data folder, every reader prefers it, and on 28 November metabot.gg still showed the client from
before the patch: four stigma slots (Stigma slot levels 22, 27, 32 and 37), Bow of Blessing's 2 min cooldown, Element
Unification's Critical Damage a stack of five (1.1 % at level 1) and the old option texts. So wherever the sync had
run, a character looked up on My Character kept four of its five equipped stigmas, and the optimizer searched four.
``kit.game_patches`` now makes the patch's changes to the data however it was read.
"""
import copy
import json
from pathlib import Path

import pytest

from aion2calc.kit import game_patches
from aion2calc.kit.base import ClassData, clear_caches

ROOT = Path(__file__).resolve().parents[1]
CLASSES = ("assassin", "chanter", "cleric", "gladiator", "ranger", "sorcerer", "spiritmaster", "templar")


def _shipped(cls: str) -> dict:
    return json.loads((ROOT / "aion2calc" / "data" / "global" / "classes" / f"{cls}.json").read_text(encoding="utf-8"))


def _skill(raw: dict, sid: int) -> dict:
    return next(s for s in raw["skills"] if s["id"] == sid)


def _spec(skill: dict, text: str) -> dict:
    return next(s for s in skill["specs"] if s["text"] == text)


def _as_metabot_showed(raw: dict) -> dict:
    """The shipped data as metabot.gg showed it on 28 November 2026: the client before the patch."""
    raw = copy.deepcopy(raw)
    raw["stigma_slot_levels"] = [22, 27, 32, 37]
    for row in raw["budget"]:
        if row["level"] >= 45:
            row["slots"] = 4
    cls = raw["class"]
    if cls == "ranger":
        _spec(_skill(raw, 14090000), "+10% Perfect Chance for the duration")["text"] = "+5% Perfect Chance for the duration"
        bow = _skill(raw, 14220000)
        bow["cd"] = [120] * len(bow["cd"])
    if cls == "chanter":
        _spec(_skill(raw, 18040000), "Lands as Multi-Hit")["text"] = "Ignores Block and Evasion and lands as Multi-Hit"
        _spec(_skill(raw, 18290000), "Lands as a Critical Hit")["text"] = "Ignores Block and Evasion and lands as a Critical Hit"
    if cls == "spiritmaster":
        _spec(_skill(raw, 16010000), "+10% Attack on landing [Earth Tremor]")["text"] = (
            "+2% Attack on landing [Earth Tremor] (Up to 5 stacks)")
        unification = _skill(raw, 16780000)
        unification["vals"] = [[round(row[0] / 5, 4), *row[1:]] for row in unification["vals"]]
        unification["tip"] = unification["tip"].replace("Spirit skill attack.", "Spirit skill attack. Stacks up to 5 times.")
    return raw


@pytest.mark.parametrize("cls", sorted(game_patches.BEFORE_SEASON_2))
def test_metabots_copy_takes_the_patch_the_shipped_copy_holds(cls):
    """Each class whose shipped copy is from before Season 2; a class on Season 2's data keeps only the fifth slot."""
    shipped = _shipped(cls)
    before = _as_metabot_showed(shipped)
    assert before != shipped
    assert game_patches.apply(before) == shipped
    assert game_patches.apply(copy.deepcopy(shipped)) == shipped           # the shipped copy holds it already


def test_the_patch_is_the_values_metabot_showed_before_it():
    ranger, spiritmaster = _as_metabot_showed(_shipped("ranger")), _as_metabot_showed(_shipped("spiritmaster"))
    assert _skill(ranger, 14220000)["cd"][0] == 120 and _skill(spiritmaster, 16780000)["vals"][0][0] == 1.1
    game_patches.apply(ranger)
    game_patches.apply(spiritmaster)
    assert set(_skill(ranger, 14220000)["cd"]) == {90}                    # Bow of Blessing: 1 min 30 s
    assert [row[0] for row in _skill(spiritmaster, 16780000)["vals"][:3]] == [5.5, 6, 6.5]
    assert "Stacks up to 5 times" not in _skill(spiritmaster, 16780000)["tip"]


def test_a_source_that_has_caught_up_is_left_as_it_is():
    """Each change is made only where the data still holds the value from before the patch."""
    caught_up = _as_metabot_showed(_shipped("ranger"))
    caught_up["stigma_slot_levels"] = [22, 27, 32, 37, 40]                  # a fifth slot at another level
    for row in caught_up["budget"]:
        row["slots"] = sum(1 for level in caught_up["stigma_slot_levels"] if level <= row["level"])
    bow = _skill(caught_up, 14220000)
    bow["cd"] = [100] * len(bow["cd"])
    expected = copy.deepcopy(caught_up)
    _spec(_skill(expected, 14090000), "+5% Perfect Chance for the duration")["text"] = "+10% Perfect Chance for the duration"
    assert game_patches.apply(caught_up) == expected


@pytest.fixture()
def synced(tmp_path, monkeypatch):
    """A user data folder whose launch sync wrote metabot.gg's copy of the classes, as on 28 November 2026."""
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path / "home"))
    from aion2calc.paths import write_user_json
    for cls in ("sorcerer", "ranger", "spiritmaster"):
        write_user_json(_as_metabot_showed(_shipped(cls)), "global", "classes", f"{cls}.json")
    clear_caches()
    yield
    clear_caches()


def test_a_looked_up_character_keeps_its_fifth_stigma_and_the_optimizer_searches_every_slot(synced):
    import test_app
    from aion2calc.opt.pipeline import Optimizer
    from aion2calc.scenarios import SCENARIOS
    from aion2calc.sources.character import from_profile
    cd = ClassData("sorcerer")
    assert cd.raw["source"] and cd.budget(45)["slots"] == 6 and cd.raw["stigma_slot_levels"][-1] == 45
    profile = test_app._profile()
    stigmas = [s["name"] for s in cd.skills.values() if s["kind"] == "stigma"][:6]
    profile["skill"]["skillList"] = [s for s in profile["skill"]["skillList"] if s["category"] != "Dp"] + [
        {"id": cd.by_name[name]["id"], "name": name, "category": "Dp", "skillLevel": level, "equip": 1 if i < 5 else 0}
        for i, (name, level) in enumerate(zip(stigmas, (10, 8, 6, 4, 2, 5)))]
    imp = from_profile(profile)
    assert sorted(imp.build.stigmas.values()) == [2, 4, 6, 8, 10]               # all five equipped, not the top four
    assert len(imp.systems["stigmas"]) == 5
    opt = Optimizer("sorcerer", SCENARIOS["boss"](None), verbose=False, level=45)
    assert opt.slots == 6 and opt.stigma_slots == 6                          # a sixth since the 23 December patch


def test_the_synced_copy_keeps_the_patchs_skills(synced):
    assert set(ClassData("ranger").skills[14220000]["cd"]) == {90}
    assert ClassData("spiritmaster").vals(16780000, 1)[0] == 5.5                # one stack, five times a stack's before


@pytest.mark.parametrize("cls", sorted(set(CLASSES) - game_patches.BEFORE_SEASON_2))
def test_a_class_on_season_2s_data_still_takes_the_fifth_stigma_slot(cls):
    """Season 2's data keeps the four slot levels from before the 25 November patch; the patch layer adds the fifth
    (and the 23 December patch's sixth), and none of the November patch's skill changes, which Season 2 replaced,
    applies (0.2.518). The December patch's do (tests/test_patch_2026_12_23.py)."""
    shipped = _shipped(cls)
    assert shipped["season"] == 2 and shipped["stigma_slot_levels"] == [22, 27, 32, 37]
    patched = game_patches.apply(copy.deepcopy(shipped))
    assert patched["stigma_slot_levels"] == [22, 27, 32, 37, 45, 45]
    december = {sid for c, sid in [*game_patches.DECEMBER_23_PVE, ("chanter", 18160000)] if c == cls}
    assert {s["id"] for s, old in zip(patched["skills"], shipped["skills"]) if s != old} == december
