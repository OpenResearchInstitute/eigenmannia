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

## Related work

Almost every building block here is already in the literature. We are grateful to
the authors below and credit them here. This list comes from a first search on
November 30, 2026, not a full review; corrections and additions are very welcome.
Six papers have been checked against the paper itself (marked ✓). Entries marked
‡ were read from the authors' publicly posted PDFs through a summarizing tool, so
their details still need a direct check. Entries marked † are from general knowledge
and have not been checked at all; the rest were checked against abstracts or index
records only.

### How Eigenmannia relates to it

| Piece of Eigenmannia | Closest prior work |
| --- | --- |
| Exact-target projection loop (`ap_flat`, `convex`) | Gerchberg–Saxton error reduction; the CAN algorithm, shown equivalent to Gerchberg–Saxton; PRO-FM (Jakabosky, Blunt and Himed, 2016), which is the same loop applied to FM radar waveforms |
| Spectral mask with upper and lower bounds (`ap_ceiling`, `convex_tol`) | SHAPE (Rowe, Stoica and Li, 2014) |
| Notch plus low sidelobes plus constant envelope in one loop | SCAN (He, Stoica and Li, 2010), SARAP (2016), alternating minimization for optimal peak sidelobe (Huang, Chen and Su) |
| Design a spectrum, then realize it with constant envelope | Phase retrieval for radar waveform optimization (Patton and Rigling, 2012); the method presented by Spencer Markowitz at the RCA Technical Symposium (2026) |
| Convex step: minimum-sidelobe spectrum with notch ceilings | The least-squares optimal null-constrained spectrum of Owen, McCormick, Jones and Blunt (2023): the same problem with an integrated-sidelobe (2-norm) objective where we use peak sidelobe, and the same "beamspoiling" of the main-lobe zone as our K |
| Convex designs leave part of the band unused (our finding 3) | Owen et al. (2023), Fig. 1: at low beamspoiling the smaller supplementary band is "hardly occupied" |
| Sidelobe-aware constant-envelope realization with stopbands (our next step) | Constrained peak-sidelobe optimization of FM waveforms with a stopband-energy constraint (Owen, Felton, Asuzu, Amendolare and Blunt, 2025); gradient-based PCFM optimization (Mohr et al., 2021) |
| Notch cost and center notches (our finding 7) | A "fundamental dynamic range limitation for notched power spectra" (Owen et al., 2023); notching near band center degrading the achievable sidelobe level (Ravenscroft, Blunt, Allen, Martone and Sherbondy, 2017, confirmed by Owen et al., 2023) |
| Real-time notched waveforms on an FPGA | Zero-order reconstruction of waveforms (ZOROW) enabling real-time sense-and-notch radar on an FPGA platform (Mohr, Owen, Blunt and Allen, 2020; Owen et al., 2022) |
| Result depends on the starting waveform | Stagnation in phase retrieval (Gerchberg 1986; Fienup and Wackerman† 1986); "traps and tunnels" (local minima) in Gerchberg–Saxton, discussed by Patton and Rigling (2012) |
| Spectral gaps raise range sidelobes | Sparse-frequency radar waveforms; reconstruction of radar signals with spectral gaps (Hayward, 2013) |
| Mismatched receive filter (statement of work, Phase 1) | Joint transmit and receive design (Lindenfeld†, 2004); commercial notched-waveform software with mismatched filters |

What we hope to add, now that the search has narrowed it: an **open-source**
reference design on widely available hardware (ZCU102 and ADRV9009) with an
over-the-air demonstration in an amateur band; open, reproducible implementations
of SCAN, SHAPE and these methods side by side in the 2× oversampled setting; and a
public characterization of how the starting waveform and the realization step
affect the result. Real-time notched waveforms on an FPGA, the convex optimal
template, and the costs of band-center notches and of unused band are already
published by the University of Kansas group and others, and we credit them here.

### Phase retrieval and alternating projections

- R. W. Gerchberg and W. O. Saxton, "A practical algorithm for the determination of
  phase from image and diffraction plane pictures," *Optik*, vol. 35, pp. 237–246,
  1972. †
