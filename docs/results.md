# Results

Everything we have measured so far, in the order it was found. Every metric is
defined in [metrics.md](metrics.md); the dated story, including wrong turns, is in
the [lab notebook](lab-notebook.md). Numbers come from the files linked in each
section and can be regenerated with the commands in the [README](../README.md).

**Provenance.** From December 1, 2026, every result file is written with a
`.provenance.json` sidecar (or a `_provenance` entry in JSON output) recording the git
commit, the date and the package versions. Results produced on November 30 have no
such record; they came from code equivalent to commit `35b686e`, with the package
versions in `requirements.txt`. The `results/notebook/` tables were generated on
December 1 from the code that introduced them.

## The notch shortfall: found and fixed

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

## Results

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

Full outputs: [results/](../results/) (N = 256, K = 4), [results/N512/](../results/N512/)
(K = 4) and [results/N512_K8/](../results/N512_K8/) (K = 8).

## What the results say

- **Deep notch at full resolution is solved; low sidelobes at full resolution are not.**
  `ap_ceiling` meets the −30 dB notch at N = 512 with 1 m resolution, but its
  lumpy passband leaves peak sidelobes near −11 dB, no better than a plain chirp.
  It also piles energy against the upper notch edge (about +7 dB).
- **Passband tolerance: first impression corrected by the sweeps below.** It looked
  like a clean trade-off knob from two K values; the full sweep shows it is not.
- **The K = 8 result has a catch.** Both goals are met at once, but the convex
  optimizer achieved that by giving up the 45 to 75 MHz segment above the notch
  (about −20 dB) and tapering the rest, much like a window. Only about 90 MHz of the
  150 MHz is really used, hence 3 m resolution. Its convex optimum (−66.7 dB) is
  also far below what a constant envelope realizes (−27.6 dB exact, −23.7 dB with
  tolerance), so the realization step is now the bottleneck.
- **Real-time outlook unchanged.** The convex solve takes 10 to 70 s; each 2000-pass
  realization takes under 0.2 s in NumPy.

## Characterization sweeps

`prototype/sweep.py` writes one table per sweep to [results/sweeps/](../results/sweeps/);
`prototype/plot_sweeps.py` summarizes them in
[characterization.png](../results/sweeps/characterization.png). The tables are the full
data. A new metric, **passband occupancy**, is the share of allowed passband bins
within 10 dB of the passband mean, so a design that quietly gives up part of the
band shows it in the numbers.

![Characterization summary](../results/sweeps/characterization.png)

**1. The starting waveform matters more than the passband tolerance.** With the
tolerance at ±∞, the convex design's mask is identical to the ceiling-only mask
(checked in code); only the starting waveform differs. At N = 512, K = 4:

| Start of the projection loop | Notch mean / worst (dB) | Peak sidelobe (dB) | Occupancy |
| --- | --- | --- | --- |
| Linear FM chirp | −34.8 / −29.7 | −11.4 | 0.97 |
| Exact convex result | −38.7 / −34.7 | −20.3 | 0.69 |
| Random phases (3 seeds) | −26.9 to −29.7 / about −21 | −10.5 to −13.4 | 0.86 to 0.89 |

The loop keeps the sidelobe structure of wherever it starts: peak sidelobe barely
moves over 5000 passes (convergence panels). In our pipeline, then, the convex step
is really choosing a good starting point, and the loop digs the notch around it.
This is our finding with our loop; the speaker's arrangement may differ.

**2. Tolerance is not a clean knob.** The notch deepens as the tolerance loosens, but
sidelobes are not monotonic, and at K = 2 some intermediate tolerances are worse than
a plain chirp (−6.8 dB at ±10 dB). At every K the best convex result is at ±∞, with
no passband constraint at all, which agrees with finding 1.

**3. The convex designs never use the full band** (also reported by Owen et al.,
2023). Occupancy is 0.63 to 0.76 for
every K at the default notch, including K = 2 and including the exact convex
target. The K = 8 catch is general: nothing in the convex problem rewards using
bandwidth, because the main-lobe zone is excluded from the objective. Ceiling-only
from a chirp keeps 0.97.

**4. Notch depth improves about 6 dB per doubling of pulse length** (ceiling-only):
−21, −29, −35, −41 and −45 dB mean at N = 128 to 2048, an observation rather than a
derived law. At our parameters the speaker's −30 dB needs N of about 256 to 512
(time-bandwidth product 128 to 256). Peak sidelobe stays between −7 and −12 dB at
every N.

**5. The notch ceiling saturates.** A deeper ceiling helps with diminishing returns
and levels off near −50 dB. Nothing became unstable down to −80 dB. −45 dB stays the
default.

**6. Convergence is fast at first.** Ceiling-only from the chirp reaches −24.5 dB in
10 passes, −31 dB in 200 and −34.5 dB in 1000. Warm-started from the convex result,
it has −24 dB notch and −20 dB sidelobes after 10 passes. Rough estimate, not
measured: if one pass (a 1024-point FFT and inverse FFT) takes about 10 µs in FPGA
fabric, 200 passes take about 2 ms.

