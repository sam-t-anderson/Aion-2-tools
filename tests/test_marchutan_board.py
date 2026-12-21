"""Season 2's Marchutan board (16 December 2026, level 45, a crystal of its own) and the Azphel board's PvP damage
(0.2.549). Their damage stats count in the model, and the search re-places the points a build holds on Marchutan's
board, as no budget for it is reported."""
import pytest

from aion2calc.kit.base import MARCHUTAN, ClassData
from aion2calc.scenarios import boss, pvp, typical_build

from test_ariel_board import board, connected_nodes, cost


def test_the_marchutan_boards_damage_stats_count():
    """Accuracy, Weapon Damage Boost and Block were not mapped, so of the board's damage only its Attack and Critical
    Hit counted."""
    from aion2calc.model.character import daevanion_to_stats
    from aion2calc.run import simulate
    cd = ClassData("sorcerer")
    full = {n["id"] for n in board(cd, MARCHUTAN)["nodes"] if n["type"] != "Start"}
    raw = cd.daevanion_stats(full)
    got = daevanion_to_stats(raw)
    assert raw["Accuracy"] > 0 and raw["AmplifyWeaponDamage"] > 0 and raw["Block"] > 0
    assert got["accuracy"] == raw["Accuracy"] and got["block"] == raw["Block"]
    assert got["weapon_amp"] == pytest.approx(raw["AmplifyWeaponDamage"] * 1e-4)
    assert got["attack"] == raw["FixingDamage"] and got["crit"] == raw["Critical"]
    b = typical_build("sorcerer")
    with_board = b.copy()
    with_board.daevanion |= full
    scen = boss("sorcerer_l45_global_median")
    weapon_only = dict(raw, FixingDamage=0, Critical=0, Accuracy=0)
    assert daevanion_to_stats(weapon_only)["weapon_amp"] > 0.05            # four +1.5 % nodes
    assert simulate(with_board, scen).dps > 1.05 * simulate(b, scen).dps


def test_the_azphel_boards_pvp_damage_counts_against_players_only():
    """PvP Attack, PvP Damage Boost and PvP Evasion were not mapped (its PvP Accuracy has been since 0.2.387)."""
    from aion2calc.model.character import daevanion_to_stats
    from aion2calc.run import simulate
    cd = ClassData("sorcerer")
    full = {n["id"] for n in board(cd, "Azphel")["nodes"] if n["type"] != "Start"}
    raw = cd.daevanion_stats(full)
    got = daevanion_to_stats(raw)
    assert got["pvp_atk"] == raw["PvPAddDamage"] > 0 and got["evasion"] == raw["PvPEvasion"] > 0
    assert got["amp_pvp"] == pytest.approx(raw["PvPAmplifyDamage"] * 1e-4) and got["amp_pvp"] > 0
    b = typical_build("sorcerer")
    with_board = b.copy()
    with_board.daevanion |= full
    assert simulate(with_board, pvp("sorcerer_l45_global_median")).dps > \
        1.02 * simulate(b, pvp("sorcerer_l45_global_median")).dps
    scen = boss("sorcerer_l45_global_median")
    assert simulate(with_board, scen).dps == pytest.approx(simulate(b, scen).dps)


def test_the_search_re_places_the_points_a_build_holds_on_marchutans_board(monkeypatch):
    """No budget is reported for the board, so the search spends what the build already holds there, connected from
    its centre and worth at least what it was; Azphel's nodes stay, the crystal boards are the main program's."""
    from aion2calc.opt import daevanion as dv, pipeline
    from aion2calc.opt.pipeline import Optimizer
    from aion2calc.opt.statweights import node_values
    monkeypatch.setattr(pipeline, "ARIEL_SOLVER_TIME_LIMIT", 5)
    cd = ClassData("sorcerer")
    nv = node_values(cd, [{"stat": "weapon_amp", "per_unit": 100.0}, {"stat": "attack", "per_unit": 1.0},
                          {"stat": "crit", "per_unit": 0.5}])
    scen = boss("sorcerer_l45_global_median")
    crystal, azphel = connected_nodes(cd, "Nezekan", 2), connected_nodes(cd, "Azphel", 2)
    held = connected_nodes(cd, MARCHUTAN, 12)
    kept = Optimizer("sorcerer", scen, verbose=False)._other_boards(crystal | azphel | held, nv)
    placed = {n for n in kept if cd.node_index[n][0]["name"] == MARCHUTAN}
    assert not kept & crystal and azphel <= kept
    assert cost(cd, placed) == cost(cd, held) and dv.connected(cd, placed)
    assert sum(nv.get(n, 0.0) for n in placed) >= sum(nv.get(n, 0.0) for n in held)
    assert Optimizer("sorcerer", scen, verbose=False)._other_boards(held | azphel) == held | azphel   # no weights
