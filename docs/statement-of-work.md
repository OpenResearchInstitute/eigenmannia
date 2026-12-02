# Statement of Work: Open-Source Notched Constant-Envelope Waveform Design

**Organization:** Open Research Institute (ORI)
**Project code name:** Eigenmannia
**Started:** November 21, 2026
**Last updated:** December 2, 2026
**Status:** Draft

## 1. Background

At the Radio Club of America (RCA) Technical Symposium in New York on November 21,
2026, Spencer Markowitz presented "Optimal Waveform Design in the Presence of
Interference." He showed a method for designing wideband radar waveforms that avoid
transmitting in protected bands (about 30 dB down), keep range sidelobes low, keep fine
range resolution, and stay constant envelope. The method designs the power spectrum
for a desired autocorrelation as a convex problem, then realizes it with a
constant-envelope waveform by alternating projections. In Q&A, he said the design
takes a couple of seconds per waveform, and that running it pulse to pulse would need
better numerical methods.

A literature search on November 30 found substantial prior work, above all from the
University of Kansas Radar Systems Lab: the optimal notched spectrum as a bound (Owen
et al., 2023), alternating-projection FM waveforms (PRO-FM), sidelobe optimization
with stopbands (Owen et al., 2025), and real-time sense-and-notch radar on an FPGA.
See [related-work.md](related-work.md).

That narrows ORI's contribution to what it does best: an **open-source**,
well-documented, reproducible implementation, with baselines anyone can run, and a
hardware reference design on widely available equipment. The same mathematics
applies to communications waveforms that must avoid occupied spectrum.

## 2. Objective

Build an independent, open-source implementation of spectrally notched,
constant-envelope waveform design; document the method well enough that others can
check it and trust it; demonstrate it on ORI hardware; and offer the results to the
speaker, to the researchers whose work it builds on, and to the community.

## 3. Principles

- **Independence.** We do not use or claim the speaker's code or unpublished results.
  The repository documents where we heard the talk and our own interpretation.
- **Credit.** The methodology as presented is credited to the speaker, and published
  methods to their authors. Errors of interpretation are ours.
- **Value to others.** Share the work early with the speaker and with the authors we
  build on, and invite review. The goal is something useful to them, not something
  competing with them.
- **Labeled assumptions.** Every parameter not stated by a source is marked as an
  assumption.
- **Authentic record.** Wrong turns and negative results are documented in the
  [lab notebook](lab-notebook.md), not deleted.

## 4. Scope and phases

### Phase 0: Python reconstruction (done November 21)

- Convex power-spectrum design (cvxpy) and alternating-projection realization (NumPy).
- Baselines: plain linear FM, jump over the band, alternating projections to a flat
  notched target.
- Metrics: see [metrics.md](metrics.md).

### Phase 1: Refine and characterize (in progress)

Done:
- Spectral mask instead of exact targets, which resolved the notch shortfall
  (November 30).
- Characterization sweeps: passband tolerance against K, notch width and position,
  pulse length, notch ceiling, convergence (November 30).
- Baselines: SCAN implemented from the paper; independent Python port of SHAPE
  (November 30).
- Passband floor and main-lobe mask in the convex step; measured cost of a center
  notch (November 30).
- Documentation set: problem statement, plain explanation, metrics, glossary, lab
  notebook, related work (December 1).

Next:
- **Sidelobe-aware realization:** minimize a p-norm of the sidelobes over the phase
  with a stopband constraint (Owen et al., 2025), using the gradient from Mohr et al.
  (2021), started from our convex and SHAPE designs.
- **Reproduce Owen et al. (2023) directly** with the integrated-sidelobe version of
  our convex step.
- **Least-squares mismatched receive filter.**
- **Tapered notch edges and smooth parametric sweeps** (few-parameter frequency paths;
  see [how-it-works.md](how-it-works.md), section 9).
- **Constant-envelope bound** from a semidefinite relaxation (bound B in the
  [problem statement](problem-statement.md)), after checking whether it is published.
- Adopt SHAPE's scaling in our projection loop.
- Interpolate the 3 dB width metric (currently whole meters only).
- Define an interference-tolerance test that can be compared with the speaker's
  "19 dB more interference," and state any difference in method.

### Phase 2: Real-time algorithm

- Measure convergence: iterations needed against notch depth. (First sweep done:
  most of the notch arrives within 10 to 200 passes; warm starts help.)
- Warm-start each pulse from the previous solution.
- Precompute designs for a library of likely notch patterns; run only a fast step
  live.