**7. A notch at band center breaks the convex designs** (consistent with
Ravenscroft et al., 2017, and Owen et al., 2023). At 0 MHz the exact convex
design's peak sidelobe is −5.9 dB with a 25 MHz notch and −5.1 dB with 40 MHz,
worse than a plain chirp. Ceiling-only still gives −10.3 and −7.9 dB. Our
hypothesis, not tested: a center notch splits the band into two halves, and two
separated bands produce a strong periodic ripple in the autocorrelation. A notch
near the band edge (+55 MHz) is the easy case for the convex step, with occupancy
0.93 to 0.97.

## Baseline: SCAN

`prototype/scan_baseline.py` implements SCAN from equations (2)–(13) of He, Stoica
and Li (2010), checked against the paper. Two built-in checks pass: λ = 0 behaves as
CAN (integrated sidelobe level of a random start drops from 0.5 to −12.7 dB), and
λ = 1 reproduces our ceiling-only loop with an infinitely deep ceiling to within
3 × 10⁻¹⁴. Our stopband for SCAN is everything outside the allowed passband: the
protected band and all out-of-band bins. A new metric, **out-of-band mean**, is the
average out-of-band power relative to the passband mean (our mask allows −30 dB).

N = 512, our default parameters, 2000 passes, stopband grid Ñ = 2N (Ñ = 10N gave
nearly the same numbers; full table in [results/sweeps/scan_N512.csv](../results/sweeps/scan_N512.csv)):

| Design | Notch mean / worst (dB) | Peak sidelobe (dB) | Out-of-band mean (dB) | 3 dB width (m) |
| --- | --- | --- | --- | --- |
| SCAN, λ = 0.5, chirp start | −7.3 / −6.1 | −14.2 | **−7.5** | 1.0 |
| SCAN, λ = 0.9, chirp start | −21.9 / −17.9 | −9.8 | −22.5 | 1.0 |
| SCAN, λ = 0.97, chirp start | −25.8 / −21.3 | −10.9 | −29.8 | 1.0 |
| SCAN, λ = 0.97, random start | −23.9 / −16.6 | −12.3 | −26.1 | 2.0 |
| SCAN, λ = 1 (stopband only) | −25.6 / −21.5 | −11.4 | −31.8 | 1.0 |
| `ap_ceiling` (ours, out-of-band allowed at −30 dB) | −34.8 / −29.7 | −11.4 | −28.7 | 1.0 |

What it shows:

- **We reproduce the paper's trend:** a larger λ gives a deeper stopband at the cost
  of correlation sidelobes.
- **In our setting, SCAN's correlation term cannot lower the sidelobes without
  leaving the band.** At λ = 0.5 the peak sidelobe improves to −14 dB, but only
  because out-of-band power rises to −7.5 dB, which is not a legal transmission. Our
  hypothesis: CAN's term asks for a flat spectrum across the whole sample rate.
  SCAN's formulation treats that full sample rate as the band (normalized frequency),
  but our pulse is sampled at twice its bandwidth, so half the grid is out of band and
  the two terms pull against each other. A version whose flatness target covers only
  the passband would be closer to our tolerance mask.
- **All-or-nothing stopbands cost notch depth.** SCAN at λ = 1 is our ceiling-only loop
  with zero allowed out-of-band power, and it reaches only −25.6 dB. Allowing
  out-of-band emission at the mask level (−30 dB) instead of zero gives −34.8 dB,
  about 9 dB deeper.
- **Starting point:** the paper reports that different random starts give different
  sequences "with similarly good properties." In our setting random starts were a
  little worse than a chirp start, in line with our starting-waveform finding.

## Using the whole band: a passband floor

The convex step now takes an optional `passband_floor_db`: every allowed bin must
carry at least that much power relative to a flat spectrum, so the design cannot buy
sidelobes by dropping part of the band. Sweep in
[results/sweeps/floor.csv](../results/sweeps/floor.csv) (N = 512).

- **In the convex step, the floor is cheap.** Occupancy of the exact convex design
  rises from 0.73 to 0.86 at −10 dB and to about 1.0 at −6 dB, while the optimum peak
  sidelobe moves only from −28.1 to −26.8 and −24.9 dB (K = 4).
- **The realization step undoes it unless the floor is kept there too.** The
  ceiling-only loop has no passband lower bound, so occupancy sags back to about 0.69.
  Keeping a floor in the realization mask restores full use of the band:

| N = 512, K = 4, notch at +30 MHz, floor −6 dB | Notch mean / worst (dB) | Peak sidelobe (dB) | Occupancy |
| --- | --- | --- | --- |
| No floor anywhere (earlier best) | −38.7 / −34.7 | −20.3 | 0.69 |
| Floor in convex step only | −28.8 / −24.5 | −19.0 | 0.89 |
| Floor in convex step and in realization | −27.0 / −21.5 | −18.4 | 1.00 |

  Using the whole band costs about 10 dB of notch here, while sidelobes barely move.
  Since the notch deepens about 6 dB per doubling of pulse length, N = 1024 should
  recover part of that (an estimate from the length sweep, not yet run).
