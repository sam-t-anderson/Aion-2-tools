"""The Brawler's kit (0.2.530): scored for imported characters from the Season 2 tooltips and the top Korean
training-dummy runs. Rampage kept up, the Roundhouse chain with Flurry's steps beside it cutting Chain Fist's cooldown,
Martial Spirit for Ascending Blow and Exploding Fist, Typhoon Flurry in a stagger, the stigmas and the passives."""
from types import SimpleNamespace

import pytest

from aion2calc.kit import brawler
from aion2calc.kit.base import Build, ClassData
from aion2calc.run import simulate
from aion2calc.scenarios import SCENARIOS

SID = brawler.SID


class _Sim:
    """A fight's clock, buffs, hits and cooldown cuts, for a kit's casts on their own (buffs in the engine's shape)."""

    def __init__(self, remaining=0.0, rampage=True, party_damage=False, stagger=()):
        self.t, self.buffs, self.debuffs, self.hits, self.cuts, self.kit_state = 0.0, {}, {}, [], [], {}
        self.remaining = remaining
        self.base = SimpleNamespace(crit_stat=1000.0, combat_speed=0.0)
        self.cfg = SimpleNamespace(chain_window=3.0, duration=180.0)
        self.target = SimpleNamespace(party_damage=party_damage, stagger_windows=stagger,
                                      hit_positions=lambda cls=None: (1.0, 0.0), hp_pct=lambda t, d: 1.0 - t / d)
        if rampage:
            self.buff("rampage", 1e9)

    def hit(self, source, flat, coef, **kw):
        self.hits.append(SimpleNamespace(source=source, flat=flat, coef=coef, n=kw.get("n", 1), mult=kw.get("mult", 1.0),
                                         mods=kw.get("mods"), tags=kw.get("tags", ())))

    def buff(self, name, duration, stats=None, t=None):
        self.buffs[name] = SimpleNamespace(until=(self.t if t is None else t) + duration, stats=dict(stats or {}))

    def has_buff(self, name, t=None):
        return name in self.buffs and self.buffs[name].until > (self.t if t is None else t)

    def stat_mods(self, t):
        return {}

    def remaining_cd(self, group):
        return self.remaining

    def reduce_cd(self, group, seconds):
        self.cuts.append((group, seconds))

    def proc(self, key, chance, icd, t):
        return chance >= 1.0


def _build(stigmas=None, specs=None, level=12):
    cd = ClassData("brawler")
    b = Build(cls="brawler", level=45)
    b.sp = {sid: min(level, 10) for sid, s in cd.skills.items() if s["kind"] in ("active", "passive")}
    b.bonus = {sid: max(0, level - 10) for sid in b.sp}
    b.stigmas = dict(stigmas or {})
    b.specs = {sid: tuple(sid + 10 * n for n in chosen) for sid, chosen in (specs or {}).items()}
    return b


def _kit(**kw):
    return brawler.build_kit(_build(**kw), ClassData("brawler"))


def _cast(kit, key, sim):
    kit.actions[key].on_cast(sim, kit.actions[key])
    return sim.hits[-1] if sim.hits else None


def test_the_bundled_class_data_is_season_2s_with_values():
    cd = ClassData("brawler")
    assert cd.season == 2 and len(cd.skills) == 35
    assert "Rampage consumes Rage every second" in cd.skills[SID["RAMPAGE"]]["tip"]
    assert "Martial Spirit: Increases [Exploding Fist] and [Ascending Blow] damage by 120%" in cd.skills[SID["SMASH"]]["tip"]
    assert "Reduces [Chain Fist] cooldown by {2} on hit" in cd.skills[SID["ROUNDHOUSE"]]["tip"]
    assert cd.vals(SID["ROUNDHOUSE"], 10)[0] == [597, 82.5] and cd.vals(SID["FLURRY"], 10)[0] == [340, 45.6]


def test_rampage_is_pressed_first_and_kept_up():
    kit = _kit(specs={SID["RAMPAGE"]: (1, 3)})
    assert kit.policy[0] == "rampage" and kit.actions["rampage"].requires == ("!rampage",)
    sim = _Sim(rampage=False)
    _cast(kit, "rampage", sim)
    level = _build().effective_levels(ClassData("brawler"))[SID["RAMPAGE"]]
    v = ClassData("brawler").vals(SID["RAMPAGE"], level)
    rb = ClassData("brawler").vals(SID["RBOOST"], level)
    stats = sim.buffs["rampage"].stats
    assert stats["combat_speed"] == pytest.approx(v[0] / 100) and stats["front_amp"] == pytest.approx(v[1] / 100)
    assert stats["amp"] == pytest.approx(v[2] / 100 + 0.05) and stats["double"] == pytest.approx(0.05)
    assert stats["attack_pct"] == pytest.approx(rb[2] / 100)            # Rampage Boost's Attack in Rampage
    assert sim.buffs["rampage"].until > 1e6


