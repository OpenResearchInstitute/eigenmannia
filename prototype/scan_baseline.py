"""
SCAN baseline: stopband cyclic algorithm new.

H. He, P. Stoica and J. Li, "Waveform design with stopband and correlation
constraints for cognitive radar," 2nd International Workshop on Cognitive
Information Processing (CIP), 2010, pp. 344-349. Implemented from equations
(2)-(13) of that paper (checked against the paper on November 30, 2026):

  minimize  J = lam * ||x~ - G alpha||^2 + (1 - lam) * ||F_2N^H [x; 0] - v||^2
  s.t. |x_n| = 1,  |v_p| = 1/sqrt(2)

  x~      : x zero-padded to the N~-point stopband grid
  F_K     : unitary K-point DFT matrix, [F]_kl = exp(+j 2 pi k l / K) / sqrt(K)
  S, G    : columns of F_N~ inside / outside the stopband Omega
  alpha   = G^H x~                                   (9)
  v       = exp(j arg(F_2N^H [x; 0])) / sqrt(2)      (10)
  c1      = first N elements of G alpha              (12)
  c2      = first N elements of F_2N v               (12)
  x       = exp(j arg(lam c1 + (1 - lam) c2))        (13)

With NumPy's FFT convention, F_K^H y = fft(y) / sqrt(K) and F_K y = sqrt(K) ifft(y).
G alpha is x~ with its stopband bins zeroed.

The paper initializes from random unimodular sequences and iterates until the
change in x is below a threshold (for example 1e-3); we run a fixed number of
passes and also try a chirp start.

Our stopband is everything outside the allowed passband: the protected band and
all out-of-band bins. SCAN's stopband is all-or-nothing, while our own designs
allow out-of-band emission at oob_db (-30 dB).

Checks (run with --check):
  lam = 0 is plain CAN, which should lower the integrated sidelobe level.
  lam = 1 is "zero the stopband, keep phase": our ceiling-only loop with an
  infinitely deep ceiling.
"""

import argparse
import csv
import json
import os

import numpy as np

import notched_waveform as nw


def stopband_mask(p, Ngrid):
    """True on bins SCAN must suppress: the protected band and out-of-band.
    (Our own designs allow out-of-band at -30 dB; SCAN's stopband is all-or-nothing.)"""
    f, inband, notch, allowed = nw.masks(p, Ngrid)
    return ~allowed


def scan(p, x0, lam, iters, grid_factor=2):
    N = p["N"]
    Ngrid = grid_factor * N
    stop = stopband_mask(p, Ngrid)
    x = x0.copy()
    for _ in range(iters):
        # (9), (12): G alpha is x~ with the stopband bins zeroed; keep the first N
        X = np.fft.fft(x, Ngrid)
        X[stop] = 0
        c1 = np.fft.ifft(X)[:N]
        # (10): v = exp(j arg(F_2N^H [x; 0])) / sqrt(2)
        v = np.exp(1j * np.angle(np.fft.fft(x, 2 * N))) / np.sqrt(2)
        # (12): c2 = first N elements of F_2N v
        c2 = np.sqrt(2 * N) * np.fft.ifft(v)[:N]
        # (13)
        x = np.exp(1j * np.angle(lam * c1 + (1 - lam) * c2))
    return x


def evaluate(x, p, x_ref, **labels):
    M = 2 * p["N"]
    row = dict(labels)
    row.update(nw.metrics(x, p, M))
    row["interference_gain_db"] = nw.interference_gain_db(x, x_ref, p, M)
    return row


def check(p):
    """Reconstruction checks with known answers."""
    rng = np.random.default_rng(0)
    N, M = p["N"], 2 * p["N"]
    x_rand = np.exp(2j * np.pi * rng.random(N))
    r = np.fft.ifft(np.abs(np.fft.fft(x_rand, M)) ** 2)[:N]
    isl_rand = 10 * np.log10(2 * np.sum(np.abs(r[1:]) ** 2) / np.abs(r[0]) ** 2)
    x_can = scan(p, x_rand, 0.0, 2000)
    r = np.fft.ifft(np.abs(np.fft.fft(x_can, M)) ** 2)[:N]
    isl_can = 10 * np.log10(2 * np.sum(np.abs(r[1:]) ** 2) / np.abs(r[0]) ** 2)
    print(f"check 1, lam = 0 is CAN: ISL over all lags, random start {isl_rand:.1f} dB -> {isl_can:.1f} dB")

    deep = dict(p, notch_cap_db=-300.0, oob_db=-300.0)
    x0 = nw.lfm(p)
    x_scan1 = scan(p, x0, 1.0, 300)
    lower, upper = nw.tolerance_mask(deep, M, np.ones(M), np.inf, -300.0)
    x_ceil = nw.alternating_projections(lower, upper, deep, x0, 300)
    print(f"check 2, lam = 1 equals ceiling-only with a -300 dB ceiling: "
          f"max sample difference {np.max(np.abs(x_scan1 - x_ceil)):.1e}")


def sweep(p, outdir, iters):
    x_lfm = nw.lfm(p)
    rng = np.random.default_rng(1)
    starts = {"chirp": x_lfm, "random": np.exp(2j * np.pi * rng.random(p["N"]))}
    rows = []
    for start_name, x0 in starts.items():
        for grid in (2, 10):
            for lam in (0.5, 0.7, 0.9, 0.97, 0.99, 0.999, 1.0):
                x = scan(p, x0, lam, iters, grid)
                rows.append(evaluate(x, p, x_lfm, design="scan", start=start_name,
                                     grid=f"{grid}N", lam=lam, N=p["N"]))
                print(f"{start_name:6s} grid {grid:2d}N lam {lam:<7} notch "
                      f"{rows[-1]['notch_mean_db']:6.1f}/{rows[-1]['notch_worst_db']:6.1f} "
                      f"PSL {rows[-1]['psl_db']:6.1f} ISL {rows[-1]['isl_db']:5.1f} "
                      f"OOB {rows[-1]['oob_mean_db']:6.1f} "
                      f"w {rows[-1]['approx_3db_width_m']} m occ {rows[-1]['passband_occupancy']}",
                      flush=True)
    os.makedirs(outdir, exist_ok=True)
    path = f"{outdir}/scan_N{p['N']}.csv"
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(path.replace(".csv", ".provenance.json"), "w") as fh:
        json.dump(nw.provenance(), fh, indent=2)
        fh.write("\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, default=512)
    ap.add_argument("--iters", type=int, default=2000)
    ap.add_argument("--check", action="store_true", help="run reconstruction checks only")
    ap.add_argument("--outdir", default="results/sweeps")
    a = ap.parse_args()
    p = nw.default_params()
    p["N"] = a.N
    if a.check:
        check(p)
    else:
        sweep(p, a.outdir, a.iters)
