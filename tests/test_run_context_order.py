"""A run whose fights have different encounter types (open-world PvP fights and a PvE one in one
stretch) is unranked, but is still filed under one type. It takes the type most of its fights share,
the earliest fight's on a tie, and so the same type under any hash seed (0.2.553)."""
import json
import os
import subprocess
import sys
from pathlib import Path

from aion2calc.combat import runs


def _seg(n, kind, instance=0, difficulty=""):
    return {"run_id": "1", "start": f"2026-12-20T00:{n:02d}:00+00:00", "duration": 30.0,
            "encounter_type": kind, "game_patch": "version:product:1.0.30.0", "difficulty": difficulty,
            "instance_id": instance, "map_id": 1001, "party_members": ["p1"], "party_roster_complete": True,
            "entities": [], "hits": [{"player": "p1", "damage": 100, "t": 5.0, "target": 7}], "events": [],
            "health": [], "classification": {"status": "catalog_match"}}


def _doc(*kinds):
    return {"meta": {"capture_scope": "party", "region": "nae",
                     "capture_quality": {"decoder": "a2tools-python-v1", "app_version": "0.2.553", "transport_monitored": True}},
            "players": [{"id": "p1", "name": "Solo", "class": "gladiator", "server": "2102"}],
            "segments": [_seg(n, kind) for n, kind in enumerate(kinds)]}


def _run(*kinds):
    (run,) = runs.summarize(_doc(*kinds))["runs"]
    return run


def test_a_mixed_run_takes_the_type_most_of_its_fights_share():
    run = _run("pve_open_world", "pvp_open_world", "pvp_open_world")
    assert run["encounter_type"] == "pvp_open_world"
    assert "Run contains different encounter categories or rulesets." in run["speed_reasons"]
    assert _run("pvp_open_world", "pve_open_world", "pve_open_world")["encounter_type"] == "pve_open_world"


def test_a_tie_goes_to_the_earliest_fight_whichever_comes_first():
    # With the first of a set, both orders gave the same type: the set's own order decided.
    assert _run("pvp_open_world", "pve_open_world")["encounter_type"] == "pvp_open_world"
    assert _run("pve_open_world", "pvp_open_world")["encounter_type"] == "pve_open_world"


def test_a_run_with_one_context_is_unchanged():
    run = _run("pve_open_world", "pve_open_world")
    assert run["encounter_type"] == "pve_open_world"
    assert "Run contains different encounter categories or rulesets." not in run["speed_reasons"]


def test_the_type_is_the_same_under_every_hash_seed():
    script = ("import json, sys; from aion2calc.combat import runs; "
              "print(json.dumps([r['encounter_type'] for r in runs.summarize(json.loads(sys.stdin.read()))['runs']]))")
    doc = json.dumps(_doc("pvp_open_world", "pve_open_world", "pvp_other", "pve_unverified"))
    root = str(Path(__file__).resolve().parents[1])
    seen = set()
    for seed in ("0", "1", "2", "3", "4", "5"):
        env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONPATH=root + os.pathsep + os.environ.get("PYTHONPATH", ""))
        out = subprocess.run([sys.executable, "-c", script], input=doc, capture_output=True, text=True, env=env, check=True)
        seen.add(out.stdout.strip())
    assert seen == {json.dumps(["pvp_open_world"])}