def test_the_roundhouse_chain_lands_flurrys_steps_and_cuts_chain_fist():
    kit = _kit()
    assert kit.policy[-1] == "roundhouse" and kit.actions["haymaker"].chain_of == "roundhouse"
    sim = _Sim()
    _cast(kit, "roundhouse", sim)
    roundhouse, flurry = sim.hits
    assert (roundhouse.source, roundhouse.n, flurry.source, flurry.n) == ("Roundhouse", 3, "Flurry", 2)
    assert flurry.coef == pytest.approx(0.456 * 0.70)                    # Flurry's step beside 70 % of them
    assert sim.cuts == [("chain_fist", 3.0)] and sim.has_buff("chain_1")
    _cast(kit, "cross_hook", sim)
    assert sim.hits[-2].coef == pytest.approx(0.825 * 1.24) and sim.cuts[-1] == ("chain_fist", 2.0)
    assert sim.has_buff("chain_2") and not sim.has_buff("chain_1")
    sim = _Sim(rampage=False)                                             # outside Rampage: no cut
    _cast(kit, "roundhouse", sim)
    assert sim.cuts == []
    faster = _kit(specs={SID["ROUNDHOUSE"]: (5,)}, level=16)
    sim = _Sim()
    _cast(faster, "roundhouse", sim)
    assert sim.cuts == [("chain_fist", 6.0)]                              # 2 s a hit with its level-16 option


def test_martial_spirit_raises_ascending_blow_and_exploding_fist():
    kit = _kit()
    assert kit.actions["ascending_blow"].requires == ("martial_spirit",)
    assert kit.actions["ground_smash"].requires == ("!ascend_cooling",)
    sim = _Sim(remaining=10.0)
    _cast(kit, "ground_smash", sim)
    assert sim.buffs["martial_spirit"].until == pytest.approx(3.0)
    ab = _cast(kit, "ascending_blow", sim)
    assert ab.mult == pytest.approx(2.2)                                  # 2.5 before the 23 December 2026 patch
    assert sim.buffs["ascend_cooling"].until == pytest.approx(7.0)        # Ground Smash waits for the next one
    ef = _cast(kit, "exploding_fist", sim)
    assert (ef.n, ef.mult) == (2, pytest.approx(2.2))
    plain = _cast(kit, "exploding_fist", _Sim())
    assert plain.mult == 1.0


def test_the_incapacitated_immunity_options_apply_to_a_boss():
    kit = _kit(specs={SID["ASCEND"]: (4, 5), SID["EXPLODE"]: (5,)}, level=16)
    boss = _Sim(party_damage=True)
    boss.buff("martial_spirit", 3.0)
    assert _cast(kit, "ascending_blow", boss).mult == pytest.approx(2.2 * 1.2 * 1.5)
    assert _cast(kit, "exploding_fist", _Sim(party_damage=True)).mult == pytest.approx(1.5)
    assert _cast(kit, "exploding_fist", _Sim()).mult == 1.0                # a training dummy is taken not to have it


def test_chain_fist_in_rampage_and_its_options():
    kit = _kit(specs={SID["CHAIN"]: (3, 5)}, level=16)
    hit = _cast(kit, "chain_fist", _Sim())
    assert "crit" in hit.tags and hit.mods == {"front_amp": 0.20}
    assert "crit" not in _cast(kit, "chain_fist", _Sim(rampage=False)).tags


def test_typhoon_flurry_cuts_exploding_fist_and_ascending_blow_on_each_hit():
    kit = _kit()
    action = kit.actions["typhoon_flurry"]
    assert action.requires == ("stagger",)
    calls = []
    sim = _Sim()
    sim.hit = lambda *a, **kw: calls.append(kw)
    action.on_cast(sim, action)
    each = calls[0]["on_each"]
    each(sim, 0.0, 0)
    assert ("exploding_fist", 1.0) in sim.cuts and ("ascending_blow", 1.0) in sim.cuts


