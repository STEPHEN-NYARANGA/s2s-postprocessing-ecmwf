"""Reduce NOAA GEFS 35-day ensemble runs to weekly means on the 1.5 degree competition grid.

Source: NOAA GEFS (31 members, 00 UTC, 0.5 degree) from the NOAA Open Data bucket
noaa-gefs-pds. Only the needed fields are read, with HTTP range requests, about 1 GB per run.
No password or key is used. Research only: nothing here submits a forecast.

Definitions follow aiwq/ens.py: day 1 is the Thursday of initialisation, window 1 is days
19-25 (hours 432-600) and window 2 is days 26-32 (hours 600-768).
  tas, mslp : mean of the 6-hourly values, the first and last with half weight (K, Pa)
  pr        : sum of the 6-hour amounts (mm per week)
A 1.5 degree value is the mean of the 0.5 degree values in its box, weighted by area.

    python gefs_weekly.py OUT_DIR 2026-01-01 2026-01-08 ...

writes per run  stats_YYYYMMDD.npz    ensemble mean and standard deviation
                members_YYYYMMDD.npz  the members, sorted at each grid point (see unpack())
"""
from __future__ import annotations

import datetime as dt
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

URL = "https://noaa-gefs-pds.s3.amazonaws.com/gefs.{d:%Y%m%d}/00/atmos/pgrb2ap5/{m}.t00z.pgrb2a.0p50.f{h:03d}"
MEMBERS = ["gec00"] + [f"gep{k:02d}" for k in range(1, 31)]
HOURS = {1: range(432, 601, 6), 2: range(600, 769, 6)}
KEYS = {"tas": ":TMP:2 m above ground:", "mslp": ":PRMSL:mean sea level:", "pr": ":APCP:surface:"}
LIMITS = {"tas": (170.0, 340.0), "mslp": (85000.0, 111000.0), "pr": (-0.01, 1500.0)}
STEP = {"tas": 0.05, "mslp": 10.0, "pr": 0.1}  # rounding of the saved members
_local = threading.local()


def http(url: str, start: int | None = None, end: int | None = None, tries: int = 6) -> bytes:
    import urllib3

    if not hasattr(_local, "pool"):
        _local.pool = urllib3.PoolManager(maxsize=2, timeout=urllib3.Timeout(connect=10, read=60), retries=False)
    headers = {} if start is None else {"Range": f"bytes={start}-{'' if end is None else end}"}
    for k in range(tries):
        try:
            r = _local.pool.request("GET", url, headers=headers)
            if r.status == (200 if start is None else 206):
                if end is not None and len(r.data) != end - start + 1:
                    raise IOError(f"short read, {len(r.data)} bytes")
                return r.data
            if r.status == 404:
                raise FileNotFoundError(url)
            raise IOError(f"HTTP {r.status}")
        except FileNotFoundError:
            raise
        except Exception as e:
            if k == tries - 1:
                raise IOError(f"{url}: {e}") from e
            time.sleep(1.5 * 2 ** k)


def find_messages(idx: str, hour: int, want) -> dict:
    """Byte range of each wanted field, after checking the forecast hour it is labelled with."""
    lines = [x.split(":") for x in idx.splitlines() if x.strip()]
    out = {}
    for i, f in enumerate(lines):
        text = ":" + ":".join(f[3:]) + ":"
        for var in want:
            if KEYS[var] in text:
                label = f"{hour - 6}-{hour} hour acc fcst" if var == "pr" else f"{hour} hour fcst"
                if f[5] != label:
                    continue
                if var in out:
                    raise ValueError(f"{var} found twice at hour {hour}")
                out[var] = (int(f[1]), int(lines[i + 1][1]) - 1 if i + 1 < len(lines) else None)
    missing = set(want) - set(out)
    if missing:
        raise ValueError(f"hour {hour}: {sorted(missing)} not in the index")
    return out


def decode(buf: bytes) -> np.ndarray:
    """One GRIB message -> (361, 720), latitude 90 to -90, longitude 0 to 359.5."""
    import gribberish

    msg = gribberish.parse_grib_message(buf, 0)
    lat, lon = (np.asarray(x) for x in msg.metadata.latlng())
    a = np.asarray(gribberish.parse_grib_array(buf, 0), dtype=np.float64).reshape(361, 720)
    lat, lon = np.unique(lat.round(3)), np.unique((lon % 360).round(3))
    if lat.size != 361 or lon.size != 720 or lat[0] != -90 or lon[0] != 0:
        raise ValueError("unexpected grid")
    return a


