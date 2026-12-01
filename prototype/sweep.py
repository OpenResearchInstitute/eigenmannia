"""
Characterization sweeps for Eigenmannia (statement of work, Phase 1).

Each sweep varies one or two design knobs and writes one comma-separated (CSV)
table to results/sweeps/. All parameters not swept are the defaults in
notched_waveform.default_params(); every one of them is our assumption, not
the speaker's.

Sweeps:
  tolerance    passband tolerance x main-lobe zone K, at N = 256 and 512
  notch        notch width x notch position, at N = 512, K = 4
  length       pulse length N, for the ceiling-only design (no convex solve)
  ceiling      notch ceiling depth, for the ceiling-only design
  convergence  notch and sidelobe against projection passes (real-time budget)

Convex spectrum solves are slow (seconds to a minute each), so each distinct
(N, K, notch) design is solved once, in parallel, and reused.

Usage:
  python prototype/sweep.py                 # all sweeps
  python prototype/sweep.py tolerance notch # selected sweeps
"""

import csv
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

import notched_waveform as nw

OUTDIR = "results/sweeps"
ITERS = 2000
TOLERANCES_DB = [0, 1, 2, 3, 4, 6, 10, np.inf]


# ---------------------------------------------------------------- helpers
def params(**overrides):
    p = nw.default_params()
    p.update(overrides)
    return p


def evaluate(x, p, x_ref, **labels):
    """One table row: the labels that identify the design, then its metrics."""
    M = 2 * p["N"]
    row = dict(labels)
    row.update(nw.metrics(x, p, M))
    row["interference_gain_db"] = nw.interference_gain_db(x, x_ref, p, M)
    return row


def ceiling_design(p, x0, iters=ITERS):
    M = 2 * p["N"]
    mask = nw.tolerance_mask(p, M, np.ones(M), np.inf, p["notch_cap_db"])
    return nw.alternating_projections(*mask, p, x0, iters)


def convex_designs(p, g, x0, tol_db, iters=ITERS):
    """Exact-target realization, then the tolerance design warm-started from it."""
    M = 2 * p["N"]
    x_exact = nw.alternating_projections(*nw.exact_mask(g), p, x0, iters)
    if tol_db == 0:
        return x_exact, x_exact
    mask = nw.tolerance_mask(p, M, g, tol_db, p["notch_cap_db"])
    return x_exact, nw.alternating_projections(*mask, p, x_exact, iters)


def _solve(p):
    g, s, status, seconds = nw.convex_target(p, 2 * p["N"])
    return g, 20 * np.log10(s), status, seconds


def solve_all(param_sets):
    """Solve every convex design once, two at a time."""
    with Pool(min(2, os.cpu_count() or 1)) as pool:
        return pool.map(_solve, param_sets)


def write_csv(name, rows):
    os.makedirs(OUTDIR, exist_ok=True)
    path = f"{OUTDIR}/{name}.csv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    # a small sidecar file records which code and package versions made the table
    with open(f"{OUTDIR}/{name}.provenance.json", "w") as fh:
        json.dump(nw.provenance(), fh, indent=2)
        fh.write("\n")
    print(f"wrote {path} ({len(rows)} rows)", flush=True)


# ---------------------------------------------------------------- sweeps
def sweep_tolerance():
    sets = [params(N=N, K=K) for N in (256, 512) for K in (2, 4, 6, 8)]
    solved = solve_all(sets)
    rows = []
    for p, (g, opt_db, status, secs) in zip(sets, solved):
        x0 = nw.lfm(p)
        rows.append(evaluate(ceiling_design(p, x0), p, x0, design="ap_ceiling",
                             N=p["N"], K="", tol_db="", convex_opt_db="", solve_s=""))
        for tol in TOLERANCES_DB:
            _, x = convex_designs(p, g, x0, tol)
            rows.append(evaluate(x, p, x0, design="convex_tol", N=p["N"], K=p["K"],
                                 tol_db=tol, convex_opt_db=round(opt_db, 1),
                                 solve_s=round(secs, 1)))
    write_csv("tolerance", rows)


def sweep_notch():
    widths = (10e6, 25e6, 40e6)
    centers = (0.0, 30e6, 55e6)   # band center, our default, near the upper band edge
    sets = [params(N=512, K=4, notch_width=w, notch_center=c) for w in widths for c in centers]
    solved = solve_all(sets)
    rows = []
    for p, (g, opt_db, status, secs) in zip(sets, solved):
        x0 = nw.lfm(p)
        labels = dict(notch_width_mhz=p["notch_width"] / 1e6,
                      notch_center_mhz=p["notch_center"] / 1e6)
        rows.append(evaluate(ceiling_design(p, x0), p, x0, design="ap_ceiling", **labels,
                             convex_opt_db=""))
        x_exact, x_tol = convex_designs(p, g, x0, 6)
        rows.append(evaluate(x_exact, p, x0, design="convex", **labels,
                             convex_opt_db=round(opt_db, 1)))
        rows.append(evaluate(x_tol, p, x0, design="convex_tol_6dB", **labels,
                             convex_opt_db=round(opt_db, 1)))
    write_csv("notch", rows)


