# Problem statement

This document defines exactly what Eigenmannia is trying to solve, so that every
result in this repository can be checked against a precise question. For a plain
explanation of the ideas, read [how-it-works.md](how-it-works.md) first. Terms and
acronyms are in the [glossary](glossary.md); every metric is defined in
[metrics.md](metrics.md).

Labels used here:
- **Known**: established in the literature, with a citation.
- **Ours**: found or proposed in this project; checked only as far as stated.
- **Assumption**: a parameter or modeling choice we made; the speaker did not state it.
- **Open**: not answered yet.

## 1. In one sentence

Choose the phases of a constant-amplitude radar pulse so that almost none of its
energy falls in a protected frequency band, while its range response keeps a narrow
main lobe and low sidelobes.

## 2. Setting and notation

| Symbol | Meaning | Value used here |
| --- | --- | --- |
| B | Swept bandwidth | 150 MHz (from the talk: about 1 m resolution) |
| f_s | Complex sample rate | 300 MHz (assumption: 2× oversampling) |
| N | Samples per pulse | 512 in most results (assumption) |
| T = N / f_s | Pulse length | 1.71 µs at N = 512 |
| T·B = N / 2 | Time-bandwidth product | 256 at N = 512 |
| M = 2N | Points in the frequency grid | 1024 at N = 512 |
| Ω | Protected band (the notch) | 25 MHz wide, centered at +30 MHz (assumption) |
| γ_Ω | Required notch depth | −30 dB (from the talk) |
| γ_O | Out-of-band limit | −30 dB (assumption) |
| K | Main-lobe zone half-width, in samples ("spoiling") | 4 or 8 |

Frequencies are complex baseband, so the band runs from −75 to +75 MHz.

**The waveform** is a list of N complex samples, each on the unit circle:

    x_n = exp(j φ_n),   n = 0, 1, ..., N − 1

The N angles φ_n are the only free choice. Everything else follows from them.

**Its spectrum** on the M-point grid:

    X_k = Σ_n x_n exp(−j 2π k n / M),    P_k = |X_k|²    (power in frequency bin k)

**Its range response.** A matched-filter receiver outputs the aperiodic
autocorrelation

    r_m = Σ_n x_(n+m) conj(x_n),    m = 0, 1, ..., N − 1

Because M ≥ 2N − 1, this is exactly the inverse discrete Fourier transform of the
power spectrum (the Wiener–Khinchin relation on a grid without wraparound):

    r_m = (1/M) Σ_k P_k exp(+j 2π k m / M)

This one line is why the problem splits in two: the range response depends only on
the power spectrum P, and P depends on the phases.

**Frequency sets** on the grid:
- in-band I: |f_k| ≤ B/2
- protected band Ω: bins inside the notch
- allowed band A = I without Ω
- out-of-band O: everything outside I

Levels are relative to the mean power over the allowed band, written P̄_A.

## 3. The rules (constraints)

| Rule | Statement | Status |
| --- | --- | --- |
| R1, constant envelope | \|x_n\| = 1 for every n | From the talk: lets the power amplifier run saturated |
| R2, notch | P_k ≤ γ_Ω P̄_A for every k in Ω | From the talk (about −30 dB) |
| R3, out of band | P_k ≤ γ_O P̄_A for every k in O | Assumption |
| R4, use the band | P_k ≥ β P̄_A for every k in A | Ours, optional: added because unconstrained designs give up 25–35% of the band (also seen by Owen et al., 2023) |
| R5, smooth phase | Limits on how fast the frequency may change from sample to sample | Open: our designed waveforms jitter (see the [lab notebook](lab-notebook.md), December 1); real amplifiers and filters may require this |

## 4. The objective

Minimize the **peak sidelobe level** outside the main-lobe zone:

    PSL = max over m ≥ K of |r_m| / |r_0|

K sets how wide the main lobe may be. Larger K gives up resolution for lower
sidelobes ("spoiling"). Two variants matter:

- **Integrated sidelobe level** replaces the maximum with a sum of squares. Owen et
  al. (2023) use it; it is smoother to optimize.
- **Main-lobe shape.** If lags 1 to K − 1 are left free, a shoulder can hide there
  (it did, for a center notch). Our optional main-lobe mask bounds them too.

Range resolution is roughly c / (2B) = 1 m for 150 MHz; spoiling widens it.

## 5. Why there is no formula

R1 makes the problem **nonconvex**: each sample may only sit on a circle, not
anywhere inside it. Such problems generally have many local optima, and the answer
an algorithm finds depends on where it starts. We see exactly that (findings 1 and 2
in [results.md](results.md)). We know of no general way to prove a solution is the
global optimum for N in the hundreds. **Status:** this is general optimization
knowledge; we have not found a formal hardness proof for this exact variant.

## 6. How to make progress anyway: three numbers per scenario

A scenario is one choice of notch width and position, N, K and β. For each:

