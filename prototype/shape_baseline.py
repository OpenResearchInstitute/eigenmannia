"""
SHAPE baseline: spectrally constrained waveform design.

W. Rowe, P. Stoica and J. Li, "Spectrally constrained waveform design [SP Tips &
Tricks]," IEEE Signal Processing Magazine, vol. 31, no. 3, pp. 157-162, May 2014.
An independent Python port of the step-by-step algorithm box in that paper
(checked against the paper on November 30, 2026). The authors also published
MATLAB code (www.sal.ufl.edu/shape, per the paper); we did not use or see it, so
this port is a separate implementation that others can compare against theirs.

Problem (paper's eq. 2):
  minimize over x, z, alpha   || F^H x - alpha z ||^2
  subject to  |x_i|^2 = h_i              (envelope; h_i = 0 for listening time)
              g_i <= |z_i| <= f_i        (lower and upper spectral bounds)
F is the unitary DFT. Each iteration:
  1) z_i = u_i clipped in magnitude to [g_i, f_i], keeping its phase   (u = F^H x / alpha)
  2) alpha = z^H F^H x / ||z||^2
  3) v = alpha F z;  x_i = sqrt(h_i) v_i / |v_i|
  4) u = F^H x / alpha
until every |u_i| lies within [g_i, f_i], or the iteration limit.

Practical choices from the paper's "Practical issues" section:
  - The pulse sits in a longer frame of zeros (h_i = 0), which models listening
    time and makes the spectrum on the DFT grid the spectrum that matters.
  - Fitting to slightly tighter bounds helps meet the real ones. The paper uses an
    additive offset delta; we apply it in dB (offset_db), which is our choice.
  - Initialization matters; the paper's wideband radar example starts from a
    gapped linear FM chirp, which is our "jump over band" waveform.

How the bounds map to our problem: amplitudes are set relative to the level a
perfectly flat passband would have, sqrt(N / number of allowed bins), because the
unitary DFT preserves energy (N for N unit-modulus samples). Passband: within
+/- tol_db of that level (tol_db = inf leaves it free). Protected band: at most
notch_cap_db. Out of band: at most oob_db. These are the same mask settings as
our own ap_ceiling and convex_tol designs.
"""

import argparse
import csv
import json
import os

import numpy as np

import notched_waveform as nw


def bounds(p, M, tol_db, notch_cap_db, offset_db=0.0, shape=None):
    """Lower and upper amplitude bounds (g, f) on the M-point grid."""
    f_grid, inband, notch, allowed = nw.masks(p, M)
    level = np.sqrt(p["N"] / allowed.sum())
    if shape is None:
        a = np.full(M, level)
    else:
        a = np.sqrt(np.maximum(shape, 0) / shape[allowed].mean()) * level
    g = np.zeros(M)
    f = np.full(M, np.inf)
    if np.isfinite(tol_db):
        g[allowed] = a[allowed] * 10 ** (-tol_db / 20)
        f[allowed] = a[allowed] * 10 ** (tol_db / 20)
    f[notch & inband] = level * 10 ** (notch_cap_db / 20)
    f[~inband] = level * 10 ** (p["oob_db"] / 20)
    tighten = 10 ** (offset_db / 20)
    return g * tighten, f / tighten, g, f


def shape(p, x0, g_fit, f_fit, g_true, f_true, max_iters):
    """SHAPE iterations. Returns the length-N pulse and the iteration count used."""
    N = p["N"]
    M = len(g_fit)
    h = np.zeros(M)
    h[:N] = 1.0
    x = np.zeros(M, complex)
    x[:N] = x0
    alpha = 1.0
    u = np.fft.fft(x) / np.sqrt(M) / alpha
    for k in range(1, max_iters + 1):
        # 1) spectrum inside the bounds, keeping phase
        mag = np.abs(u)
        z = u * np.clip(mag, g_fit, f_fit) / np.maximum(mag, 1e-300)
        # 2) energy and phase scalar
        Fhx = np.fft.fft(x) / np.sqrt(M)
        alpha = np.vdot(z, Fhx) / np.vdot(z, z)
        # 3) time-domain sequence with the required envelope
        v = alpha * np.sqrt(M) * np.fft.ifft(z)
        x = np.sqrt(h) * np.exp(1j * np.angle(v))
        # 4) new spectrum estimate, and the paper's stopping test
        u = np.fft.fft(x) / np.sqrt(M) / alpha
        if np.all((np.abs(u) >= g_true) & (np.abs(u) <= f_true)):
            break
    return x[:N], k


def evaluate(x, p, x_ref, **labels):
    M = 2 * p["N"]
    row = dict(labels)
    row.update(nw.metrics(x, p, M))
    row["interference_gain_db"] = nw.interference_gain_db(x, x_ref, p, M)
    return row


def check(p):
    """Checks with known answers."""
    M = 2 * p["N"]
    x0 = nw.lfm(p)
    # 1) with no constraints, one iteration must return the starting waveform
    #    (up to a constant phase, which alpha absorbs)
    free = np.zeros(M), np.full(M, np.inf)
    x1, _ = shape(p, x0, *free, *free, 1)
    rot = np.vdot(x0, x1) / abs(np.vdot(x0, x1))
    print(f"check 1, unconstrained iteration returns the input: "
          f"max difference {np.max(np.abs(x1 - x0 * rot)):.1e}")
    # 2) envelope is exactly constant and the stopping test can succeed on a loose mask
    g, f, gt, ft = bounds(dict(p, oob_db=0.0), M, np.inf, 0.0)
    x2, k = shape(dict(p, oob_db=0.0), x0, g, f, gt, ft, 50)
    print(f"check 2, mask with every ceiling at 0 dB is met after {k} iteration(s); "
          f"envelope ripple {np.ptp(np.abs(x2)):.1e}")


def sweep(p, outdir, iters):
    M = 2 * p["N"]
    x_lfm = nw.lfm(p)
    g_cvx, *_ = nw.convex_target(p, M)
    x_cvx = nw.alternating_projections(*nw.exact_mask(g_cvx), p, x_lfm, iters)
    starts = {"chirp": x_lfm, "gapped chirp (paper's example)": nw.jump_lfm(p),
              "exact convex result": x_cvx}
    rows = []
    for start_name, x0 in starts.items():
        for tol, offset in ((np.inf, 0.0), (np.inf, 1.0), (6.0, 0.0)):
            g, f, gt, ft = bounds(p, M, tol, p["notch_cap_db"], offset)
            x, k = shape(p, x0, g, f, gt, ft, iters)
            rows.append(evaluate(x, p, x_lfm, design="shape", start=start_name,
                                 tol_db=tol, offset_db=offset, iterations=k, N=p["N"]))
            r = rows[-1]
            print(f"{start_name:31s} tol {str(tol):>4s} offset {offset} it {k:5d}  notch "
                  f"{r['notch_mean_db']:6.1f}/{r['notch_worst_db']:6.1f} PSL {r['psl_db']:6.1f} "
                  f"OOB {r['oob_mean_db']:6.1f} w {r['approx_3db_width_m']} m "
                  f"occ {r['passband_occupancy']}", flush=True)
    os.makedirs(outdir, exist_ok=True)
    path = f"{outdir}/shape_N{p['N']}.csv"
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
    ap.add_argument("--check", action="store_true", help="run checks only")
    ap.add_argument("--outdir", default="results/sweeps")
    a = ap.parse_args()
    p = nw.default_params()
    p["N"] = a.N
    if a.check:
        check(p)
    else:
        sweep(p, a.outdir, a.iters)
