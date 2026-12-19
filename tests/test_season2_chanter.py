"""The Chanter on Season 2 (the 16 December 2026 update, 0.2.518): the first class whose kit reads Season 2's values.

The bundled class data is metabot.gg's copy of 18 December, stamped ``"season": 2``, the launch sync writes the class
page again (the class left ``game_patches.BEFORE_SEASON_2``), and the class loader reads the bundled copy in place of a
copy the sync wrote before (no stamp), whose values are laid out as the kit no longer reads them. The kit follows the
patch notes: Tempest's Call in Sprint Mantra's place, Dark Crush's option "+200 skill Critical Hit" where it was a
certain Critical Hit, the Dark Crush windows from the tooltips, Undefeated Mantra's options and Assault Shock.
"""
import json

import pytest

from aion2calc.kit import chanter, game_patches
from aion2calc.kit.base import ClassData, clear_caches
from aion2calc.kit.common import stigma_spec_stats
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build

TEMPEST, UNDEFEATED, ASSAULT_SHOCK = 18160000, 18190000, 18700000
IMPACTFUL_CRUSH, SPINNING_STRIKE, MARCHUTAN = 18060000, 18290000, 18330000
SHIPPED = PKG_DATA / "global" / "classes" / "chanter.json"


class _Sim:
    """What a kit's cast does: its hits with their tags and stat changes, and the buffs it puts up."""

    def __init__(self):
        self.t, self.hits, self.buffs, self.lasts, self.kit_state = 0.0, [], {}, {}, {}

    def hit(self, source, flat, coef, **kwargs):
        if not source.endswith("(woven)"):
            self.hits.append((source, tuple(kwargs.get("tags") or ()), kwargs.get("mods")))

    def buff(self, name, duration, stats=None, t=None):
        self.buffs[name], self.lasts[name] = dict(stats or {}), duration

    def proc(self, key, chance, icd, t):
        return True

    def reduce_cd(self, group, seconds):
        pass

    def gain_mp(self, amount):
        pass


def _kit(specs=None, stigmas=None):
    """A level-45 Chanter with the named skills at level 16 (every specialization open) and the named stigmas."""
    cd = ClassData("chanter")
    build = typical_build("chanter")
    for name, chosen in (specs or {}).items():
        sid = cd.by_name[name]["id"]
        build.sp[sid], build.bonus[sid] = 10, 6
        build.specs[sid] = tuple(sid + 10 * n for n in chosen)
    for name, level in (stigmas or {}).items():
        build.stigmas[cd.by_name[name]["id"]] = level
    return cd, prepare(build, SCENARIOS["boss"]("chanter_l45_global_median"))[2]


def test_the_bundled_class_data_is_season_2s():
    raw = json.loads(SHIPPED.read_text(encoding="utf-8"))
    assert raw["season"] == 2 and "chanter" not in game_patches.BEFORE_SEASON_2
    cd = ClassData("chanter")
    assert cd.skills[TEMPEST]["name"] == "Tempest's Call" and set(cd.skills[TEMPEST]["cd"]) == {45}
    assert cd.vals(SPINNING_STRIKE, 1)[0] == [2840, 847.15]          # +21 %: "PvE damage increased by approximately 20%"
    assert cd.vals(UNDEFEATED, 1)[0] == 5.5                           # 10.5 % before
    assert cd.budget(45)["slots"] == 5                                 # the patch layer still opens the fifth slot


@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path / "home"))
    clear_caches()
    yield tmp_path / "home"
    clear_caches()


def test_a_copy_from_before_season_2_in_the_data_folder_is_not_read(home):
    """The launch sync wrote metabot.gg's copy of the class page until 12 November: Sprint Mantra, and values laid out
    as before. A kit on Season 2's values reads the bundled copy instead, and a stamped copy the sync writes now."""
    from aion2calc.paths import write_user_json
    shipped = json.loads(SHIPPED.read_text(encoding="utf-8"))
    old = dict(shipped, season=None, skills=[dict(s, name="Sprint Mantra") if s["id"] == TEMPEST else s
                                             for s in shipped["skills"]])
    old.pop("season")
    write_user_json(old, "global", "classes", "chanter.json")
    assert ClassData("chanter").skills[TEMPEST]["name"] == "Tempest's Call"
    clear_caches()
    write_user_json(dict(old, season=2), "global", "classes", "chanter.json")
    assert ClassData("chanter").skills[TEMPEST]["name"] == "Sprint Mantra"   # the folder's copy, once it is stamped
    clear_caches()
    held = json.loads((PKG_DATA / "global" / "classes" / "ranger.json").read_text(encoding="utf-8"))
    write_user_json(dict(held, source="the data folder's copy"), "global", "classes", "ranger.json")
    assert ClassData("ranger").raw["source"] == "the data folder's copy"   # a class held back reads it as before