- **Too high a floor backfires:** at −3 dB the realized peak sidelobe collapses to
  about −7 dB.

## What a center notch costs

The convex step now also takes an optional `mainlobe_mask`: lags inside the main-lobe
zone (1 to K − 1) must stay below a reference main lobe plus the sidelobe level. The
reference is a Hann-tapered band whose first null falls at lag K, so the main lobe may
be as wide as K allows but cannot grow a shoulder. This closes the blind spot that let
a center notch hide a −5 dB shoulder at lag 3. Sweep in
[results/sweeps/mainlobe.csv](../results/sweeps/mainlobe.csv).

With the mask and a −10 dB floor, at N = 512 and K = 4:

| | Convex optimum peak sidelobe (dB) | Realized exact convex design (dB) |
| --- | --- | --- |
| Notch at +30 MHz | −24.1 | −23.0 |
| Notch at band center | −16.5 | −10.3 |
| Cost of the center position | about 8 dB | about 13 dB |

About 8 dB is the price of the spectrum shape itself, the frequency-domain twin of
central blockage in a dish. The extra 5 dB or so is lost in the constant-envelope
realization and may be recoverable. As with the center channel of a polyphase
channelizer, a zero-IF radio such as the ADRV9009 has its own reasons to avoid band
center (local oscillator leakage), so this is a known, documented limitation rather
than a surprise.

## Baseline: SHAPE

`prototype/shape_baseline.py` is an independent Python port of SHAPE from the
step-by-step algorithm box in Rowe, Stoica and Li (2014), checked against the paper.
We did not use the authors' MATLAB code, so this is a separate implementation for
comparison. Two checks pass: an unconstrained iteration returns its input (to
6 × 10⁻¹⁶), and the envelope stays exactly constant. The bounds use the same mask
settings as our designs. N = 512, 2000 iterations; full table in
[results/sweeps/shape_N512.csv](../results/sweeps/shape_N512.csv).

| Design and start | Notch mean / worst (dB) | Peak sidelobe (dB) | Occupancy | 3 dB width (m) |
| --- | --- | --- | --- | --- |
| `ap_ceiling` (ours), chirp start | −34.8 / −29.7 | −11.4 | 0.97 | 1.0 |
| SHAPE, free passband, chirp start | −38.5 / −33.8 | −11.5 | 0.97 | 1.0 |
| SHAPE, free passband, gapped chirp start (the paper's example) | −36.3 / −31.6 | −9.8 | 0.98 | 1.0 |
| SHAPE, free passband, convex start | −40.1 / −36.4 | −20.3 | 0.70 | 2.0 |
| **SHAPE, flat passband ±6 dB, convex start** | **−30.2 / −24.1** | **−20.7** | **0.995** | 2.0 |

- **With the same mask and start, SHAPE's notch is about 4 dB deeper than ours.** The
  difference is how scale is handled: SHAPE fits a scale factor by least squares
  against fixed bounds, while our loop re-normalizes to the passband level each pass.
  Our loop should adopt SHAPE's approach.
- **Best balanced result so far:** SHAPE with a flat ±6 dB passband, started from the
  convex design, reaches the −30 dB mean notch with −20.7 dB peak sidelobes while
  using essentially the whole band (occupancy 0.995), at 2 m resolution.
- SHAPE also depends on its starting waveform, as the paper itself says.

## Next questions

1. **Adopt SHAPE's scaling in our loop** (fixed bounds plus a least-squares scale
   factor) and check that it matches SHAPE.
2. **A sidelobe-aware realization step.** Both the floor and the main-lobe mask show
   the same thing: the realization keeps whatever the mask enforces and lets the rest
   drift. A literature search (November 30) found that this is published for our
   exact setting: Owen et al. (2025) minimize a p-norm of the sidelobes directly over
   the phase, with a stopband-energy constraint, in a 2× oversampled band; Mohr et al.
   (2021) give the gradient of that sidelobe cost. Plan: implement it as the
   realization step, start it from our convex and SHAPE designs, and keep the
   FFT-only projection loop as the fast real-time option. Also run the
   integrated-sidelobe version of our convex step to reproduce Owen et al. (2023)
   directly.
3. **Least-squares mismatched receive filter** (already in the statement of work).
   Owen et al. (2023) show it closes much of the gap to the sidelobe bound.
4. **Tapered notch edges** as a cheap, near-optimal alternative for real time.
5. **Longer pulses for full-band designs:** rerun the floor designs at N = 1024 to see
   how much notch depth comes back.
6. **Real-time budget:** replace the estimate in finding 6 with a measured pass time.
7. **More baselines:** a passband-only variant of SCAN, and the alternating-minimization
   method of Huang, Chen and Su.