def sweep_length():
    rows = []
    for N in (128, 256, 512, 1024, 2048):
        p = params(N=N)
        x0 = nw.lfm(p)
        t0 = time.time()
        x = ceiling_design(p, x0)
        rows.append(evaluate(x, p, x0, design="ap_ceiling", N=N,
                             time_bandwidth=int(N * p["B"] / p["fs"]),
                             ap_s=round(time.time() - t0, 2)))
    write_csv("length", rows)


def sweep_ceiling():
    rows = []
    for N in (256, 512):
        for cap in (-30, -35, -40, -45, -50, -60, -80):
            p = params(N=N, notch_cap_db=cap)
            x0 = nw.lfm(p)
            rows.append(evaluate(ceiling_design(p, x0), p, x0, design="ap_ceiling",
                                 N=N, notch_cap_db=cap))
    write_csv("ceiling", rows)


def sweep_convergence():
    """The loop's only state is the waveform, so running it in chunks from the
    previous result is identical to one uninterrupted run."""
    checkpoints = [10, 25, 50, 100, 200, 500, 1000, 2000, 5000]
    p = params(N=512, K=4)
    M = 2 * p["N"]
    x0 = nw.lfm(p)
    (g, _, _, _), = solve_all([p])
    x_exact, _ = convex_designs(p, g, x0, 0)
    tol_mask = nw.tolerance_mask(p, M, g, 6, p["notch_cap_db"])
    ceil_mask = nw.tolerance_mask(p, M, np.ones(M), np.inf, p["notch_cap_db"])
    runs = {
        "ap_ceiling (cold, from chirp)": (ceil_mask, x0),
        "convex_tol_6dB (cold, from chirp)": (tol_mask, x0),
        "convex_tol_6dB (warm, from exact convex)": (tol_mask, x_exact),
    }
    rows = []
    for name, (mask, x) in runs.items():
        done = 0
        for c in checkpoints:
            x = nw.alternating_projections(*mask, p, x, c - done)
            done = c
            rows.append(evaluate(x, p, x0, design=name, passes=c))
    write_csv("convergence", rows)


def _band_rows(p, solved, **labels):
    """Exact convex realization, then the ceiling-only loop started from it
    (tolerance at infinity), the best combination found in the tolerance sweep."""
    g, opt_db, status, secs = solved
    x0 = nw.lfm(p)
    base = dict(labels, K=p["K"], convex_status=status, convex_opt_db=round(opt_db, 1),
                solve_s=round(secs, 1))
    if status != "optimal":
        return [dict(base, design="infeasible")]
    x_exact, x_ceil = convex_designs(p, g, x0, np.inf)
    return [evaluate(x_exact, p, x0, design="convex", **base),
            evaluate(x_ceil, p, x0, design="convex_then_ceiling", **base)]


def sweep_floor():
    """Passband floor in the convex step: does using the whole band cost sidelobes?"""
    floors = (None, -15, -10, -6, -3)
    sets = [params(N=512, K=K, passband_floor_db=fl) for K in (4, 8) for fl in floors]
    rows = []
    for p, solved in zip(sets, solve_all(sets)):
        rows += _band_rows(p, solved, floor_db="none" if p["passband_floor_db"] is None
                           else p["passband_floor_db"])
    write_csv("floor", rows)


def sweep_mainlobe():
    """Main-lobe mask, with and without a floor, for a center and an offset notch:
    what does a center notch really cost once the solver can see the shoulder?"""
    sets = [params(N=512, K=4, notch_center=c, mainlobe_mask=mask, passband_floor_db=fl)
            for c in (0.0, 30e6) for mask in (False, True) for fl in (None, -10)]
    rows = []
    for p, solved in zip(sets, solve_all(sets)):
        rows += _band_rows(p, solved, notch_center_mhz=p["notch_center"] / 1e6,
                           mainlobe_mask=p["mainlobe_mask"],
                           floor_db="none" if p["passband_floor_db"] is None
                           else p["passband_floor_db"])
    write_csv("mainlobe", rows)


SWEEPS = dict(tolerance=sweep_tolerance, notch=sweep_notch, length=sweep_length,
              ceiling=sweep_ceiling, convergence=sweep_convergence,
              floor=sweep_floor, mainlobe=sweep_mainlobe)

if __name__ == "__main__":
    chosen = sys.argv[1:] or list(SWEEPS)
    for name in chosen:
        t0 = time.time()
        SWEEPS[name]()
        print(f"{name}: {time.time() - t0:.0f} s", flush=True)
