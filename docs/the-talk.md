# The talk, as we heard it

Notes on Spencer Markowitz's presentation at the Radio Club of America Technical
Symposium (New York, November 21, 2026), written on the day. This is our
interpretation, not the speaker's text. Our own method has since moved on (a
spectral mask instead of an exact target, a passband floor, a main-lobe mask, and
the baselines in [results.md](results.md)), but these notes record the starting
point.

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
