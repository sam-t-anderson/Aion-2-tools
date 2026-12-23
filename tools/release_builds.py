"""Which of a release's builds there are: for the Release job (.github/workflows/ci.yml) and the macOS retry
(.github/workflows/mac-release.yml).

A release needs the Windows and the Linux build. GitHub sometimes has no Mac free: it cancels the job after about 15
minutes without a machine having run it ("The job was not acquired by Runner of type hosted even after multiple
attempts"), and until 0.2.564 that skipped the release for everyone (0.2.561 and 0.2.562 never came out). Such a release
now goes out without its macOS download, which is added once a Mac has built it. A macOS build that ran and failed still
holds the release back: something is wrong with that version.

    python tools/release_builds.py plan --jobs jobs.json [--released assets.json]
    python tools/release_builds.py retry --jobs jobs.json --released assets.json [--busy N]

``jobs.json`` is GitHub's list of the run's jobs (``/actions/runs/<id>/jobs``), ``assets.json`` the names of the
release's files. ``plan`` gives the Release job's ``do`` (``publish``, ``add-mac`` or ``nothing``) and ``mac`` (1 with the
macOS build); ``retry`` the id of the macOS job to run again (``job``, empty for none). Both write them to the file
``GITHUB_OUTPUT`` names, when there is one, and print why.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

REQUIRED = ("windows", "linux")


def build(jobs: list[dict], name: str) -> dict | None:
    return next((job for job in jobs if job.get("name") == f"Build ({name})"), None)


def built(job: dict | None) -> bool:
    return bool(job) and job.get("conclusion") == "success"


def never_started(job: dict | None) -> bool:
    """No machine took the job: it ended without a runner and without a step."""
    return (bool(job) and job.get("status") == "completed" and job.get("conclusion") in ("cancelled", "failure")
            and not job.get("runner_id") and not job.get("steps"))


def has_mac(released: list[str]) -> bool:
    return any(name.endswith("-macos.zip") for name in released)


def plan(jobs: list[dict], released: list[str] | None) -> tuple[str, bool, str]:
    """(what the Release job does, with the macOS build?, why). ``released`` is None for a version not released yet."""
    mac = build(jobs, "macos")
    if released is not None:
        if has_mac(released):
            return "nothing", False, "This version is released, with every download."
        if built(mac):
            return "add-mac", True, "This version is released without its macOS download, which is built now: adding it."
        return "nothing", False, "This version is released; its macOS download is not built yet."
    missing = [name for name in REQUIRED if not built(build(jobs, name))]
    if missing:
        return "nothing", False, f"No release: the {' and '.join(missing)} build did not succeed."
    if built(mac):
        return "publish", True, "Every build is there."
    if never_started(mac):
        return "publish", False, "GitHub had no Mac free for the macOS build: releasing without it. It is added once built."
    return "nothing", False, "No release: the macOS build ran and did not succeed."


def retry(jobs: list[dict], released: list[str], busy: int = 0) -> tuple[int | None, str]:
    """(the macOS job to run again, why) for the latest release's own run."""
    if has_mac(released):
        return None, "The latest release has its macOS download."
    if busy:
        return None, "main is being built: its own release may have the macOS download."
    mac = build(jobs, "macos")
    if never_started(mac):
        return mac["id"], "The latest release's macOS build never got a Mac: running it again."
    return None, "The latest release's macOS build ran; it is not run again on its own."


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("what", choices=("plan", "retry"))
    parser.add_argument("--jobs", required=True, help="GitHub's list of the run's jobs")
    parser.add_argument("--released", help="the names of the release's files; left out for a version not released")
    parser.add_argument("--busy", type=int, default=0, help="how many runs of main are under way")
    args = parser.parse_args(argv)
    jobs = json.loads(Path(args.jobs).read_text(encoding="utf-8"))["jobs"]
    released = json.loads(Path(args.released).read_text(encoding="utf-8")) if args.released else None
    if args.what == "plan":
        do, mac, why = plan(jobs, released)
        values = {"do": do, "mac": int(mac)}
    else:
        if released is None:
            parser.error("retry needs --released")
        job, why = retry(jobs, released, args.busy)
        values = {"job": job or ""}
    print(why)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.writelines(f"{key}={value}\n" for key, value in values.items())
    else:
        print(" ".join(f"{key}={value}" for key, value in values.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