def test_the_stigmas_buffs_clones_and_strikes():
    kit = _kit(stigmas={SID["FEROCITY"]: 15, SID["PHANTOM"]: 15, SID["PULVERIZE"]: 10, SID["FULLFORCE"]: 15})
    sim = _Sim()
    _cast(kit, "ferocity", sim)
    assert sim.buffs["ferocity"].stats["amp"] == pytest.approx(0.20) and sim.buffs["ferocity"].stats["crit"] == 100.0
    assert sim.buffs["ferocity"].stats["attack_pct"] > 0                  # x1.5 Rampage Boost from stigma level 15
    _cast(kit, "phantom", sim)
    assert sim.buffs["phantom"].stats["double"] == pytest.approx(0.07)
    ff = _cast(kit, "full_force", sim)
    v = ClassData("brawler").vals(SID["FULLFORCE"], 15)
    assert (ff.flat, ff.coef) == (pytest.approx(v[0][0]), pytest.approx(v[0][1] / 100))    # its lowest value
    assert "crit" in ff.tags                                              # "Lands as a Critical Hit while in [Rampage]"
    assert kit.actions["full_force"].cooldown == pytest.approx(30.0)      # -30 s from stigma level 15
    # Pulverize from stigma level 10: every fifth counted hit, a hit counted at most every 0.5 s
    _cast(kit, "pulverize", sim)
    hook = kit.hooks[0]
    sim.hits.clear()
    for i in range(10):
        sim.t = 0.5 * i
        hook(sim, sim.t, {"tags": ()})
    assert [h.source for h in sim.hits].count("Pulverize") == 2


def test_the_passives_procs():
    kit = _kit()
    assert kit.static["front_amp"] > 0 and kit.static["amp_pve"] > 0 and kit.static["double"] > 0
    sim = _Sim(stagger=((0.0, 8.0),))
    kit.hooks[0](sim, 1.0, {"tags": ()})
    assert {h.source for h in sim.hits} == {"Lightweight", "Impact Blow"}     # Shatter Frontline is a 25 % chance
    late = _Sim()
    kit.hooks[0](late, 120.0, {"tags": ()})                              # a boss below half its HP
    assert not late.hits


def test_the_skills_it_leaves_out_are_not_simulated_from_their_tooltips():
    kit = _kit()
    assert not {"sweeping_kick", "shoulder_tackle", "defiance"} & set(kit.actions)
    assert all(SID[k] not in {a.skill_id for a in kit.actions.values()} for k in ("SWEEP", "TACKLE", "DEFIANCE"))


def test_in_a_fight_rampage_stays_up_and_the_skills_come_round(home):
    from aion2calc.paths import write_user_json
    from aion2calc.sources.character import from_profile
    imp = from_profile(_profile())
    write_user_json(imp.loadout, "global", "loadouts", f"{imp.loadout_name()}.json")
    for name in ("boss", "dummy"):
        scenario = SCENARIOS[name](imp.loadout_name())
        result = simulate(imp.build, scenario)
        minutes = scenario.config.duration / 60
        assert result.uptime["rampage"] > 0.99 and result.dps > 0
        assert result.casts["rampage"] == 1
        assert result.casts["chain_fist"] / minutes >= 20                  # its cooldown cut by Roundhouse's hits
        assert result.casts["ascending_blow"] == result.casts.get("ground_smash")   # each in Martial Spirit
        # a chain finishes but in a stagger, where Typhoon Flurry's train outlasts the 3 s chain window
        assert result.casts["haymaker"] >= result.casts["roundhouse"] - len(scenario.target.stagger_windows) - 1
    assert result.damage_by["Phantom"] > 0 and result.damage_by["Pulverize"] > 0


@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path / "home"))
    return tmp_path / "home"


def _profile():
    """A synthetic level-45 Brawler (the game's Fighter) shaped like the official API response."""
    cd = ClassData("brawler")

    def row(name, category, level):
        return {"id": cd.by_name[name]["id"], "name": name, "category": category, "skillLevel": level, "equip": 1}
    actives = ["Flurry", "Roundhouse", "Whirlwind", "Ground Smash", "Rampage", "Ascending Blow", "Exploding Fist",
               "Chain Fist", "Typhoon Flurry"]
    passives = ["Shatter Frontline", "Dominance", "Rampage Boost", "Impact Hit", "Lightweight", "Impact Blow"]
    skills = [row(n, "Active", 12) for n in actives] + [row(n, "Passive", 10) for n in passives]
    skills += [row(n, "Dp", lv) for n, lv in (("Phantom", 15), ("Pulverize", 10), ("Ferocity", 10))]
    return {"region": "nae",
            "profile": {"characterId": "brawler=", "characterName": "TestBrawler", "className": "Fighter",
                        "characterLevel": 45, "combatPower": 50000, "serverId": 1101, "serverName": "Siel"},
            "stat": {"statList": [{"type": "STR", "name": "Might", "value": 60}]},
            "skill": {"skillList": skills},
            "equipment": {"equipmentList": [{"slotPos": 1, "slotPosName": "MainHand", "id": 1, "name": "Fists",
                                             "grade": "Unique", "enchantLevel": 10}]},
            "items": {"1": {"mainStats": [{"id": "WeaponFixingDamage", "minValue": "240", "value": "308", "extra": "60"},
                                          {"id": "Critical", "name": "Critical Hit", "value": "150"}]}}}
