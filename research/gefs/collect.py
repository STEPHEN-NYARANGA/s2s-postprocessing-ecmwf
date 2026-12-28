"""Put the ensemble means of every reduced run in one small file (int16; 0.01 K, 2 Pa, 0.05 mm)."""
import sys
from pathlib import Path
import numpy as np

files = sorted(Path(sys.argv[1]).rglob("stats_*.npz")); runs = [f.stem[6:] for f in files]
assert runs and len(set(runs)) == len(runs)
out = {"runs": np.array(runs)}
for v, step, off in (("tas", 0.01, 260.0), ("mslp", 2.0, 100000.0), ("pr", 0.05, 0.0)):
    for w in (1, 2):
        q = np.stack([np.rint((np.load(f)[f"{v}_{w}_mean"].astype(np.float64) - off) / step) for f in files])
        assert np.isfinite(q).all() and np.abs(q).max() < 32767, (v, w, np.abs(q).max())
        out[f"{v}_{w}"] = q.astype(np.int16)
np.savez_compressed(sys.argv[2], **out, step=np.array([0.01, 2.0, 0.05]), offset=np.array([260.0, 100000.0, 0.0]))
print(len(runs), "runs,", round(Path(sys.argv[2]).stat().st_size / 1e6, 1), "MB")
