"""Checks for scripts/weekly_auto.py: uploads made by hand while it runs (no network, no Git, no upload).

Run: python tests/test_weekly_auto.py
"""
import datetime as dt
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aiwq import results as R  # noqa: E402
from scripts import weekly_auto as W  # noqa: E402

fails = 0
INIT = dt.date(2026, 12, 24)
INSIDE = dt.datetime(2026, 12, 27, 4, 0)    # in the submission window
AFTER = dt.datetime(2026, 12, 28, 1, 19)    # after the deadline
SB = [f"{v}_p{w}" for v in ("tas", "mslp", "pr") for w in (1, 2)]
TR = ["TS_p1", "TS_p2", "MJO_p1", "MJO_p2"]


def check(cond, text):
    global fails
    print(("  ok  " if cond else "  FAIL ") + text)
    fails += not cond


def result(keys, ok=True):
    return {"time_utc": "test", "results": {k: "submitted" if ok else "FAILED: test" for k in keys}}


def run(seasonblend=None, ecbox=None, sb_log=None, tr_log=None, tropics_ok=True, start=INSIDE):
    """Run main() with stand-ins. `seasonblend(week, clock)` plays `run.py weekly`; `ecbox(week)` the reachability test."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        week = tmp / "outputs" / "20261224"
        (week / "tropics").mkdir(parents=True)
        (tmp / "obs").mkdir()
        for path, data in ((week / "submission_log.json", sb_log), (week / "tropics" / "submission_log.json", tr_log)):
            if data is not None:
                path.write_text(json.dumps(data))
        clock, seen = {"t": start}, {"tropics": 0, "seasonblend": 0, "commit": None, "messages": []}

        def fake_sleep(seconds):  # time passes, so that a program that never stops waiting reaches the deadline
            clock["t"] += dt.timedelta(seconds=seconds)

        def fake_sb(init, deadline, dry):
            seen["seasonblend"] += 1
            return seasonblend(week, clock) if seasonblend else False

        def fake_tr(cfg, init, dry):
            seen["tropics"] += 1
            (week / "tropics" / "submission_log.json").write_text(json.dumps(result(TR, tropics_ok)))
            return tropics_ok

        stand_ins = dict(
            load_config=lambda: SimpleNamespace(output_dir=tmp / "outputs", results_dir=tmp / "results", obs_dir=tmp / "obs"),
            RUNLOG=tmp / "runs.log", LOCK=tmp / "run.lock", now=lambda: clock["t"],
            notify=lambda m: seen["messages"].append(m), ecbox_up=lambda: ecbox(week) if ecbox else True,
            run_seasonblend=fake_sb, run_tropics=fake_tr, log=lambda m: None, time=SimpleNamespace(sleep=fake_sleep),
            publish_and_commit=lambda cfg, init, sb_ok, tr_ok: seen.update(commit=(sb_ok, tr_ok)))
        saved = {k: getattr(W, k) for k in stand_ins}
        argv, password = sys.argv, os.environ.get("AIWQ_PASSWORD")
        try:
            for k, v in stand_ins.items():
                setattr(W, k, v)
            sys.argv = ["weekly_auto.py", "--init", INIT.isoformat()]
            os.environ["AIWQ_PASSWORD"] = "test"
            seen["exit"] = W.main()
        finally:
            for k, v in saved.items():
                setattr(W, k, v)
            sys.argv = argv
            os.environ.pop("AIWQ_PASSWORD")
            if password is not None:
                os.environ["AIWQ_PASSWORD"] = password
        seen["tropics_log"] = (week / "tropics" / "submission_log.json").read_text() if (week / "tropics" / "submission_log.json").exists() else None
        return seen


def by_hand(week, clock=None):
    """Both models uploaded by hand while the program waits."""
    (week / "submission_log.json").write_text(json.dumps([result(SB)]))
    (week / "tropics" / "submission_log.json").write_text(json.dumps(result(TR)))


# 1. The week of 24 Dec 2026: uploaded by hand while SeasonBlend waited for a run that came too late.
def late_run(week, clock):
    by_hand(week)
    clock["t"] = AFTER
    return False


s = run(seasonblend=late_run)
check(s["tropics"] == 0 and json.loads(s["tropics_log"]) == result(TR), "uploaded by hand during the wait: UtabiriTropics is not run again and its record is kept")
check(s["commit"] == (True, True) and s["exit"] == 0, "... and both models are reported as uploaded")

# 2. Uploaded by hand while ECBox was unreachable from this network.
s = run(ecbox=lambda week: by_hand(week) or False)
check(s["exit"] == 0 and s["seasonblend"] == s["tropics"] == 0 and not s["messages"], "uploaded by hand while ECBox is unreachable: stops quietly")


# 3. Uploaded by hand, then the late run arrives and replacing the files fails.
def failed_replacement(week, clock):
    by_hand(week)
    (week / "submission_log.json").write_text(json.dumps([result(SB), result(SB, ok=False)]))
    return True


s = run(seasonblend=failed_replacement)
check(s["commit"] == (True, True), "a failed attempt to replace the files does not undo the first upload")


# 4. Nothing uploaded and the deadline has passed: no attempt, and it is reported as not complete.
def too_late(week, clock):
    clock["t"] = AFTER
    return False


s = run(seasonblend=too_late)
check(s["tropics"] == 0 and s["commit"] == (False, False) and s["exit"] == 1, "past the deadline: UtabiriTropics is not tried and both are reported as not complete")


# 5. The normal week still works, and real failures are still reported.
def normal(week, clock):
    (week / "submission_log.json").write_text(json.dumps([result(SB)]))
    return True


s = run(seasonblend=normal)
check(s["seasonblend"] == s["tropics"] == 1 and s["commit"] == (True, True) and s["exit"] == 0, "normal week: both models are run and reported as uploaded")
s = run(seasonblend=normal, tropics_ok=False)
check(s["commit"] == (True, False) and s["exit"] == 1, "a failed UtabiriTropics upload is reported")
s = run(seasonblend=lambda week, clock: False)
check(s["tropics"] == 1 and s["commit"] == (False, True) and s["exit"] == 1, "a failed SeasonBlend run is reported and UtabiriTropics still runs")
s = run(sb_log=[result(SB)], tr_log=result(TR))
check(s["exit"] == 0 and s["seasonblend"] == s["tropics"] == 0 and s["commit"] is None, "already uploaded at the start: nothing to do")

# 6. The status shown in results/README.md follows the same rule.
with tempfile.TemporaryDirectory() as tmp:
    log = Path(tmp) / "submission_log.json"
    for tries, text in (([result(SB)], "(6/6 files)"), ([result(SB), result(SB, ok=False)], "(6/6 files)"),
                        ([result(SB, ok=False)], "(0/6 files)"), ([result(SB, ok=False), result(SB)], "(6/6 files)")):
        log.write_text(json.dumps(tries))
        check(text in R._status(Path(tmp)), f"results/README.md status after {len(tries)} attempt(s): {text}")

print("ALL WEEKLY-AUTO CHECKS PASSED" if not fails else f"{fails} CHECK(S) FAILED")
sys.exit(bool(fails))
