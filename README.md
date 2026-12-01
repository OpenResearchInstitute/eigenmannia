# Eigenmannia: Notched Constant-Envelope Waveforms

An open-source, independent reconstruction of spectrally notched, constant-envelope
radar waveform design, with the goal of running it in real time on Open Research
Institute (ORI) field-programmable gate array (FPGA) development boards.

## Where this came from

On November 21, 2026, at the Radio Club of America (RCA) Technical Symposium in
New York, Spencer Markowitz presented "Optimal Waveform Design in the Presence of
Interference" (slide footer: "Spectral notching for chirp waveforms"). The talk
showed how to design a wideband radar waveform that:

1. keeps its transmitted spectrum about 30 dB down in protected bands where other
   users operate,
2. keeps range sidelobes low, so small targets are not hidden next to large ones,
3. keeps a narrow main lobe (about 1 m range resolution from 150 MHz of bandwidth), and
4. keeps a constant envelope, for maximum energy on target from a saturated amplifier.

This repository is **not** the speaker's code and does not claim to represent his
results. It is our interpretation of the methodology as we heard it, written so that
it can be checked, improved and, we hope, useful to him and to others. Parameters he
did not state are marked as assumptions in the code.

## Our interpretation of the method

**The problem with the obvious approaches** (as presented):

- A linear FM chirp has a sinc-shaped range response. A window lowers the sidelobes
  but widens the main lobe.
- A strong narrowband user inside the band raises the sidelobe floor and hides weaker
  targets.
- Jumping the chirp over a protected band creates sharp transitions that spread energy
  everywhere, giving only about 8 dB of attenuation.

**Method 1: alternating projections.** Alternate between two constraints until the
notch target is met:

1. FFT, set the spectral magnitude to the desired notched shape, keep the phase.
2. Inverse FFT, set the time-domain magnitude to a constant, keep the phase.

Stop on step 2, so the transmitted waveform is exactly constant envelope. This reaches
the notch, but says nothing about the autocorrelation, so the range sidelobes suffer.

**Method 2: design the spectrum for the autocorrelation you want.** The power
spectral density g and the autocorrelation r are a Fourier pair, so constraints on
both are linear in g and the design problem is convex:

- minimize the peak sidelobe level s
- subject to r = IDFT(g), r₀ = 1, |r_m| ≤ s outside a main-lobe zone of half-width K,
  r_m = 0 beyond the pulse length, g ≥ 0, and g at or below the notch level in
  protected bands.

Then realize g with a constant envelope using the alternating projections of method 1.

**"Spoiling"** (widening K) lets the optimizer trade resolution for lower sidelobes in
the best possible way: the optimal version of choosing a window.

