# Lab notebook

A dated record of what we tried, what we expected, what happened, and where we were
wrong. Results that were later superseded stay here on purpose: a method people can
trust needs its dead ends on the record too.

Each entry says where its numbers come from. "Scratch" means a one-off script whose
experiment was later made reproducible in `prototype/notebook_experiments.py`
(results in `results/notebook/`).

---

## 2026-11-21: Phase 0, first reconstruction

- Heard Spencer Markowitz's talk at the Radio Club of America Technical Symposium and
  wrote a Python reconstruction the same day: a convex power-spectrum design, then
  alternating projections to realize it with constant amplitude.
- **Result:** the notch reached only about −16 dB against the speaker's −30 dB, and
  a longer pulse did not help. Sidelobes from the convex design were good (about
  −24 dB at N = 512, K = 4).
- Recorded as the first open problem.

## 2026-11-30: the notch shortfall

- **Diagnosis:** the loop forced every frequency bin to an exact magnitude,
  including a perfectly flat passband. A constant-amplitude pulse has only N free
  phases, so 2N exact targets are unreachable, and the loop spread its miss evenly
  in absolute amplitude. At N = 512 the miss was about 0.11 in passband amplitude
  (about 1 dB of ripple, harmless) and 0.14 in the notch, where the target is only
  0.03. The miss filled the notch.
- **Fix:** clip each bin's magnitude into a [lower, upper] mask instead. Capping only
  the notch and out-of-band bins and leaving the passband free gave −34.8 dB at
  N = 512 with 1 m resolution, and the notch now deepened with pulse length.
- **Regression check:** exact targets (lower = upper) reproduce the old designs bit
  for bit.
- **Later learned:** the mask idea is SHAPE (Rowe, Stoica and Li, 2014).

## 2026-11-30: characterization sweeps

Results in `results/sweeps/`; summary in [results.md](results.md). Main findings:
the starting waveform sets the sidelobes; convex designs leave 25 to 35% of the band
unused; the notch deepens about 6 dB per doubling of N; a center notch breaks the
convex designs.

**Wrong first impression:** from two K values, the passband tolerance looked like a
clean trade-off knob between notch depth and sidelobes. The full sweep showed
sidelobes moving up and down unevenly, and at K = 2 some settings worse than a plain
chirp. Corrected the same day.

## 2026-11-30: is the jagged tolerance curve chaotic? (No.)

- **Hypothesis (ours, wrong):** the jaggedness comes from the loop landing in
  different local optima, so small nudges to the start would scatter the result.
- **Test:** start from the exact convex result plus a 0.05 radian (RMS) random phase
  nudge, six starts per setting. Reproducible: `notebook_experiments.py nudge`.
- **Result:** at most settings all six starts gave identical numbers (0.0 dB spread).
  Some spread appeared only at a few settings: up to 2.5 dB at K = 2 with ±3 dB and
  ±∞ tolerance. The curve is mostly deterministic.
- **Interpretation:** the loop pulls nearby starts back to the same answer; only a
  very different start (chirp versus convex result) lands somewhere else. The
  jaggedness more likely comes from (1) the loop never looking at sidelobes, (2) the
  peak sidelobe being a maximum over many lags, which has kinks, and (3) lower bounds
  making the problem more nonconvex. The first is certain from the code; the other two
  are only partial explanations.

## 2026-11-30: does a "keyhole" start help a center notch? (No.)

- **Idea:** a chirp crosses a center notch at mid-pulse, like a satellite pass over
  zenith on an azimuth-elevation mount. Rotating the chirp in time puts the crossing
  at the pulse edges instead.
- **Test:** chirp, chirp rotated by N/2, and jump-over-band starts, with notches at
  0 and +30 MHz. Reproducible: `notebook_experiments.py keyhole`.
- **Result:** no help. With a center notch, every start gave peak sidelobes of −5.4 to
  −5.9 dB (exact convex) and −6.5 to −10.3 dB (ceiling only), and **the peak sat at
  lag 3 every time.**
- **What it revealed:** lag 3 is inside the convex step's main-lobe zone (K = 4), which
  the convex problem never constrains. Its "−20.7 dB optimum" never saw the shoulder;
  our metric does. A center notch splits the band into two halves about 44 MHz from
  center, and two separated bands put a fringe near 1 / (2 × 43.75 MHz) ≈ 11.4 ns ≈
  3.4 samples. The dish analogy fits: a center notch is like central blockage.
- **Later learned:** notching near band center was already known to degrade sidelobes
  (Ravenscroft et al., 2017; Owen et al., 2023).

## 2026-11-30: SCAN baseline, and a scaling mistake