- R. W. Gerchberg, "The lock problem in the Gerchberg–Saxton algorithm for phase
  retrieval," *Optik*, vol. 74, p. 91, 1986.
- J. R. Fienup and C. C. Wackerman†, "Phase-retrieval stagnation problems and
  solutions," *Journal of the Optical Society of America A*, vol. 3, p. 1897, 1986.
- L. K. Patton and B. D. Rigling, "Phase retrieval for radar waveform optimization,"
  *IEEE Transactions on Aerospace and Electronic Systems*, vol. 48, no. 4,
  pp. 3287–3302, Oct. 2012, doi:10.1109/TAES.2012.6324705. ✓ Treats the error
  reduction algorithm as alternating projections, defines the "PSD synthesis
  problem" (a constant-modulus waveform whose power spectral density is close to an
  optimal one, which is our convex-then-realize pipeline), and discusses local
  minima ("traps") in Gerchberg–Saxton.
- S. Pinilla, K. V. Mishra, B. M. Sadler and H. Arguello, "Phase retrieval for radar
  waveform design," arXiv:2201.11384, 2022 (revised 2024). Ambiguity-function
  version of the problem.
- Defense Technical Information Center report ADA539196, "Design of unimodular
  sequences using generalized receivers." Shows the CAN algorithm is equivalent to
  Gerchberg–Saxton.

### Unimodular sequences with stopbands and low sidelobes

- P. Stoica, H. He and J. Li, "New algorithms for designing unimodular sequences
  with good correlation properties," *IEEE Transactions on Signal Processing*,
  vol. 57, no. 4, pp. 1415–1425, April 2009. ✓ The CAN algorithm and its
  relatives, which can start from a good existing sequence or a random one.
- H. He, P. Stoica and J. Li, "Waveform design with stopband and correlation
  constraints for cognitive radar," *2nd International Workshop on Cognitive
  Information Processing (CIP)*, Elba Island, Italy, June 2010, pp. 344–349. ✓ The
  SCAN algorithm (and weighted WeSCAN). Our baseline implements its equations
  (2)–(13); results below.
- H. He, J. Li and P. Stoica, *Waveform Design for Active Sensing Systems: A
  Computational Approach*, Cambridge University Press, 2012. Chapter 5,
  "Stopband constraint case."
- W. Rowe, P. Stoica and J. Li, "Spectrally constrained waveform design [SP Tips &
  Tricks]," *IEEE Signal Processing Magazine*, vol. 31, no. 3, pp. 157–162, 2014.
  ✓ SHAPE: find a sequence whose spectrum magnitude lies between lower and upper
  bounds, with a fitted scale factor for energy and phase offset. Our mask step is
  the same idea (our bounds are relative to the passband level, which plays the
  scale factor's role). The paper points to MATLAB code at www.sal.ufl.edu/shape.
- J. Song, P. Babu and D. P. Palomar, "Optimization methods for designing sequences
  with low autocorrelation sidelobes," arXiv:1501.02252 (*IEEE Transactions on
  Signal Processing*, 2015 †). Majorization-minimization, including a
  spectrally constrained version.
- X. Feng, Y. Song, Z. Zhou and Y. Zhao, "Designing unimodular waveform with low
  range sidelobes and stopband for cognitive radar via relaxed alternating
  projection," *International Journal of Antennas and Propagation*, vol. 2016,
  doi:10.1155/2016/6280508. The SARAP method.
- L. Tang, Y. Zhu and Q. Fu, "Fast algorithm for designing periodic/aperiodic
  sequences with good correlation and stopband properties," *EURASIP Journal on
  Advances in Signal Processing*, vol. 2018, article 57.
- C.-W. Huang, L.-F. Chen and B. Su, "Waveform design for optimal PSL under spectral
  and unimodular constraints via alternating minimization," arXiv:2210.08564.
  Reports better peak sidelobe and stopband attenuation than SCAN.
- H. Brenner, K. Hampel and M. Pollard, "On the geometry of radar waveform design
  with constraints," arXiv:2610.17290, 2026. Riemannian-manifold optimization for
  unit-modulus signals with stopbands, compared against SHAPE.
- "Alternate projections technique for radar waveform design," HAL archive
  hal-00425900. Sparse-frequency waveforms with band-suppression and range-sidelobe
  constraints.