**Reported result** (speaker's claim, not reproduced yet): with a matched receiver,
the notched link survives 19 dB more interference.

**What we still have to guess:** frequency-grid oversampling, main-lobe zone width,
initialization, stopping rule, and how the 19 dB figure was measured.

## Status

Phase 0 (Python reconstruction) complete; Phase 1 started. See
[docs/statement-of-work.md](docs/statement-of-work.md) for the plan.

### The notch shortfall: found and fixed

The first run reached only about −16 dB of notch, against the speaker's −30 dB, and
a longer pulse did not help. The cause was the spectral step of our projection loop.
It forced every frequency bin to an exact magnitude, including a perfectly flat
passband. A constant-envelope pulse of N samples has only N free phases, so exact
magnitudes on all 2N bins are unreachable. Alternating projections then spreads its
miss evenly, in absolute amplitude, across all bins. At N = 512 that miss is about
0.11 in passband amplitude (about 1 dB of ripple, harmless) and 0.14 in the notch,
where the target amplitude is only 0.03. The miss fills the notch.

The spectral step is now a **mask**: each bin's magnitude is clipped into a
[lower, upper] range, keeping its phase. An exact target is lower = upper; a
ceiling is lower = 0. Capping only the notch and out-of-band bins, and leaving the
passband free, moves the miss into the passband (std 3.8 dB of ripple) and cuts the
notch miss to 0.016. The notch now deepens with pulse length, as it should.

### Results

Our parameters, not the speaker's: 300 MHz complex sampling, 150 MHz sweep, 25 MHz
protected band at +30 MHz, 2000 projection passes, notch ceiling −45 dB. All designs
are exactly constant envelope. "Interference gain" is our metric (see the code), not
necessarily how the speaker measured his 19 dB.

| Design | N | K | Notch mean / worst (dB) | Peak sidelobe (dB) | 3 dB width (m) | Interference gain vs. linear FM (dB) |
| --- | --- | --- | --- | --- | --- | --- |
| Linear FM | 512 | – | 0.1 / 0.5 | −13.5 | 1.0 | 0 |
| Jump over band | 512 | – | −9.7 / −4.7 | −10.6 | 1.0 | 9.1 |
| `ap_flat`: exact flat target (old loop) | 512 | – | −15.5 / −7.9 | −10.3 | 1.0 | 14.8 |
| `ap_ceiling`: notch ceiling, free passband | 256 | – | −29.2 / −24.0 | −10.1 | 1.0 | 28.4 |
| `ap_ceiling` | 512 | – | −34.8 / −29.7 | −11.4 | 1.0 | 34.1 |
| `convex`: exact convex target (old loop) | 512 | 4 | −15.3 / −5.7 | −24.4 | 2.0 | 14.6 |
| `convex_tol`: convex shape ±6 dB, warm start | 512 | 4 | −28.3 / −14.2 | −18.7 | 2.0 | 27.5 |
| `convex` | 512 | 8 | −21.6 / −13.0 | −27.6 | 3.0 | 20.8 |
| `convex_tol` | 512 | 8 | **−38.0 / −34.9** | **−23.7** | 3.0 | 37.2 |

Full outputs: [results/](results/) (N = 256, K = 4), [results/N512/](results/N512/)
(K = 4) and [results/N512_K8/](results/N512_K8/) (K = 8).

### What the results say

- **Deep notch at full resolution is solved; low sidelobes at full resolution are not.**
  `ap_ceiling` meets the −30 dB notch at N = 512 with 1 m resolution, but its
  lumpy passband leaves peak sidelobes near −11 dB, no better than a plain chirp.
  It also piles energy against the upper notch edge (about +7 dB).
- **The passband tolerance is a clean trade-off knob.** Sweeping ±0 to ±∞ dB moves
  the design smoothly from "low sidelobes, shallow notch" to "deep notch, chirp-like
  sidelobes." Warm-starting from the exact convex result consistently helps.
- **The K = 8 result has a catch.** Both goals are met at once, but the convex
  optimizer achieved that by giving up the 45 to 75 MHz segment above the notch
  (about −20 dB) and tapering the rest, much like a window. Only about 90 MHz of the
  150 MHz is really used, hence 3 m resolution. Its convex optimum (−66.7 dB) is
  also far below what a constant envelope realizes (−27.6 dB exact, −23.7 dB with
  tolerance), so the realization step is now the bottleneck.
- **Real-time outlook unchanged.** The convex solve takes 10 to 70 s; each 2000-pass
  realization takes under 0.2 s in NumPy.

### Next questions

1. Keep the full band in use: add a lower bound on passband power (or on band
   occupancy) to the convex problem, so it cannot buy sidelobes by dropping spectrum.
2. Add a realizability term (smoothness or integrated sidelobe) to the convex
   problem, to close the gap between its optimum and what a constant envelope achieves.
3. Sweep tolerance, K, N and notch width to draw the trade-off curves for the
   characterization report.
4. Measure notch depth against pass count, with warm start, for the real-time budget.

## Running it

```bash
pip install numpy scipy matplotlib cvxpy
python prototype/notched_waveform.py --N 256 --K 4 --outdir results
```

Other options: `--tol-db` (passband tolerance for `convex_tol`, default 6),
`--notch-cap-db` (notch ceiling, default −45) and `--iters` (projection passes,
default 2000).

Writes metrics as JSON to standard output and a spectrum and range-response plot to
`results/`.

## License and attribution

Open source CERN-OHL-W Version 2.0. Credit for the methodology as presented
belongs to Spencer Markowitz; any errors of interpretation are ours.

## Public availability

This project is available to the general public at no cost from its first commit. 
It is based on a public presentation (Radio Club of America Technical Symposium, 
New York, November 21, 2026) and on published methods in the open literature. 
It contains no proprietary, controlled, or non-public information.
