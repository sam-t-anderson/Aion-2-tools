"""The boss kits count Ambush's, Marking Shot's and Explosion Trap's "+N consecutive use" options (0.2.557).

The player-target kits and the tooltip reading counted them already; the hand-written boss kits of the Assassin and the
Ranger gave them no value, so the optimizer never took them. Ambush's level-16 "+2 consecutive uses" makes three presses
a cooldown, Marking Shot's level-12 and Explosion Trap's level-16 "+1 consecutive use" two."""
from aion2calc.run import prepare
from aion2calc.scenarios import boss, pvp, typical_build
from aion2calc.sim.engine import Sim

AMBUSH, MARK, TRAP = 13060000, 14090000, 14170000


def _with(build, sid, level, option):
    b = build.copy()
    b.sp[sid], b.bonus[sid] = 10, max(0, level - 10)            # the level the option opens at
    b.specs[sid] = (option,)
    return b


def _boss_kit(build):
    _, _, kit, _ = prepare(build, boss(f"{build.cls}_l45_global_median"))
    return kit


def test_ambush_presses_three_times_a_cooldown_with_its_level_16_option():
    plain = typical_build("assassin")
    assert _boss_kit(plain).actions["ambush"].uses == 1
    b = _with(plain, AMBUSH, 16, 13060050)
    assert _boss_kit(b).actions["ambush"].uses == 3
    assert _boss_kit(_with(plain, AMBUSH, 16, 13060010)).actions["ambush"].uses == 1        # another option: one
    _, _, pkit, _ = prepare(b, pvp("assassin_l45_global_median"))
    assert pkit.actions["ambush"].uses == 3                                               # as the PvP kit reads it


def test_marking_shot_and_explosion_trap_press_twice_a_cooldown_with_their_options():
    plain = typical_build("ranger")
    kit = _boss_kit(plain)
    assert kit.actions["marking_shot"].uses == 1 and kit.actions["explosion_trap"].uses == 1
    assert _boss_kit(_with(plain, MARK, 12, 14090040)).actions["marking_shot"].uses == 2
    assert _boss_kit(_with(plain, TRAP, 16, 14170050)).actions["explosion_trap"].uses == 2
    assert _boss_kit(_with(plain, TRAP, 16, 14170040)).actions["explosion_trap"].uses == 1   # Stun Chance: one


def _timeline(build, first):
    scen = boss(f"{build.cls}_l45_global_median")
    _, _, kit, stats = prepare(build, scen)
    policy = [first, *[k for k in kit.policy if k != first]]
    sim = Sim(stats.derived(), kit.actions, policy, scen.target, scen.config, hooks=kit.hooks, cond_mods=kit.cond_mods)
    return sim.run().timeline, kit


def test_the_extra_presses_are_pressed_in_a_fight():
    two, kit = _timeline(_with(typical_build("ranger"), TRAP, 16, 14170050), "explosion_trap")
    one, _ = _timeline(typical_build("ranger"), "explosion_trap")
    traps = lambda tl: [t for t, key in tl if key == "explosion_trap"]
    first, second = traps(two)[:2]
    cooldown = kit.actions["explosion_trap"].cooldown
    assert second - first < cooldown / 2                      # pressed again before its cooldown is back
    assert len(traps(two)) > len(traps(one))