| | Number | What it proves | Status |
| --- | --- | --- | --- |
| **A** | **Spectrum bound.** Drop R1 and optimize the power spectrum P directly. The constraints and objective are linear in P, so this is a convex problem with a global optimum. | Every waveform, constant-amplitude or not, has some power spectrum, and that spectrum is a candidate here. So **no waveform can beat A**. | **Known:** Owen, McCormick, Jones and Blunt (2023), integrated-sidelobe version. Our convex step is the peak-sidelobe version, implemented. |
| **B** | **Constant-envelope bound.** Write X = x xᴴ. Then R1 becomes "every diagonal entry of X is 1," and every r_m and P_k is a linear function of X. Keep X positive semidefinite, drop "X has rank 1," and the problem is convex again (a semidefinite program). | Every constant-amplitude waveform gives a valid X, so **no constant-amplitude waveform can beat B**, and B is at least as tight as A. | **Ours, proposed.** Not yet run. Semidefinite relaxations of constant-modulus problems are well known in other settings; we have not yet checked whether this one is published. Practical size limit to be found (start at N = 64 to 128). |
| **C** | **Best achieved.** The best waveform any algorithm finds: alternating projections, SHAPE, SCAN, gradient methods, smooth parametric sweeps. | Nothing by itself; it is an existence proof that C is reachable. | Partly done: see [results.md](results.md). |

**The open question, made measurable: the gap between C and B.**
- If C reaches B for a scenario, that scenario is solved: we have the best
  constant-amplitude waveform and a proof.
- If a gap remains, either the algorithms are not good enough or the bound is loose.
  Closing it from either side is progress, and showing that B itself is far above A
  is a proof that constant amplitude costs something fundamental.

## 7. What theory says about long pulses

The **principle of stationary phase** says that for a sweeping waveform, the power
at frequency f is roughly proportional to 1 / |df/dt| at the moment the sweep passes
f. For large time-bandwidth products, a smooth frequency sweep can therefore
approximate any smooth power spectrum. This is the classical basis of nonlinear FM
design (E. N. Fowle, *IEEE Transactions on Information Theory*, 1964; recalled from
general knowledge, not yet checked). The approximation breaks down at sharp
features, and a notch is a sharp feature.

**Ours, observation:** in our length sweep the notch deepened by about 6 dB per
doubling of N (−21 dB at N = 128 to −45 dB at N = 2048). That is consistent with the
gap shrinking slowly as the pulse gets longer, but we have not derived a law.

## 8. Known results, with sources

| Result | Source |
| --- | --- |
| Spectrum bound A (integrated-sidelobe version), with main-lobe spoiling | Owen et al., IEEE Radar Conference 2023 |
| Notched spectra have a fundamental dynamic range limit | Owen et al., 2023 |
| Notches near band center degrade achievable sidelobes | Ravenscroft et al., 2017; confirmed by Owen et al., 2023; we measured about 8 dB in the spectrum and 13 dB after realization at N = 512, K = 4 |
| Alternating projections between a spectrum and constant amplitude (PRO-FM, CAN, Gerchberg–Saxton) | Jakabosky et al., 2016; Stoica et al., 2009; Gerchberg and Saxton, 1972 |
| Upper and lower spectral bounds with constant modulus (SHAPE) | Rowe, Stoica and Li, 2014 |
| Peak-sidelobe optimization over the phase with a stopband constraint, 2× oversampled | Owen et al., IEEE International Radar Conference 2025 |
| Gradient of a p-norm sidelobe cost for FM waveforms | Mohr et al., IEEE Transactions on Aerospace and Electronic Systems 2021 |
| A least-squares mismatched receive filter closes much of the gap to bound A | Owen et al., 2023 |

Full citations: [related-work.md](related-work.md).

## 9. Open questions

1. **Bound B:** is it computable at useful N, how far is it above A, and is it
   already published?
2. **The C–B gap:** which algorithm gets closest, and does the gap close with N?
3. **Rule R5:** how smooth must the phase be to survive a real amplifier and
   filters, and what does smoothness cost in notch depth and sidelobes?
4. **Smooth parametric sweeps:** can a few-parameter frequency path (sweep, smooth
   crossing, sweep) reach near C? It would be smooth by construction and trivial to
   generate in hardware. See [how-it-works.md](how-it-works.md), section 9.
5. **Center notches:** how much of the measured 13 dB cost is recoverable in the
   realization step?
6. **Real time:** how few iterations, or how small a lookup table, gives a useful
   waveform within one pulse repetition interval?
7. **Sub-band synthesis** (possibly a separate effort): transmit a clean chirp in
   each allowed piece of the band and combine them in processing. With plain
   correlation the combined spectrum has the same gap, so bound A still applies;
   receive-side gap filling can go beyond it. See the
   [lab notebook](lab-notebook.md), December 1.