def test_the_dark_crush_windows_come_from_the_tooltips():
    """Season 2 writes the windows in the tooltips, where they were values: Marchutan's Wrath opened none from then."""
    cd = ClassData("chanter")
    assert chanter._dark_crush_window(cd, IMPACTFUL_CRUSH, 16, 4) == 2.0
    assert chanter._dark_crush_window(cd, SPINNING_STRIKE, 16, 4) == 2.0
    assert chanter._dark_crush_window(cd, MARCHUTAN, 20, 2) == 3.0
    _cd, kit = _kit(stigmas={"Marchutan's Wrath": 20})
    sim = _Sim()
    kit.actions["marchutan"].on_cast(sim, kit.actions["marchutan"])
    assert sim.lasts["dark_crush"] == 3.0


def test_dark_crushs_option_is_200_critical_hit_not_a_certain_one():
    _cd, kit = _kit({"Dark Crush": (3, 4)})
    sim = _Sim()
    kit.actions["dark_crush"].on_cast(sim, kit.actions["dark_crush"])
    assert sim.hits == [("Dark Crush", (), {"crit": 200.0}), ("Piercing Strike", (), {"crit": 200.0})]


def test_tempests_call_raises_attack_with_its_options():
    cd, kit = _kit(stigmas={"Tempest's Call": 20})
    action = kit.actions["tempest_call"]
    assert action.cooldown == 45 and "tempest_call" in kit.policy
    sim = _Sim()
    action.on_cast(sim, action)
    # +10 % Attack and the level-20 option's +10 % more, +10 % Perfect Chance (10) and Weapon Damage Boost (15); the
    # level-5 option's Accuracy is not a stat a hit takes
    assert sim.buffs["tempest_call"] == pytest.approx({"attack_pct": 0.20, "perfect": 0.10, "weapon_amp": 0.10})
    assert sim.lasts["tempest_call"] == 20.0      # the tooltip's table: 10 s at level 1, 22.5 s at 25 (19 s at 19)
    _cd, low = _kit(stigmas={"Tempest's Call": 1})
    sim = _Sim()
    low.actions["tempest_call"].on_cast(sim, low.actions["tempest_call"])
    assert sim.buffs["tempest_call"] == pytest.approx({"attack_pct": 0.10}) and sim.lasts["tempest_call"] == 10.0


def test_undefeated_mantras_options_count_while_it_is_up():
    cd = ClassData("chanter")
    assert stigma_spec_stats(cd, UNDEFEATED, 4) == {}
    assert stigma_spec_stats(cd, UNDEFEATED, 20) == pytest.approx({"crit": 100, "crit_dmg": 0.05, "perfect": 0.10})
    _cd, kit = _kit(stigmas={"Undefeated Mantra": 20})
    sim = _Sim()
    kit.actions["undefeated"].on_cast(sim, kit.actions["undefeated"])
    assert sim.buffs["undefeated"] == pytest.approx({"amp": cd.vals(UNDEFEATED, 20)[0] / 100, "crit": 100,
                                                     "crit_dmg": 0.05, "perfect": 0.10})


def test_assault_shock_takes_no_cooldown_reduction_and_casts_faster():
    _cd, kit = _kit(stigmas={"Assault Shock": 10})
    action = kit.actions["assaultshock"]
    assert action.affected_by_cdr is False and action.skill_speed == 0.5


def test_sprint_mantras_heal_is_gone_from_the_defensives():
    from aion2calc.kit.defensives import EFFECTS
    assert not any(effect.sid == TEMPEST for effect in EFFECTS["chanter"])


def test_a_refresh_skips_a_class_held_back_and_stamps_the_rest(monkeypatch, tmp_path):
    from aion2calc.scrape import metabot, refresh
    read = []
    monkeypatch.setattr(metabot, "class_data", lambda cls, fresh=False: read.append(cls) or {"class": cls, "skills": []})
    monkeypatch.setattr(refresh, "DATA", tmp_path)
    from aion2calc.kit import game_patches
    held = "cleric"                                         # held back as the Cleric was until 0.2.529 (none since)
    monkeypatch.setattr(game_patches, "BEFORE_SEASON_2", frozenset({held}))
    for cls in (held, "chanter"):
        refresh.refresh(only=cls, skip_kr=True)
    assert read == ["chanter"]
    assert json.loads((tmp_path / "global" / "classes" / "chanter.json").read_text(encoding="utf-8"))["season"] == 2
    assert not (tmp_path / "global" / "classes" / f"{held}.json").exists()