- First implementation was from SCAN's published structure, without the paper. **Our
  first scaling between its two terms was wrong by a factor of about 2N:** the
  stopband only took effect for λ above 0.999, where others report good results at
  λ = 0.97.
- An interim fix multiplied by the grid size. That matched the paper only when the
  grid is 2N and was 5 times off at 10N.
- **Resolved** by reading the paper (He, Stoica and Li, 2010, equations 2 to 13): it
  uses a unitary transform and auxiliary phases of magnitude 1/√2, so both terms are
  about the same size and no extra factor is needed.
- **Metric gap found:** at λ = 0.5, SCAN gave −14 dB sidelobes by leaking energy to
  −7.5 dB out of band. None of our metrics measured that. Added the out-of-band mean.

## 2026-11-30: passband floor, main-lobe mask, SHAPE

- A floor in the convex step is cheap (about 3 dB of sidelobe optimum for full band
  use), but **the realization step undid it** unless the floor was kept there too.
- With the main-lobe mask, a center notch costs about 8 dB of peak sidelobe in the
  spectrum itself and about 13 dB after realization, at N = 512, K = 4.
- Independent Python port of SHAPE: with the same mask and start, about 4 dB deeper
  notch than our loop. SHAPE with a ±6 dB passband from the convex start gave the
  best balanced result so far: −30.2 dB mean notch, −20.7 dB peak sidelobe, 0.995
  occupancy, 2 m.

## 2026-11-30: literature search, and a misstatement corrected

- The University of Kansas Radar Systems Lab works on almost exactly this problem.
  Owen et al. (2023) give the least-squares optimal notched spectrum (our convex
  step, with an integrated-sidelobe objective) and already report two of our
  findings: the band beside a notch goes unused, and center notches cost sidelobes.
- **Misstatement:** from a summary of a later paper, we first wrote that Owen et al.
  (2023) used a p-norm objective. Reading the full paper showed a 2-norm (integrated
  sidelobe level). Corrected in the README the same evening.
- What Eigenmannia adds narrowed to an open-source reference design on available
  hardware, open baselines, and a public characterization.

## 2026-11-30: repository housekeeping

- Python's CSV writer used Windows line endings; `git am` stripped the carriage
  returns, so GitHub's copies differed from ours in line endings only. Scripts now
  write Unix line endings.

## 2026-12-01: what the designed waveform really looks like

- Extracting the turn per sample (instantaneous frequency) showed the designed
  waveform is **not a smooth bent chirp**. Averaged over 9 samples it hovers below
  the notch, leaps across and hovers above; the raw turns jitter widely (samples 340
  to 360 range from −20° to +62°). 9.2% of its turns land in the forbidden 21° to 51°
  range, yet the notch is −34.8 dB: the jitter's contributions cancel inside the
  notch. Reproducible: `prototype/explain_figures.py`.
- Raised phase smoothness as a possible fifth rule (R5); unanswered.

## 2026-12-01: metric limitation found

- The 3 dB width metric only reports whole meters (it counts samples at 0.5 m of
  range each, across the full width). Documented in [metrics.md](metrics.md); fix by
  interpolating the crossing.

## 2026-12-02: hardware moves to the ZC706

- Decision: use ORI's ZC706 with the ADRV9009 card, already working from earlier
  trials, as a dedicated Remote Labs station, instead of sharing a ZCU102.
- Documentation check: the ZC706 is a supported carrier. Its default build uses
  5 Gbps links, which by our calculation gives about 245.76 million samples per
  second for transmit and the observation receiver but only about 122.88 million for
  the main receivers. The observation receiver is also the time-shared receiver that
  works during transmit slots, so it is the right receiver for cabled loopback
  either way. Both points are to be verified on the station. See
  [hardware-station.md](hardware-station.md).

## 2026-12-01: ideas recorded for later

- **Smooth parametric sweeps** (from a pen-plotter and input-shaping analogy):
  design the frequency path directly with a few knobs. Smooth by construction and
  simple in hardware. See [how-it-works.md](how-it-works.md), section 9.
- **A constant-envelope bound** from a semidefinite relaxation (bound B in the
  problem statement). Not yet run or searched for in the literature.
- **Split the band into separate sub-band chirps** and combine them in processing,
  using a monitoring receiver or a database for the frequencies to avoid. Our
  understanding so far: combining the pieces with plain correlation gives the same
  gapped spectrum, so the same sidelobe limit applies. Sending them at the same time
  breaks constant envelope; sending them one after another needs the target to hold
  still in phase between pulses. Filling the gap in the receiver (for example with an
  autoregressive model, Hayward 2013) can beat the limit, at some cost in
  robustness. Probably a separate effort.
