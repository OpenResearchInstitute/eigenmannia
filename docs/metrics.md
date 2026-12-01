# Metrics

Every number in this repository's results comes from one of the definitions below.
All are computed by `metrics()` and `interference_gain_db()` in
`prototype/notched_waveform.py`. Notation follows
[problem-statement.md](problem-statement.md): x is the N-sample pulse, P_k its power
on an M = 2N point frequency grid, and r_m its autocorrelation.

**Reference level.** Spectral metrics are relative to the mean power over the
allowed band (in-band bins outside the protected band), written P̄_A. 0 dB means "as
strong as an average allowed bin."

| Metric (result-file key) | Definition | Units | Notes and limitations |
| --- | --- | --- | --- |
| Notch mean (`notch_mean_db`) | 10 log₁₀ of the mean of P_k over the protected band, divided by P̄_A | dB | The headline notch depth. Other papers define notch depth in different ways (mean, worst bin, or relative to a template), so check the definition before comparing numbers. |
| Notch worst (`notch_worst_db`) | Same, using the largest bin in the protected band | dB | Usually 4 to 10 dB worse than the mean. Often set by the bins at the notch edges. |
| Peak sidelobe level (`psl_db`) | 20 log₁₀ of the largest \|r_m\| / \|r_0\| for lags beyond the main lobe | dB | **The main lobe ends at the first local minimum of \|r_m\|** (stepping out from lag 0 while the value keeps falling). This catches shoulders inside a wide main lobe. It differs from the convex step, which ignores lags below K unless the main-lobe mask is on, so the two can disagree (see the center-notch result in [results.md](results.md)). |
| Integrated sidelobe level (`isl_db`) | 10 log₁₀ of 2 Σ \|r_m\|² / \|r_0\|² over the same lags (the 2 counts both sides of the response) | dB | |
| Main-lobe null (`mainlobe_null_samples`) | The lag where the main lobe ends, as above | samples | |
| 3 dB width (`approx_3db_width_m`) | Full width of the main lobe at −3 dB, converted to range | m | **Coarse: only whole meters.** It counts the first lag below −3 dB, and at 300 MHz sampling each lag is 0.5 m of range, so the full width comes out as 1, 2, 3, … m. It is good enough to tell 1 m from 2 m designs, not to resolve 1.0 from 1.4 m. Interpolating the crossing would fix this. |
| Envelope ripple (`envelope_ripple`) | Largest minus smallest \|x_n\| | linear | Exactly 0 to floating-point precision for every design here, because every design ends on the constant-envelope step. |
| Passband occupancy (`passband_occupancy`) | Share of allowed-band bins with P_k at least 10% of P̄_A (within 10 dB) | fraction | Added November 30 to catch designs that lower sidelobes by quietly giving up part of the band. The 10 dB threshold is our choice. |
| Out-of-band mean (`oob_mean_db`) | 10 log₁₀ of the mean P_k outside the swept band, divided by P̄_A | dB | Added November 30 after SCAN produced low sidelobes by leaking energy out of band. Our mask allows −30 dB. |
| Interference gain (`interference_gain_db`) | How much less power from an interferer filling the protected band couples through the matched filter, compared with a plain linear FM chirp, at equal target peak | dB | **Our metric, not the speaker's.** It counts the waveform's own energy in the protected band relative to its matched-filter peak. The speaker reported "19 dB more interference" without saying how it was measured, so do not compare the two numbers directly. |
| Convex optimum (`convex_opt_db`, in sweep tables) | The peak sidelobe level the convex step proves achievable for the power spectrum alone | dB | This is bound A in the problem statement: no waveform can beat it for the same constraints. With the main-lobe mask off, it ignores lags below K. |

## Grid and sampling details

- **Frequency grid:** M = 2N points across the full 300 MHz sample rate. Because
  M ≥ 2N − 1, the inverse transform of P_k gives the aperiodic autocorrelation
  exactly, with no wraparound.
- **Bin width:** 300 MHz / M, which is 293 kHz at N = 512. The 25 MHz protected band
  is about 85 bins wide.
- **The pulse is one shot**, not a repeating sequence: autocorrelation is aperiodic.

## What is not measured yet

- Doppler tolerance (ambiguity function)
- Effects of real hardware: amplifier nonlinearity, filters, I/Q imbalance, local
  oscillator leakage
- Phase smoothness (rule R5 in the problem statement); see the jitter observation in
  [how-it-works.md](how-it-works.md), section 8
- Performance with a mismatched receive filter
