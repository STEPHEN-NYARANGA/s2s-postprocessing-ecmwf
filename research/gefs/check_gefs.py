"""Small check of gefs_weekly.py on a few real fields (about 5 MB)."""
import datetime as dt, sys, time
import numpy as np
import gefs_weekly as g

ok = lambda name, x: (print(("ok   " if x else "FAIL ") + name), bad.append(name) if not x else None)
bad = []
one = np.ones((361, 720)); ok("a constant field stays constant", np.allclose(g.to_1p5(one), 1))
lat = 90 - 0.5 * np.arange(361); lon = 0.5 * np.arange(720)
f = np.sin(np.deg2rad(lat))[:, None] + np.cos(np.deg2rad(lat))[:, None] * np.cos(np.deg2rad(lon))[None]
LA, LO = 90 - 1.5 * np.arange(121), 1.5 * np.arange(240)
F = np.sin(np.deg2rad(LA))[:, None] + np.cos(np.deg2rad(LA))[:, None] * np.cos(np.deg2rad(LO))[None]
e = np.abs(g.to_1p5(f) - F)  # the area weighting shifts a box slightly near the poles, so test 81N to 81S
ok("a smooth field lands on the right points", e[6:-6].max() < 5e-4)
r = np.random.default_rng(0).gamma(1, 30, (31, 121, 240)); p = g.pack(r, 0.1)
ok("packing keeps the sorted members", np.abs(g.unpack(p["low"], p["up"], 0.1) - np.sort(r, 0)).max() < 0.051)
d = dt.date(2026, 1, 1); t = time.time(); a = {h: g.field(d, "gec00", h, ("tas", "mslp", "pr")) for h in (438, 600)}
print(f"     two steps read in {time.time() - t:.0f} s")
x = a[600]; w = np.cos(np.deg2rad(LA))
for v, lo, hi in (("tas", 284, 290), ("mslp", 100900, 101400), ("pr", 0.5, 1.0)):
    m = np.average(x[v].mean(1), weights=w); ok(f"global mean {v} = {m:.2f}", lo < m < hi)
pt = lambda la, lo: x["tas"][int(round((90 - la) / 1.5)), int(round((lo % 360) / 1.5))] - 273.15
print(f"     2 m temperature: Sahara {pt(24, 10.5):.0f}, central Antarctica {pt(-81, 90):.0f}, Siberia {pt(64.5, 126):.0f}, Congo {pt(0, 22.5):.0f} C")
ok("cold and warm places are where they should be", pt(-81, 90) < -10 and pt(64.5, 126) < -15 and pt(0, 22.5) > 15 and pt(24, 10.5) > 2)
sys.exit(bool(bad))
