"""A release goes out without its macOS download when GitHub has no Mac free, and gets it later (0.2.564).

On 22 and 23 December 2026 GitHub cancelled the macOS build of 0.2.561 and 0.2.562 after 15 minutes without a machine
having taken it, and the Release job, which needed every build, was skipped: nobody got either version.
"""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import release_builds as rb  # noqa: E402

NO_MAC = ["aion2calc-setup-0.2.564.exe", "aion2calc-0.2.564-windows-portable.zip", "aion2calc-0.2.564-linux.tar.gz",
          "SHA256SUMS.txt"]
WHOLE = NO_MAC + ["aion2calc-0.2.564-macos.zip"]


def _job(name, conclusion="success", ran=True, status="completed"):
    """A job as GitHub lists it: one no machine took has no steps and runner 0."""
    return {"id": 7, "name": f"Build ({name})", "status": status, "conclusion": conclusion,
            "runner_id": 1000018005 if ran else 0, "steps": [{"name": "Set up job"}] if ran else []}


def _jobs(**mac):
    return [{"id": 1, "name": "Tests and lint", "status": "completed", "conclusion": "success", "runner_id": 1, "steps": [{}]},
            _job("windows"), _job("macos", **mac), _job("linux")]


def test_a_release_waits_for_windows_and_linux_and_goes_out_without_a_mac():
    assert rb.plan(_jobs(), None)[:2] == ("publish", True)
    for conclusion in ("cancelled", "failure"):
        assert rb.plan(_jobs(conclusion=conclusion, ran=False), None)[:2] == ("publish", False)
    # a macOS build that ran and failed or was stopped holds the version back, as before
    for conclusion in ("failure", "cancelled", "timed_out"):
        assert rb.plan(_jobs(conclusion=conclusion), None)[:2] == ("nothing", False)
    for name in rb.REQUIRED:
        for ran in (True, False):
            jobs = [_job(name, "cancelled", ran) if j["name"] == f"Build ({name})" else j for j in _jobs()]
            do, _mac, why = rb.plan(jobs, None)
            assert do == "nothing" and name in why
    assert rb.plan([_job("linux")], None)[0] == "nothing"


def test_a_released_version_only_gets_its_macos_download_added():
    assert rb.plan(_jobs(), NO_MAC)[:2] == ("add-mac", True)
    assert rb.plan(_jobs(conclusion="cancelled", ran=False), NO_MAC)[0] == "nothing"
    assert rb.plan(_jobs(conclusion="failure"), NO_MAC)[0] == "nothing"
    assert rb.plan(_jobs(), WHOLE)[0] == "nothing"                         # an unchanged version pushed again


def test_the_macos_build_is_asked_for_again_until_a_mac_has_run_it():
    waiting = _jobs(conclusion="cancelled", ran=False)
    assert rb.retry(waiting, NO_MAC)[0] == 7
    assert rb.retry(waiting, WHOLE)[0] is None
    assert rb.retry(waiting, NO_MAC, busy=1)[0] is None                    # main's next release is being built
    assert rb.retry(_jobs(conclusion="failure"), NO_MAC)[0] is None        # it ran and failed: not again on its own
    assert rb.retry([_job("macos", None, False, status="queued")], NO_MAC)[0] is None


def test_the_command_gives_the_workflow_its_values(tmp_path, monkeypatch, capsys):
    jobs, released, out = (tmp_path / n for n in ("jobs.json", "released.json", "out"))
    jobs.write_text(json.dumps({"jobs": _jobs(conclusion="cancelled", ran=False)}), encoding="utf-8")
    released.write_text(json.dumps(NO_MAC), encoding="utf-8")
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    rb.main(["plan", "--jobs", str(jobs)])
    rb.main(["retry", "--jobs", str(jobs), "--released", str(released)])
    assert out.read_text(encoding="utf-8") == "do=publish\nmac=0\njob=7\n"
    assert "GitHub had no Mac free" in capsys.readouterr().out


def test_the_release_job_runs_when_a_build_is_missing_but_not_when_the_tests_failed():
    yaml = pytest.importorskip("yaml")
    release = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))["jobs"]["release"]
    assert "!cancelled()" in release["if"] and "needs.build.result != 'skipped'" in release["if"]
    steps = {s.get("name"): s for s in release["steps"]}
    assert steps["Create the release"]["if"] == "steps.builds.outputs.do == 'publish'"
    assert steps["Add the macOS download"]["if"] == "steps.builds.outputs.do == 'add-mac'"
    # everything after the plan depends on it
    after = release["steps"][release["steps"].index(steps["What there is to release"]) + 1:]
    assert after and all("steps.builds.outputs.do" in s["if"] for s in after)
    retry = yaml.safe_load((ROOT / ".github/workflows/mac-release.yml").read_text(encoding="utf-8"))
    assert retry["permissions"] == {"contents": "read", "actions": "write"}


def test_the_notes_say_the_macos_download_follows(tmp_path):
    """The Release job's own script, run for a release without its macOS download and for a whole one."""
    import subprocess
    workflow = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    block = workflow[workflow.index("- name: Release notes for this version"):]
    script = re.search(r"python3 - <<'PY'\n(.*?)\n          PY\n", block, re.S).group(1)
    script = "\n".join(line[10:] for line in script.splitlines())
    (tmp_path / "packaging").mkdir()
    (tmp_path / "packaging/RELEASE_NOTES.md").write_text("## New (9.9.9)\n\nText.\n\n## Old (9.9.8)\n\nOlder.\n", encoding="utf-8")
    for mac, follows in (("0", True), ("1", False)):
        subprocess.run([sys.executable, "-c", script], cwd=tmp_path, check=True, env={"VERSION": "9.9.9", "MAC": mac})
        notes = (tmp_path / "release-notes.md").read_text(encoding="utf-8")
        assert notes.startswith("## New (9.9.9)") and "Older" not in notes
        assert ("The macOS download follows" in notes) is follows


def test_a_release_without_this_computers_download_is_not_offered(monkeypatch):
    from aion2calc import update
    release = {"tag_name": "v99.0.0", "html_url": "u", "assets": [{"name": n, "browser_download_url": "u"} for n in NO_MAC]}
    offered = {}
    for kind in ("macapp", "installer", "portable", "linux", "source"):
        monkeypatch.setattr(update, "install_kind", lambda kind=kind: kind)
        offered[kind] = update.available(release) is not None
    assert offered == {"macapp": False, "installer": True, "portable": True, "linux": True, "source": True}
    release["assets"].append({"name": WHOLE[-1], "browser_download_url": "u"})
    monkeypatch.setattr(update, "install_kind", lambda: "macapp")
    assert update.available(release)["asset"]["name"] == WHOLE[-1]
