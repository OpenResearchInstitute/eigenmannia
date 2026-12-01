"""
Figures and numbers for docs/how-it-works.md.

Compares three waveforms at N = 512 (default parameters otherwise):
  plain chirp, chirp that jumps over the protected band, and the ceiling-only
  alternating-projection design started from the chirp.

Writes:
  docs/figures/unit-circle.png             first samples of the chirp on the unit circle
  docs/figures/instantaneous-frequency.png frequency at each moment of the pulse
  docs/figures/spectra.png                 power spectrum of each waveform
and prints every number quoted in how-it-works.md.

Usage (from the repository root):  python prototype/explain_figures.py
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import notched_waveform as nw

OUT = "docs/figures"
COLORS = ["#257de0", "#f47230", "#00b894"]
STYLES = ["-", "--", ":"]          # line style carries identity too, not color alone
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def style(ax, title, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED)


def turn_per_sample_deg(x):
    """Angle the dial turns from each sample to the next, in degrees."""
    return np.degrees(np.angle(x[1:] * np.conj(x[:-1])))


def main():
    p = nw.default_params()
    p["N"] = 512
    M, fs = 2 * p["N"], p["fs"]
    f_lo = p["notch_center"] - p["notch_width"] / 2
    f_hi = p["notch_center"] + p["notch_width"] / 2
    x_lfm = nw.lfm(p)
    lower, upper = nw.tolerance_mask(p, M, np.ones(M), np.inf, p["notch_cap_db"])
    waves = {
        "Plain chirp": x_lfm,
        "Chirp that jumps over the band": nw.jump_lfm(p),
        "Designed (ceiling-only loop)": nw.alternating_projections(lower, upper, p, x_lfm,
                                                                    p["ap_iters"]),
    }
    os.makedirs(OUT, exist_ok=True)

    # ---- numbers quoted in the document
    print(f"pulse {p['N']} samples = {p['N'] / fs * 1e6:.2f} us; "
          f"tick = {1 / fs * 1e9:.2f} ns; resolution c/2B = {3e8 / (2 * p['B']):.1f} m")
    print(f"protected band {f_lo / 1e6:+.1f} to {f_hi / 1e6:+.1f} MHz = turns of "
          f"{f_lo / fs * 360:.1f} to {f_hi / fs * 360:.1f} degrees per sample")
    x = x_lfm
    step = turn_per_sample_deg(x)
    print("plain chirp samples: n, I, Q, magnitude, angle, turn to next, frequency")
    for n in (0, 1, 2, 3, 256, 510):
        print(f"  {n:3d} {x[n].real:7.3f} {x[n].imag:7.3f} {abs(x[n]):5.3f} "
              f"{np.degrees(np.angle(x[n])):7.1f} {step[n]:7.2f} {step[n] / 360 * fs / 1e6:7.1f}")
    print(f"  turn grows by {np.mean(np.diff(step)):.4f} degrees per sample")
    for name, w in waves.items():
        m = nw.metrics(w, p, M)
        s = turn_per_sample_deg(w)
        inside = np.mean((s > f_lo / fs * 360) & (s < f_hi / fs * 360))
        print(f"{name}: notch mean {m['notch_mean_db']} dB, peak sidelobe {m['psl_db']} dB, "
              f"amplitude {np.abs(w).min():.6f} to {np.abs(w).max():.6f}, "
              f"share of turns in the forbidden range {inside:.3f}")
    s = turn_per_sample_deg(waves["Designed (ceiling-only loop)"])
    print("designed waveform, turns for samples 340 to 360:", np.round(s[340:361]).astype(int).tolist())

    # ---- figure 1: unit circle
    fig, ax = plt.subplots(figsize=(5, 5))
    th = np.linspace(0, 2 * np.pi, 361)
    ax.plot(np.cos(th), np.sin(th), color=GRID, lw=1.5)
    for n in range(4):
        ax.plot(x[n].real, x[n].imag, "o", ms=9, color=COLORS[0])
        ax.annotate(f"n = {n}", (x[n].real, x[n].imag), textcoords="offset points",
                    xytext=(8, 6), fontsize=9, color=INK)
    ax.set_aspect("equal")
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(-1.4, 1.4)
    style(ax, "First four samples of the chirp: all on the unit circle", "I", "Q")
    fig.tight_layout()
    fig.savefig(f"{OUT}/unit-circle.png", dpi=130)
    plt.close(fig)

    # ---- figure 2: instantaneous frequency (smoothed over 9 samples)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    t_us = (np.arange(p["N"] - 1) + 0.5) / fs * 1e6
    kernel = np.ones(9) / 9
    ax.axhspan(f_lo / 1e6, f_hi / 1e6, color="#f2a600", alpha=0.18, lw=0)
    ax.annotate("protected band", (0.05, f_hi / 1e6 - 6), fontsize=9, color=MUTED)
    for (name, w), c, ls in zip(waves.items(), COLORS, STYLES):
        f_mhz = turn_per_sample_deg(w) / 360 * fs / 1e6
        smooth = np.convolve(f_mhz, kernel, mode="valid")
        ax.plot(t_us[4:-4], smooth, color=c, ls=ls, lw=2, label=name)
    style(ax, "Frequency at each moment of the pulse (9-sample average); amplitude is 1 throughout",
          "Time within the pulse (µs)", "Frequency (MHz)")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(f"{OUT}/instantaneous-frequency.png", dpi=130)
    plt.close(fig)

    # ---- figure 3: spectra
    fig, ax = plt.subplots(figsize=(9, 4.8))
    f = np.fft.fftshift(nw.freq_grid(M, fs)) / 1e6
    _, _, _, allowed = nw.masks(p, M)
    ax.axvspan(f_lo / 1e6, f_hi / 1e6, color="#f2a600", alpha=0.18, lw=0)
    for (name, w), c, ls in zip(waves.items(), COLORS, STYLES):
        P = np.abs(np.fft.fft(w, M)) ** 2
        P_db = 10 * np.log10(np.fft.fftshift(P) / P[allowed].mean() + 1e-12)
        ax.plot(f, P_db, color=c, ls=ls, lw=1.5, label=name)
    ax.set_ylim(-60, 12)
    style(ax, "Power spectrum, relative to the mean of the allowed band",
          "Frequency (MHz)", "Power (dB)")
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    fig.tight_layout()
    fig.savefig(f"{OUT}/spectra.png", dpi=130)
    plt.close(fig)
    print(f"wrote {OUT}/unit-circle.png, instantaneous-frequency.png, spectra.png")


if __name__ == "__main__":
    main()
