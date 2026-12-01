"""
Reproducible versions of experiments recorded in docs/lab-notebook.md that were
first run as one-off scratch scripts on November 30, 2026.

  nudge       Is the jagged sidelobe-versus-tolerance curve chaotic? Start each run
              from the exact convex result plus a small random phase nudge and see
              how much the result scatters.
  starts      How much does the starting waveform matter for the ceiling-only loop?
              Chirp, exact convex result, and random phases.
  keyhole     Center notch: does rotating the chirp so its notch crossing falls at the
              pulse edges help? Also reports the lag where the peak sidelobe sits.

Writes one comma-separated (CSV) table per experiment to results/notebook/.

Usage (from the repository root):
  python prototype/notebook_experiments.py              # all
  python prototype/notebook_experiments.py nudge starts # selected
"""

import csv
import json
import os
import sys

import numpy as np

import notched_waveform as nw
import sweep

OUTDIR = "results/notebook"


def write_csv(name, rows):
    os.makedirs(OUTDIR, exist_ok=True)
    path = f"{OUTDIR}/{name}.csv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(path.replace(".csv", ".provenance.json"), "w") as fh:
        json.dump(nw.provenance(), fh, indent=2)
        fh.write("\n")
    print(f"wrote {path} ({len(rows)} rows)")


def peak_sidelobe_lag(x, p, M):
    """Lag (samples) where the peak sidelobe sits, using the metric's own definition:
    the maximum after the first local minimum of the autocorrelation."""
    P = np.abs(np.fft.fft(x, M)) ** 2
    r = np.abs(np.fft.ifft(P)[:p["N"]])
    r /= r[0]
    k = 1
    while k < p["N"] - 1 and r[k + 1] < r[k]:
        k += 1
    return int(k + np.argmax(r[k:]))


def exp_nudge():
    rng = np.random.default_rng(7)
    rows = []
    for K in (2, 4):
        p = sweep.params(N=256, K=K)
        M = 2 * p["N"]
        x0 = nw.lfm(p)
        g, *_ = nw.convex_target(p, M)
        x_exact = nw.alternating_projections(*nw.exact_mask(g), p, x0, 2000)
        for tol in (0, 1, 2, 3, 4, 6, 10, np.inf):
            mask = (nw.exact_mask(g) if tol == 0
                    else nw.tolerance_mask(p, M, g, tol, p["notch_cap_db"]))
            psl, notch = [], []
            for _ in range(6):
                start = x_exact * np.exp(1j * 0.05 * rng.standard_normal(p["N"]))
                m = nw.metrics(nw.alternating_projections(*mask, p, start, 2000), p, M)
                psl.append(m["psl_db"])
                notch.append(m["notch_mean_db"])
            rows.append(dict(N=p["N"], K=K, tol_db=tol, starts=6, nudge_rad_rms=0.05,
                             psl_min_db=min(psl), psl_max_db=max(psl),
                             notch_min_db=min(notch), notch_max_db=max(notch)))
            print(rows[-1], flush=True)
    write_csv("nudge", rows)


def exp_starts():
    p = sweep.params(N=512, K=4)
    M = 2 * p["N"]
    x_lfm = nw.lfm(p)
    g, *_ = nw.convex_target(p, M)
    x_exact = nw.alternating_projections(*nw.exact_mask(g), p, x_lfm, 2000)
    rng = np.random.default_rng(1)
    starts = {"chirp": x_lfm, "exact convex result": x_exact}
    for i in range(3):
        starts[f"random phases, seed {i}"] = np.exp(2j * np.pi * rng.random(p["N"]))
    rows = []
    for name, x0 in starts.items():
        m = nw.metrics(sweep.ceiling_design(p, x0), p, M)
        rows.append(dict(start=name, N=p["N"], notch_mean_db=m["notch_mean_db"],
                         notch_worst_db=m["notch_worst_db"], psl_db=m["psl_db"],
                         passband_occupancy=m["passband_occupancy"]))
        print(rows[-1], flush=True)
    write_csv("starts", rows)


def exp_keyhole():
    rows = []
    for center in (0.0, 30e6):
        p = sweep.params(N=512, K=4, notch_center=center)
        M = 2 * p["N"]
        g, opt_s, *_ = nw.convex_target(p, M)
        x_lfm = nw.lfm(p)
        starts = {"chirp (crosses the notch mid-pulse)": x_lfm,
                  "chirp rotated by N/2 (crossing at the pulse edges)": np.roll(x_lfm, p["N"] // 2),
                  "jump over band": nw.jump_lfm(p)}
        for name, x0 in starts.items():
            x_exact = nw.alternating_projections(*nw.exact_mask(g), p, x0, 2000)
            x_ceil = sweep.ceiling_design(p, x0)
            for design, x in (("exact convex", x_exact), ("ceiling only", x_ceil)):
                m = nw.metrics(x, p, M)
                rows.append(dict(notch_center_mhz=center / 1e6, start=name, design=design,
                                 convex_opt_db=round(20 * np.log10(opt_s), 1),
                                 notch_mean_db=m["notch_mean_db"], psl_db=m["psl_db"],
                                 psl_lag_samples=peak_sidelobe_lag(x, p, M)))
                print(rows[-1], flush=True)
    write_csv("keyhole", rows)


EXPERIMENTS = dict(nudge=exp_nudge, starts=exp_starts, keyhole=exp_keyhole)

if __name__ == "__main__":
    for name in sys.argv[1:] or list(EXPERIMENTS):
        EXPERIMENTS[name]()