- Fixed iteration count with a quality threshold, for deterministic timing.
- Target: a new waveform within one pulse repetition interval.

### Phase 3: Hardware

- **3a. Playback demonstration, no custom FPGA logic.** Compute waveforms in Python,
  load them into the transmit buffer of Analog Devices' reference design for the
  ADRV9009 on the **ZC706**, play them in cyclic mode, capture through the
  observation receiver, and compute the range response and measured notch depth in
  Python. Cabled loopback through attenuators, with the second transmit channel
  injecting a narrowband interferer. The station is a dedicated Remote Labs setup;
  see [hardware-station.md](hardware-station.md). Using the ZC706, which ORI already
  has working with this radio card, keeps Eigenmannia independent of the ZCU102
  stations used for Haifuraiya.
- **3b. Real-time generation in FPGA fabric.** Choose the architecture from Phase 1
  and 2 results: either a numerically controlled oscillator stepping through a
  frequency profile (if smooth parametric sweeps work), or the projection loop (fast
  Fourier transform, mask, inverse transform, constant-envelope step). Prior art:
  zero-order reconstruction of waveforms (ZOROW) for real-time sense-and-notch.
- Feed the notch mask from a spectrum sensor. An ORI channelizer (as in Haifuraiya)
  is a candidate.
- Radio: ADRV9009 (datasheet: 200 MHz maximum receiver bandwidth, 450 MHz maximum
  transmit synthesis and observation bandwidth, 75 MHz to 6 GHz). On the ZC706 the
  default build's link rate likely limits the main receivers to about 100 MHz, so
  the observation receiver is the radar receiver for loopback; a faster custom build
  is possible later if needed.
- FPGA for 3b: the ZC706's Zynq-7045 is smaller than the ZCU102's part. Size the
  real-time design against it before committing to an architecture.

### Phase 4: Demonstration

- Loopback and cabled tests with an injected narrowband interferer, measuring what
  real hardware does to the notch (amplifier, filters, I/Q imbalance, local
  oscillator leakage at band center).
- Over-the-air demonstration in the 5.65 GHz amateur band. ORI's research for the
  DEF CON 2024 talk "Who's Afraid of SAR?" covered the Part 97 questions; re-check the
  current rules before the first transmission.
- Write up the work for Inner Circle, and possibly for QEX, the IEEE Radar
  Conference or the IEEE International Microwave Symposium.

## 5. Deliverables

| # | Deliverable | Phase | Status |
| --- | --- | --- | --- |
| D1 | Public repository with documentation: problem statement, explanation, metrics, notebook, related work | 0 to 1 | Done, maintained |
| D2 | Python reference implementation with baselines and metrics | 0 to 1 | Done, extending |
| D3 | Characterization report: trade-off curves, bounds, interference tolerance | 1 | Partly done ([results.md](results.md)) |
| D4 | Real-time algorithm specification and timing measurements | 2 | Not started |
| D5 | Playback demonstration scripts and measured data | 3a | Not started |
| D6 | FPGA design (VHDL), testbench, and build instructions | 3b | Not started |
| D7 | Hardware demonstration video and data | 4 | Not started |
| D8 | Article or paper | 4 | Not started |

## 6. Open questions

- When to contact the speaker, and the University of Kansas group: now, after
  Phase 1, or after a hardware demonstration?
- Remote Labs station setup (Paul): parts, wiring and acceptance test in
  [hardware-station.md](hardware-station.md).
- Volunteers needed for DSP and Python (Phases 1 and 2), VHDL (Phase 3b), RF test
  (Phases 3a and 4).
- Decided: code name Eigenmannia; license CERN-OHL-W version 2.0; radio ADRV9009
  (the ADRV9002, at about 40 MHz, is too narrow); band 5.65 GHz; carrier board ZC706
  (December 2), in its own Remote Labs station.

## 7. Known risks (please help us add to these)

- Constant-envelope realizations may stay well short of the convex bound at practical
  time-bandwidth products. Measured so far: a large gap for low sidelobes at full
  resolution.
- The designed waveforms have jittery phase. Real amplifiers and filters may not
  preserve the notch; smoothness may have to become a design rule.
- Notches near band center cost sidelobe level, and a zero-IF radio has local
  oscillator leakage there.
- Real-time convergence may need more iterations than one pulse interval allows,
  making precomputed libraries necessary.
- Overlap with published work: our contribution must be stated precisely and credit
  given generously.
- Regulatory limits on radar emissions in amateur bands may restrict over-the-air
  testing.