def _box_weights() -> np.ndarray:
    """(121, 361) matrix: area-weighted mean of the 0.5 degree rows inside each 1.5 degree box."""
    lat = 90 - 0.5 * np.arange(361)
    edge = lambda c, h: np.sin(np.deg2rad(np.clip(c + h, -90, 90))) - np.sin(np.deg2rad(np.clip(c - h, -90, 90)))
    M = np.zeros((121, 361))
    for j in range(121):
        for k in (3 * j - 1, 3 * j, 3 * j + 1):
            if 0 <= k <= 360:
                M[j, k] = edge(lat[k], 0.25)
    return M / M.sum(axis=1, keepdims=True)


ROWS = _box_weights()


def to_1p5(a: np.ndarray) -> np.ndarray:
    b = (np.roll(a, 1, axis=1) + a + np.roll(a, -1, axis=1))[:, ::3] / 3.0
    return ROWS @ b


def field(init: dt.date, member: str, hour: int, want) -> dict:
    url = URL.format(d=init, m=member, h=hour)
    pos = find_messages(http(url + ".idx").decode(), hour, want)
    out = {}
    for var, (a, b) in pos.items():
        x = decode(http(url, a, b))
        lo, hi = LIMITS[var]
        if not (np.isfinite(x).all() and x.min() >= lo and x.max() <= hi):
            raise ValueError(f"{init} {member} f{hour} {var}: values {np.nanmin(x)} to {np.nanmax(x)}")
        out[var] = to_1p5(x)
    return out


def weekly_member(init: dt.date, member: str, pool) -> dict:
    """{(var, window): (121, 240)} for one member."""
    hours = range(432, 769, 6)
    jobs = {h: pool.submit(field, init, member, h, ("tas", "mslp") if h == 432 else ("tas", "mslp", "pr")) for h in hours}
    got = {h: j.result() for h, j in jobs.items()}
    out = {}
    for w, hs in HOURS.items():
        hs = list(hs)
        wt = np.ones(len(hs)); wt[0] = wt[-1] = 0.5; wt /= wt.sum()
        for var in ("tas", "mslp"):
            out[var, w] = sum(c * got[h][var] for c, h in zip(wt, hs))
        out["pr", w] = np.maximum(sum(got[h]["pr"] for h in hs[1:]), 0.0)
    return out


def pack(X: np.ndarray, step: float) -> dict:
    """Members (M, ny, nx) sorted at each point; saved as the lowest value and the M-1 steps up."""
    q = np.rint(np.sort(X, axis=0) / step).astype(np.int32)
    d = np.diff(q, axis=0)
    return {"low": q[0], "up": d.astype(np.uint16 if d.max() > 255 else np.uint8)}


def unpack(low: np.ndarray, up: np.ndarray, step: float) -> np.ndarray:
    return (np.concatenate([low[None], up]).cumsum(axis=0, dtype=np.int64) * step).astype(np.float32)


def run(init: dt.date, out: Path, threads: int = 48) -> None:
    t0 = time.time()
    with ThreadPoolExecutor(threads) as pool, ThreadPoolExecutor(6) as outer:
        res = list(outer.map(lambda m: weekly_member(init, m, pool), MEMBERS))
    stats, mem = {}, {}
    for key in res[0]:
        X = np.stack([r[key] for r in res]); name = f"{key[0]}_{key[1]}"
        stats[name + "_mean"] = X.mean(axis=0).astype(np.float32)
        stats[name + "_sd"] = X.std(axis=0, ddof=1).astype(np.float32)
        for k, v in pack(X, STEP[key[0]]).items():
            mem[f"{name}_{k}"] = v
        assert np.abs(unpack(mem[name + "_low"], mem[name + "_up"], STEP[key[0]]) - np.sort(X, axis=0)).max() <= 0.51 * STEP[key[0]] + 0.01
    np.savez_compressed(out / f"stats_{init:%Y%m%d}.npz", **stats)
    np.savez_compressed(out / f"members_{init:%Y%m%d}.npz", **mem)
    size = sum((out / f"{k}_{init:%Y%m%d}.npz").stat().st_size for k in ("stats", "members")) / 1e6
    print(f"{init}: {len(res)} members in {time.time() - t0:.0f} s, {size:.1f} MB saved, "
          f"global mean tas {np.average(stats['tas_1_mean'].mean(1), weights=np.cos(np.deg2rad(np.linspace(90, -90, 121)))):.2f} K", flush=True)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); failed = []
    for d in map(dt.date.fromisoformat, sys.argv[2:]):
        try:
            run(d, out)
        except Exception as e:  # a missing run must not stop the others; it is listed at the end
            print(f"{d}: FAILED, {type(e).__name__}: {e}", flush=True); failed.append(str(d))
    if failed:
        print("Not done:", " ".join(failed)); sys.exit(1)