- "Designing single/multiple sparse frequency waveforms with sidelobe constraint,"
  *IET Radar, Sonar & Navigation*, doi:10.1049/iet-rsn.2009.0255.
- M. J. Lindenfeld, "Sparse frequency transmit-and-receive waveform design," *IEEE
  Transactions on Aerospace and Electronic Systems*, vol. 40, no. 3, 2004. †

### Spectrally shaped and notched FM waveforms (University of Kansas Radar Systems Lab)

This group works on almost exactly our regime: constant-envelope, oversampled FM
waveforms with spectral notches, demonstrated in loopback and open air.

- J. W. Owen, P. M. McCormick, C. C. Jones and S. D. Blunt, "On the optimality of
  spectrally notched radar waveform & filter designs," *IEEE Radar Conference*
  (RadarConf23), San Antonio, TX, May 2023, doi:10.1109/RADARCONF2351548.2023.10149601.
  ✓ Finds the least-squares (integrated-sidelobe) optimal power spectrum subject to
  notch ceilings, a convex problem with a unique global optimum, and uses it as a
  bound: "a fundamental dynamic range limitation for notched power spectra." Main-lobe
  widening is done by zeroing autocorrelation rows ("beamspoiling"), the same role as
  our K. Reports that the smaller band beside a notch is hardly occupied at low
  beamspoiling, and confirms that notching near band center degrades the achievable
  sidelobe level. Realizes the template with PRO-FM plus ZOROW, then applies a
  least-squares mismatched filter, which closes much of the remaining gap with modest
  mismatch loss. Also finds that simple tapering of notch edges is near-optimal and
  cheap enough for real time.
- B. Ravenscroft, S. D. Blunt, C. Allen, A. Martone and K. Sherbondy, "Analysis of
  spectral notching in FM noise radar using measured interference," *IET
  International Conference on Radar Systems*, Belfast, UK, October 2017. Earlier
  finding that notches near band center degrade the achievable sidelobe level.
- J. Jakabosky, B. Ravenscroft, S. Blunt and A. Martone, "Gapped spectrum shaping
  for tandem-hopped radar/communications & cognitive sensing," *IEEE Radar
  Conference*, Philadelphia, PA, May 2016. Tapered notch edges.
- B. Ravenscroft, J. Owen, S. Blunt, A. Martone and K. Sherbondy, "Optimal
  mismatched filtering to address clutter spread from intra-CPI variation of
  spectral notches," *IEEE Radar Conference*, Boston, MA, April 2019.
- C. A. Mohr, J. W. Owen, S. D. Blunt and C. T. Allen, "Zero-order reconstruction
  optimization of waveforms (ZOROW) for modest DAC rates," *IEEE International Radar
  Conference*, Washington, DC, May 2020. Basis of the real-time FPGA sense-and-notch
  demonstrations.
- J. W. Owen, C. C. Jones, P. M. McCormick, D. G. Felton, M. B. Heintzelman,
  J. E. Quirk and S. D. Blunt, "Analysis of spectrally efficient random FM radar
  waveforms" (SWiFTE), posted at ittc.ku.edu/~sdblunt/papers/IntRC24_SWIFTE.pdf. ‡
  Compares PRO-FM, frequency template error (FTE), log-FTE, temporal template error
  (TTE) and a spectrally weighted FTE, with contiguous and notched spectra and a
  30 dB notch; discusses overfitting of deep notches and a resolution-versus-
  sidelobe tradespace.
- J. Owen, D. Felton, P. Asuzu, V. Amendolare and S. Blunt, "Hybrid random FM
  waveforms for enhanced range sidelobe performance," *IEEE International Radar
  Conference*, Atlanta, GA, May 2025, posted at
  ittc.ku.edu/~sdblunt/papers/IEEE_IntRadar25_Hybrid.pdf. ‡ Minimizes a p-norm of the
  autocorrelation sidelobes (p = 8 approximating peak sidelobe) directly over the
  phase of a constant-modulus waveform, subject to a stopband-energy constraint, with
  an augmented Lagrangian and L-BFGS, starting from a nonlinear FM chirp plus a small
  random phase perturbation. The stopbands are the outer halves of the digital
  frequency band, the same 2× oversampled setting we use.
