#!/usr/bin/env python3
"""Unattended weekly submission of both UtabiriBora models (run by Windows Task Scheduler).

For the current Thursday initialisation it:
  1. stops at once if both models are already submitted and confirmed (so the Sunday backup is harmless);
     this is checked again before each model, because files may be uploaded by hand while it waits;
  2. waits for ECBox to be reachable (until 30 min before the Sunday 23:59 UTC deadline);
  3. SeasonBlend: `run.py weekly` (fetch, refit, forecast, cross-check, upload; nothing is uploaded if the
     cross-check fails), waiting for the ECMWF run on dynamical.org if needed;
  4. UtabiriTropics: forecast, package checks, upload and confirmation (as in aiwq/tropics.py);
  5. copies the results into results/ and commits them (push is tried, a failure is only logged);
  6. shows a Windows message with the outcome and appends it to outputs/auto_runs.log.

    .venv\\Scripts\\python.exe scripts\\weekly_auto.py            # the real thing
    .venv\\Scripts\\python.exe scripts\\weekly_auto.py --dry-run  # build and check only, no upload, no Git

The password is read from AIWQ_PASSWORD (user environment variable), as everywhere else.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from aiwq.config import load_config  # noqa: E402
from aiwq.dates import latest_thursday, submission_deadline, ymd  # noqa: E402

PY = sys.executable
TROPICS_MODEL = "UtabiriTropics"
RUNLOG = ROOT / "outputs" / "auto_runs.log"
LOCK = ROOT / "outputs" / "auto_run.lock"


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def log(msg: str) -> None:
    line = f"[{now():%Y-%m-%d %H:%M:%SZ}] {msg}"
    print(line, flush=True)
    RUNLOG.parent.mkdir(parents=True, exist_ok=True)
    with open(RUNLOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def notify(msg: str) -> None:
    try:
        subprocess.run(["msg", "*", "/TIME:86400", f"AI Weather Quest: {msg}"], timeout=30, check=False)
    except Exception:  # noqa: BLE001
        pass


def ecbox_up() -> bool:
    import requests

    try:
        requests.get("https://sites.ecmwf.int/ecbox/AI_Weather_Quest/", timeout=20)
        return True
    except Exception:  # noqa: BLE001
        return False


def attempts(path: Path, n: int) -> list[bool]:
    """For each upload attempt in the log, oldest first: were all n files submitted and confirmed?"""
    if not path.exists():
        return []
    data = json.loads(path.read_text())
    res = [a.get("results", {}) for a in (data if isinstance(data, list) else [data])]
    return [len(r) == n and all(v == "submitted" for v in r.values()) for r in res]


def all_submitted(path: Path, n: int) -> bool:
    """True once all n files are on ECBox; a later attempt to replace them that fails does not undo that."""
    return any(attempts(path, n))


def take_lock() -> bool:
    if LOCK.exists():
        try:
            pid = int(LOCK.read_text().strip())
            out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True).stdout
            if str(pid) in out:
                return False
        except Exception:  # noqa: BLE001
            pass
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    LOCK.write_text(str(os.getpid()))
    return True


def run_seasonblend(init: dt.date, deadline: dt.datetime, dry: bool) -> bool:
    hours_left = (deadline - now()).total_seconds() / 3600
    args = [PY, "run.py", "weekly", "--init", init.isoformat(),
            "--wait-hours", f"{max(0.0, hours_left - 2.0):.1f}"]
    if hours_left < 2.5:
        args.append("--skip-fit")  # a refit takes ~30 min; keep last week's parameters when time is short
    if dry:
        args.append("--no-submit")
    log("SeasonBlend: " + " ".join(args[1:]))
    with open(ROOT / "outputs" / f"auto_seasonblend_{ymd(init)}.log", "a", encoding="utf-8") as f:
        rc = subprocess.call(args, stdout=f, stderr=subprocess.STDOUT)
    log(f"SeasonBlend: exit code {rc}")
    return rc == 0


def run_tropics(cfg, init: dt.date, dry: bool) -> bool:
    import numpy as np
    import xarray as xr

    from aiwq import tropics as T

    try:
        fc = T.make_forecast(cfg, init, T.TropicsSettings(), log=log)
        paths = T.write_files(cfg, init, fc, TROPICS_MODEL, log=log)
        for (var, p, arr), path in zip(T.files_for(fc), paths):
            if not np.array_equal(np.asarray(arr, float), xr.open_dataarray(path).values):
                raise RuntimeError(f"{path.name} differs from the forecast")
        try:
            from scripts.tropics_plots import quicklook

            quicklook(cfg.output_dir / ymd(init) / "tropics")
        except Exception as e:  # noqa: BLE001
            log(f"UtabiriTropics: quick-look skipped ({e})")
        if dry:
            log("UtabiriTropics: files written and checked (dry run, not uploaded)")
            return True
        res = T.submit(cfg, init, fc, TROPICS_MODEL, log=log)
        out = cfg.output_dir / ymd(init) / "tropics" / "submission_log.json"
        out.write_text(json.dumps({"time_utc": f"{now():%Y-%m-%dT%H:%MZ}", "results": res}))
        ok = all(v == "submitted" for v in res.values())
        log(f"UtabiriTropics: {res}")
        return ok
    except Exception as e:  # noqa: BLE001
        log(f"UtabiriTropics: FAILED: {type(e).__name__}: {e}")
        return False


def publish_and_commit(cfg, init: dt.date, sb_ok: bool, tr_ok: bool) -> None:
    d = ymd(init)
    src = cfg.output_dir / d / "tropics"
    dst = cfg.results_dir / d / "tropics"
    if src.exists():
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                shutil.copy2(f, dst / f.name)
    msg = (f"Week of {init:%d %b %Y} init (automatic run): SeasonBlend "
           f"{'6/6 uploaded and confirmed' if sb_ok else 'NOT complete'}, UtabiriTropics "
           f"{'4/4 uploaded and confirmed' if tr_ok else 'NOT complete'}")
    subprocess.call(["git", "add", "results"])
    if subprocess.call(["git", "diff", "--cached", "--quiet"]) != 0:
        subprocess.call(["git", "commit", "-q", "-m", msg])
        rc = subprocess.call(["git", "push", "-q"], timeout=300)
        log("Git: committed" + (" and pushed" if rc == 0 else "; push failed (push by hand later)"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="build and check both models; no upload, no Git")
    ap.add_argument("--init", help="initialisation date (default: latest Thursday)")
    args = ap.parse_args()

    cfg = load_config()
    init = dt.date.fromisoformat(args.init) if args.init else latest_thursday()
    deadline = submission_deadline(init)
    d = ymd(init)
    sb_log = cfg.output_dir / d / "submission_log.json"
    tr_log = cfg.output_dir / d / "tropics" / "submission_log.json"
    log(f"=== automatic run for {init} (deadline {deadline:%a %d %b %H:%M} UTC){' DRY RUN' if args.dry_run else ''}")

    if not take_lock():
        log("Another automatic run is still working; this one stops.")
        return 0
    try:
        def sb_done() -> bool:
            return all_submitted(sb_log, 6) and not args.dry_run

        def tr_done() -> bool:
            return all_submitted(tr_log, 4) and not args.dry_run

        if sb_done() and tr_done():
            log("Both models are already submitted and confirmed; nothing to do.")
            return 0
        if now() > deadline:
            log("The submission window has closed.")
            notify(f"week {d} was NOT submitted before the deadline")
            return 1
        if not os.environ.get("AIWQ_PASSWORD"):
            log("AIWQ_PASSWORD is not set; stopping.")
            notify("AIWQ_PASSWORD is not set; nothing submitted")
            return 1

        while not ecbox_up():
            if sb_done() and tr_done():
                log("Both models were uploaded by hand in the meantime; nothing to do.")
                return 0
            if now() > deadline - dt.timedelta(minutes=30):
                log("ECBox still unreachable 30 min before the deadline; nothing uploaded.")
                notify(f"ECBox is down; week {d} NOT submitted. Email the files to the organisers.")
                return 1
            log("ECBox not reachable; trying again in 10 min")
            time.sleep(600)

        miss = cfg.obs_dir / "missing.json"  # forget downloads that failed while ECBox was down
        if miss.exists():
            miss.write_text("{}")

        # Look at the logs again before each model: SeasonBlend can wait many hours for the ECMWF run.
        sb_ok = sb_done() or run_seasonblend(init, deadline, args.dry_run)
        if tr_done():
            log("UtabiriTropics: already submitted and confirmed")
            tr_ok = True
        elif now() > deadline and not args.dry_run:
            log("UtabiriTropics: the submission window has closed; not uploaded")
            tr_ok = False
        else:
            tr_ok = run_tropics(cfg, init, args.dry_run)
        if not args.dry_run:
            sb_ok = sb_done()
            if sb_ok and not attempts(sb_log, 6)[-1]:
                log("SeasonBlend: the files uploaded first count; a later attempt to replace them failed")
            publish_and_commit(cfg, init, sb_ok, tr_ok)
        outcome = (f"week {d}: SeasonBlend {'OK' if sb_ok else 'FAILED'}, "
                   f"UtabiriTropics {'OK' if tr_ok else 'FAILED'}{' (dry run)' if args.dry_run else ''}")
        log(outcome)
        if not args.dry_run:
            notify(outcome + ("" if sb_ok and tr_ok else ". Check outputs/auto_runs.log"))
        return 0 if sb_ok and tr_ok else 1
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
