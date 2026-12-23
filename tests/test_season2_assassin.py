"""The Assassin on Season 2 (the 16 December 2026 update, 0.2.519).

Its kit stopped with an error on Season 2's values (Apply Poison's tooltip gained three values ahead of the Poison's
duration), so the class was held on the data from before Season 2 (0.2.516). The kit now follows the patch notes: the
Insignias are the Assassin's own (gained by Savage Back Kick, Savage Fang, Shadowstep's option and Exploit Weakness's
clones; spent by Insignia Explosion, which hits for the count it spends and resets Heart Gore at five); Bloodlust from
Ambush and Savage Fang's option; Heart Gore three casts a cooldown, 80 % more in Bloodlust.
"""
import json
from types import SimpleNamespace

import pytest

from aion2calc.kit import game_patches
from aion2calc.kit.base import ClassData
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build

INSIGNIA, HGORE, AMBUSH, SFANG, SSTEP, POISON = 13130000, 13350000, 13060000, 13270000, 13140000, 13730000


class _Sim:
    """A fight's clock, kit state, buffs, hits and cooldown resets, for a kit's casts on their own."""

    def __init__(self):
        self.t, self.kit_state, self.buffs, self.hits, self.resets = 0.0, {}, {}, [], []
        self.ready, self.mp = {}, 1000.0
        self.base = SimpleNamespace(flat_add=0.0, crit_stat=1000.0, combat_speed=0.0)

    def hit(self, source, flat, coef, **kwargs):
        if not source.endswith("(woven)"):
            self.hits.append((source, flat, coef, kwargs.get("mult", 1.0)))

    def buff(self, name, duration, stats=None, t=None):
        self.buffs[name] = (self.t + duration, dict(stats or {}))

    def has_buff(self, name, t=None):
        return name in self.buffs and self.buffs[name][0] > self.t

    def stat_mods(self, t):
        return {}

    def reset_cd(self, group):
        self.resets.append(group)

    def reduce_cd(self, group, seconds):
        pass

    def gain_mp(self, amount):
        pass

    def proc(self, key, chance, icd, t):
        return True


def _kit(stigmas=None, specs=None):
    cd = ClassData("assassin")
    build = typical_build("assassin")
    build.stigmas = dict(stigmas or {})
    for sid, chosen in (specs or {}).items():
        build.sp[sid], build.bonus[sid] = 10, 6
        build.specs[sid] = tuple(sid + 10 * n for n in chosen)
    return cd, prepare(build, SCENARIOS["boss"]("assassin_l45_global_median"))[2]


def _cast(kit, key, sim):
    kit.actions[key].on_cast(sim, kit.actions[key])


def test_the_bundled_class_data_is_season_2s():
    raw = json.loads((PKG_DATA / "global" / "classes" / "assassin.json").read_text(encoding="utf-8"))
    assert raw["season"] == 2 and "assassin" not in game_patches.BEFORE_SEASON_2
    cd = ClassData("assassin")
    assert "Bloodlust" in cd.skills[AMBUSH]["tip"] and set(cd.skills[AMBUSH]["cd"]) == {15}
    assert set(cd.skills[INSIGNIA]["cd"]) == {5} and not any(cd.skills[HGORE]["cd"])   # no cooldown in the data
    assert cd.budget(45)["slots"] == 6                                 # the patch layer opens the fifth and sixth


