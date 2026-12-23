"""A looked-up character whose profile marks no stigma as equipped (0.2.561).

A Brawler's official profile seen on 22 December 2026 had five levelled stigmas and none marked ``equip``; the import
kept no stigma, and the optimizer, which budgets a character's stigma points from what its profile shows spent,
skipped the stigma search. Profiles of every class normally mark theirs (checked the same day)."""
from types import SimpleNamespace

from aion2calc import charopt
from aion2calc.kit.base import ClassData
from aion2calc.sources.character import from_profile

LEVELLED = [(19290000, 10), (19350000, 10), (19460000, 10), (19300000, 10), (19310000, 9), (19280000, 3), (19320000, 1)]


def _profile(rows, cls="Brawler", level=45):
    return {"profile": {"className": cls, "characterLevel": level, "characterName": "Testbrawler", "serverName": "Test"},
            "skill": {"skillList": [{"id": i, "name": "", "category": "Dp", "skillLevel": lv, "equip": eq}
                                    for i, lv, eq in rows]}}


def test_unmarked_levelled_stigmas_are_taken_as_the_ones_in_use(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path))
    imp = from_profile(_profile([(i, lv, 0) for i, lv in LEVELLED] + [(19330000, 0, 0)]))
    assert imp.build.stigmas == {19290000: 10, 19350000: 10, 19460000: 10, 19300000: 10, 19310000: 9,
                                 19280000: 3}                             # six slots since the 23 December patch
    assert "the profile marks no stigma as equipped: the 6 highest-levelled are taken as the ones in use" in imp.warnings
    assert [s["level"] for s in imp.systems["stigmas"]] == [10, 10, 10, 10, 9, 3]


def test_marked_stigmas_are_read_as_before(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path))
    rows = [(i, lv, 1 if i in (19290000, 19280000) else 0) for i, lv in LEVELLED]
    imp = from_profile(_profile(rows))
    assert imp.build.stigmas == {19290000: 10, 19280000: 3}                # only the marked ones
    assert not any("marks no stigma" in w for w in imp.warnings)
    none = from_profile(_profile([(19280000, 0, 0)]))
    assert none.build.stigmas == {} and not any("marks no stigma" in w for w in none.warnings)


def test_a_profile_with_no_stigma_spent_has_its_levels_stigma_points(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path))
    imp = from_profile(_profile([(19280000, 0, 0)]))
    level_points = ClassData("brawler").budget(45)["stigma"]
    assert charopt.spent_of(imp)["stigma"] == 0 and charopt.budgets_of(imp)["stigma"] == level_points > 0
    rows = {r["resource"]: r for r in charopt.progression_of(imp, charopt.budgets_of(imp))["resources"]}
    assert rows["stigma"]["source"] == "Level-based example / observed minimum"
    spent = SimpleNamespace(cls="sorcerer", key="k", build=SimpleNamespace(sp_spent=lambda: 90, stigma_spent=lambda: 10,
                                                                           daevanion=set(), level=45))
    assert charopt.budgets_of(spent)["stigma"] == 10                       # a profile's own spend is kept as before
