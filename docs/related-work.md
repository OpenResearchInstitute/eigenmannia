# Related work

See [problem-statement.md](problem-statement.md) section 8 for how these results
map onto the problem, and the [glossary](glossary.md) for acronyms.

Almost every building block here is already in the literature. We are grateful to
the authors below and credit them here. This list comes from a first search on
November 30, 2026, not a full review; corrections and additions are very welcome.
Six papers have been checked against the paper itself (marked ✓). Entries marked
‡ were read from the authors' publicly posted PDFs through a summarizing tool, so
their details still need a direct check. Entries marked † are from general knowledge
and have not been checked at all; the rest were checked against abstracts or index
records only.

## How Eigenmannia relates to it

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

## Phase retrieval and alternating projections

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

## Unimodular sequences with stopbands and low sidelobes

- P. Stoica, H. He and J. Li, "New algorithms for designing unimodular sequences
  with good correlation properties," *IEEE Transactions on Signal Processing*,
  vol. 57, no. 4, pp. 1415–1425, April 2009. ✓ The CAN algorithm and its
  relatives, which can start from a good existing sequence or a random one.
- H. He, P. Stoica and J. Li, "Waveform design with stopband and correlation
  constraints for cognitive radar," *2nd International Workshop on Cognitive
  Information Processing (CIP)*, Elba Island, Italy, June 2010, pp. 344–349. ✓ The
  SCAN algorithm (and weighted WeSCAN). Our baseline implements its equations
  (2)–(13); results in [results.md](results.md).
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

## Spectrally shaped and notched FM waveforms (University of Kansas Radar Systems Lab)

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

## Peak-sidelobe design with stopbands (sequence design)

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

## Constant-envelope FM and spectral gaps

- S. D. Blunt and colleagues, University of Kansas: polyphase-coded FM (PCFM) and
  continuous phase modulation of codes into constant-envelope nonlinear FM
  waveforms. †(exact titles to be added)
- S. D. Hayward, "Reconstruction of radar waveforms with spectral gaps using an
  autoregressive model," *Mathematics in Defence*, 2013. Missing spectrum raises
  range sidelobes after pulse compression.

## Practice, patents and tools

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