- C. A. Mohr, P. M. McCormick, C. A. Topliff, S. D. Blunt and J. M. Baden,
  "Gradient-based optimization of PCFM radar waveforms," *IEEE Transactions on
  Aerospace and Electronic Systems*, vol. 57, no. 2, pp. 935–956, April 2021,
  doi:10.1109/TAES.2020.3037403. ✓ Gradient descent on a generalized integrated
  sidelobe level (GISL, a p-norm of the sidelobes; p = 2 is ISL, large p approaches
  peak sidelobe) for polyphase-coded FM waveforms, with an explicit oversampling
  factor relative to the 3 dB bandwidth. The gradient's derivation is in an appendix.
- S. D. Blunt, M. Cook, J. Jakabosky et al., "Polyphase-coded FM (PCFM) radar
  waveforms, part I: implementation," *IEEE Transactions on Aerospace and
  Electronic Systems* (accepted version posted at ittc.ku.edu/~sdblunt/papers).
- J. Jakabosky, S. D. Blunt and B. Himed, "Spectral-shape optimized FM noise radar
  for pulse agility," *IEEE Radar Conference*, Philadelphia, PA, May 2016 (PRO-FM:
  alternating projections between a spectral template and constant envelope).
- J. Jakabosky, S. D. Blunt and A. Martone, "Incorporating hopped spectral gaps into
  nonrecurrent nonlinear FMCW radar emissions," *IEEE CAMSAP*, 2015, pp. 281–284,
  doi:10.1109/CAMSAP.2015.7383791.
- B. Ravenscroft, J. W. Owen, J. Jakabosky, S. D. Blunt, A. F. Martone and
  K. D. Sherbondy, "Experimental demonstration and analysis of cognitive spectrum
  sensing and notching for radar," *IET Radar, Sonar & Navigation*, vol. 12,
  pp. 1466–1475. Also: J. Owen et al., "Real-time experimental demonstration and
  evaluation of open-air sense-and-notch radar," *IEEE Radar Conference*, 2022.
  Closest prior hardware demonstrations of what Eigenmannia is building toward.
- U.S. Patent 11,644,531, "Devoid clutter capture and filling (DeCCaF) to compensate
  for intra-CPI spectral notch variation" (Owen, Ravenscroft, Blunt). Uses Tukey
  tapers on notch edges.

### Peak-sidelobe design with stopbands (sequence design)

- M. Alaee, A. Aubry, A. De Maio, M. M. Naghsh and M. Modarres-Hashemi, "A
  coordinate-descent framework to design low PSL/ISL sequences," arXiv:1612.05880.
  A related coordinate-descent design of discrete-phase sequences with stopband and
  peak-sidelobe constraints for cognitive radar comes from the same group
  (University of Luxembourg repository).
- J. Liang, H. C. So, J. Li and A. Farina, "Unimodular sequence design based on
  alternating direction method of multipliers," *IEEE Transactions on Signal
  Processing*, vol. 64, no. 20, pp. 5367–5381, October 2016,
  doi:10.1109/TSP.2016.2597123.
- "PCFM radar waveform design with spectral and correlation considerations"
  (ResearchGate record). Reports performance bounds on range resolution and range
  sidelobe level for waveforms with spectral notches. Authors and venue to be
  confirmed.

### Constant-envelope FM and spectral gaps

- S. D. Blunt and colleagues, University of Kansas: polyphase-coded FM (PCFM) and
  continuous phase modulation of codes into constant-envelope nonlinear FM
  waveforms. †(exact titles to be added)
- S. D. Hayward, "Reconstruction of radar waveforms with spectral gaps using an
  autoregressive model," *Mathematics in Defence*, 2013. Missing spectrum raises
  range sidelobes after pulse compression.

### Practice, patents and tools

- Technology Service Corporation, "Spectrally compliant waveforms for wideband
  radar," *Microwave Journal*. Constant-envelope notched waveforms for Army
  synthetic aperture radar, with mismatched filters for the notch-induced sidelobes.
- Sandia National Laboratories report SAND2014-15907 (OSTI 1323319) on spectral
  notching of radar transmissions.