def test_insignia_explosion_hits_for_the_insignias_it_spends():
    cd, kit = _kit(stigmas={SFANG: 5})
    iv = cd.vals(INSIGNIA, kit.levels[INSIGNIA])
    sim = _Sim()
    _cast(kit, "savage_roar", sim)                          # Savage Back Kick: one
    assert sim.kit_state["insignia"][0] == 1 and sim.has_buff("insignia")
    _cast(kit, "insignia_explosion", sim)
    assert sim.hits[-1][1:3] == (iv[3][0], iv[3][1] / 100) and sim.resets == []
    assert sim.kit_state["insignia"][0] == 0 and not sim.has_buff("insignia")
    _cast(kit, "sfang", sim)                                # Savage Fang: five
    assert sim.kit_state["insignia"][0] == 5
    _cast(kit, "insignia_explosion", sim)
    assert sim.hits[-1][1:3] == (iv[15][0], iv[15][1] / 100)    # 250 % of the base (110 % at one)
    assert iv[15][0] == pytest.approx(2.5 * iv[0][0], abs=1) and iv[3][0] == pytest.approx(1.1 * iv[0][0], abs=1)
    assert sim.resets == ["heart_gore"]                     # five at once reset Heart Gore


def test_insignias_last_15_seconds_cap_at_five_and_its_option_keeps_two():
    _cd, kit = _kit(stigmas={SFANG: 5}, specs={INSIGNIA: (3,)})
    sim = _Sim()
    _cast(kit, "sfang", sim)
    _cast(kit, "savage_roar", sim)
    assert sim.kit_state["insignia"][0] == 5                 # five at most
    _cast(kit, "insignia_explosion", sim)
    assert sim.kit_state["insignia"][0] == 2 and sim.has_buff("insignia")   # Lv 8: keeps two
    sim.t += 15.0
    assert not sim.has_buff("insignia")                     # 15 s after the last gain they are gone


def test_ambush_stacks_bloodlust_and_heart_gore_hits_harder_in_it():
    cd, kit = _kit()
    sim = _Sim()
    _cast(kit, "heart_gore", sim)
    plain = sim.hits[-1][3]
    for stacks in (1, 2, 3, 3):
        _cast(kit, "ambush", sim)
        assert sim.buffs["bloodlust"][1] == pytest.approx({"double": 0.02 * stacks})   # three at most
    assert sim.buffs["bloodlust"][0] == pytest.approx(7.0)
    _cast(kit, "heart_gore", sim)
    assert sim.hits[-1][3] == pytest.approx(1.8 * plain)
    assert (kit.actions["heart_gore"].cooldown, kit.actions["heart_gore"].uses) == (5.0, 3)


def test_savage_fangs_option_gives_bloodlust_and_shadowsteps_an_insignia():
    _cd, kit = _kit(stigmas={SFANG: 5, SSTEP: 10})
    sim = _Sim()
    _cast(kit, "sfang", sim)
    assert sim.has_buff("bloodlust") and sim.buffs["bloodlust"][0] == pytest.approx(7.0)
    sim = _Sim()
    _cast(kit, "sstep", sim)
    assert sim.kit_state["insignia"][0] == 1
    _cd, low = _kit(stigmas={SSTEP: 9})
    sim = _Sim()
    _cast(low, "sstep", sim)
    assert "insignia" not in sim.kit_state                  # the option opens at stigma level 10


def test_apply_poison_is_read_by_kind_past_its_new_values():
    cd = ClassData("assassin")
    pv = cd.vals(POISON, 1)
    assert [type(x).__name__ for x in pv] == ["int", "int", "int", "float", "dict", "list", "list", "dict"]
    _cd, kit = _kit()
    from aion2calc.sim.engine import Sim
    from aion2calc.scenarios import dummy
    scen = dummy("assassin_l45_global_median")
    _, _, kit, stats = prepare(typical_build("assassin"), scen)
    res = Sim(stats.derived(), kit.actions, kit.policy, scen.target, scen.config, hooks=kit.hooks).run()
    assert res.damage_by["Apply Poison"] > 0                 # 10 s of Poison a proc, its damage the first pair


def test_the_defensive_model_follows_season_2():
    from aion2calc.kit.defensives import EFFECTS
    rows = {(e.sid, e.what, e.option): e for e in EFFECTS["assassin"]}
    assert rows[(SSTEP, "evasion", 13140030)].duration == 3.0
    assert rows[(13370000, "crit_resist", 13370040)].value == 100.0