- U.S. Patent 8,830,120, "Prescribed modulus chirp-like waveforms with multiple
  frequency notches."
- U.S. Patent 9,645,227, "Waveform frequency notching."
- U.S. Patent 8,050,880, "Generation of a constant envelope signal."
- U.S. Patent 10,393,865, "Phase retrieval algorithm for generation of constant time
  envelope with prescribed Fourier transform magnitude signal."
- U.S. Patent 10,746,862, "Short range radar cohabitation." Argues that deep
  spectral nulling needs a non-monotonic frequency sweep.
- MathWorks, "Synthesizing gapped LFM waveform with spectral mask requirements,"
  Radar Toolbox example (since R2024b).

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

### Characterization sweeps

`prototype/sweep.py` writes one table per sweep to [results/sweeps/](results/sweeps/);
`prototype/plot_sweeps.py` summarizes them in
[characterization.png](results/sweeps/characterization.png). The tables are the full
data. A new metric, **passband occupancy**, is the share of allowed passband bins
within 10 dB of the passband mean, so a design that quietly gives up part of the
band shows it in the numbers.

![Characterization summary](results/sweeps/characterization.png)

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

### Baseline: SCAN

`prototype/scan_baseline.py` implements SCAN from equations (2)–(13) of He, Stoica
and Li (2010), checked against the paper. Two built-in checks pass: λ = 0 behaves as
CAN (integrated sidelobe level of a random start drops from 0.5 to −12.7 dB), and
λ = 1 reproduces our ceiling-only loop with an infinitely deep ceiling to within
3 × 10⁻¹⁴. Our stopband for SCAN is everything outside the allowed passband: the
protected band and all out-of-band bins. A new metric, **out-of-band mean**, is the
average out-of-band power relative to the passband mean (our mask allows −30 dB).

N = 512, our default parameters, 2000 passes, stopband grid Ñ = 2N (Ñ = 10N gave
nearly the same numbers; full table in [results/sweeps/scan_N512.csv](results/sweeps/scan_N512.csv)):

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

### Using the whole band: a passband floor

The convex step now takes an optional `passband_floor_db`: every allowed bin must
carry at least that much power relative to a flat spectrum, so the design cannot buy
sidelobes by dropping part of the band. Sweep in
[results/sweeps/floor.csv](results/sweeps/floor.csv) (N = 512).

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

### What a center notch costs

The convex step now also takes an optional `mainlobe_mask`: lags inside the main-lobe
zone (1 to K − 1) must stay below a reference main lobe plus the sidelobe level. The
reference is a Hann-tapered band whose first null falls at lag K, so the main lobe may
be as wide as K allows but cannot grow a shoulder. This closes the blind spot that let
a center notch hide a −5 dB shoulder at lag 3. Sweep in
[results/sweeps/mainlobe.csv](results/sweeps/mainlobe.csv).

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

### Baseline: SHAPE

`prototype/shape_baseline.py` is an independent Python port of SHAPE from the
step-by-step algorithm box in Rowe, Stoica and Li (2014), checked against the paper.
We did not use the authors' MATLAB code, so this is a separate implementation for
comparison. Two checks pass: an unconstrained iteration returns its input (to
6 × 10⁻¹⁶), and the envelope stays exactly constant. The bounds use the same mask
settings as our designs. N = 512, 2000 iterations; full table in
[results/sweeps/shape_N512.csv](results/sweeps/shape_N512.csv).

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

### Next questions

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

## Running it

```bash
pip install numpy scipy matplotlib cvxpy
python prototype/notched_waveform.py --N 256 --K 4 --outdir results
```

Characterization sweeps (about 8 minutes on two cores) and their summary plot:

```bash
python prototype/sweep.py && python prototype/plot_sweeps.py   # from the repository root
```

SCAN and SHAPE baselines (about a minute each) and their built-in checks:

```bash
python prototype/scan_baseline.py --check
python prototype/scan_baseline.py --N 512
python prototype/shape_baseline.py --check
python prototype/shape_baseline.py --N 512
```

Floor and main-lobe sweeps (about 8 minutes): `python prototype/sweep.py floor mainlobe`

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
