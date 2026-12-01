# How it works

A plain-language walk through the ideas behind Eigenmannia, with real numbers from
our own waveforms. No prior radar background is assumed. For the precise
mathematical statement, see [problem-statement.md](problem-statement.md); for
acronyms, the [glossary](glossary.md).

Every number and figure here comes from `prototype/explain_figures.py`, which you can
run to reproduce them. The setting is the one used throughout the repository: a
1.71 µs pulse of 512 samples at 300 MHz, sweeping 150 MHz, with a protected band from
+17.5 to +42.5 MHz.

## 1. A waveform is a list of points on a circle

What the digital-to-analog converter (DAC) plays is a list of samples, each an (I, Q)
pair. **Constant envelope** means every pair has magnitude exactly 1, so every
sample sits on the unit circle. The transmitter is fully on for the whole pulse;
nothing is switched off or interrupted.

So the only thing we get to choose for each sample is **where on the circle it sits:
its angle, or phase**. The whole waveform is a list of 512 angles.

The first four samples of our plain chirp:

| Sample n | I | Q | Magnitude | Angle |
| --- | --- | --- | --- | --- |
| 0 | 1.000 | 0.000 | 1.000 | 0.0° |
| 1 | 0.003 | −1.000 | 1.000 | −89.8° |
| 2 | −1.000 | −0.012 | 1.000 | −179.3° |
| 3 | −0.028 | 1.000 | 1.000 | +91.6° |

![First four samples on the unit circle](figures/unit-circle.png)

## 2. Frequency is how far the angle turns per sample

Picture a dial turned once per sample, every 3.33 ns. **How far it turns each tick is
the frequency at that moment:**

    frequency = (turn per sample in degrees / 360°) × 300 MHz

| Turn per sample | Frequency |
| --- | --- |
| +90° | +75 MHz (top of the band) |
| 0° | 0 MHz (band center) |
| −90° | −75 MHz (bottom of the band) |

In the table above, sample 0 to sample 1 turns −89.8°, so the pulse starts at
−74.9 MHz. In equation form, with phase φ(t), the instantaneous frequency is
f(t) = (1/2π) dφ/dt: the rate at which the angle turns.

The protected band, +17.5 to +42.5 MHz, corresponds to **turns of 21° to 51° per
sample**. Keeping energy out of it means rarely turning the dial by those amounts.

## 3. A chirp turns a little more each tick

A plain **linear FM chirp**, the same kind of sweep LoRa uses, turns the dial by a
steadily growing amount: here, **0.35° more each sample**.

| Where in the pulse | Turn per sample | Frequency |
| --- | --- | --- |
| Start (sample 0) | −89.8° | −74.9 MHz |
| Middle (sample 256) | +0.2° | +0.1 MHz |
| End (sample 510) | +89.5° | +74.6 MHz |

That is the straight solid line in the figure below. In equations: phase
φ(t) = π(B/T)t² gives frequency f(t) = (B/T)t, a straight line sweeping bandwidth B
in time T.

![Frequency at each moment of the pulse](figures/instantaneous-frequency.png)

## 4. The dwell rule: time spent at a frequency becomes power there

For a sweeping waveform, **the power at a frequency is roughly proportional to how
long the sweep lingers there**: 1 / |df/dt| at the moment it passes. This is the
principle of stationary phase, and it is the key to everything else.

- A constant sweep rate spends equal time everywhere, so the spectrum is flat. That
  is the solid line in the spectrum figure below.
- To make a notch, spend almost no time in the protected band.

![Power spectra of the three waveforms](figures/spectra.png)

## 5. Why simply jumping over the band is not enough

The dashed line does the obvious thing: it sweeps up to the protected band, leaps
straight across, and continues. Phase stays continuous, but frequency changes
abruptly. It spends no time at all in the band, yet the notch is only **−9.7 dB**.

The reason is that an abrupt change is a sharp corner in the waveform, and sharp
corners spread energy across the whole spectrum ("splatter"). Some of that splatter
lands right back in the protected band. The dwell rule only holds for smooth sweeps.

## 6. The range picture depends only on the power spectrum

A radar receiver correlates the echo with the transmitted pulse (the matched
filter). The output, as a function of delay, is the pulse's **autocorrelation**, and
a basic theorem (Wiener–Khinchin) says the autocorrelation is the inverse Fourier
transform of the power spectrum. Two consequences:

- **Resolution comes from the total span.** Range resolution is about
  c / (2B) = 3×10⁸ / (2 × 150×10⁶) = **1 m**.
- **Sidelobes come from the spectrum's shape.** A flat spectrum gives sidelobes at
  about −13 dB (the plain chirp measures −13.5 dB). A hole in the spectrum adds
  ripples in range.

This is the same relationship as an antenna's aperture and its beam pattern: they are
a Fourier pair too. A notch in the middle of the band behaves like central blockage
of a dish by its feed, which raises the near-in sidelobes. A notch near the band edge
costs much less, like blockage near the rim.

## 7. The design loop

There is no formula that gives the perfect sweep, so we iterate. Each pass does four
things:

1. **Fast Fourier transform (FFT)** the waveform to get its spectrum.
2. **Push the spectrum toward the rules.** Each bin's magnitude is clipped into an
   allowed range (the notch at or below its ceiling, out-of-band at or below −30 dB),
   keeping its phase.
3. **Inverse FFT** back to time. The amplitude is now a little lumpy.
4. **Set every sample's amplitude back to 1**, keeping its angle. This step is what
   keeps the transmitter fully on, and the loop always ends on it.

Each pass nudges the angles, which means the sweep speed, a little. After a few
hundred passes the notch is deep. This is the method of alternating projections; the
same loop is known as error reduction (Gerchberg–Saxton) in optics and as PRO-FM in
FM radar. See [related-work.md](related-work.md).

A refinement used in some of our designs comes first: a **convex step** picks the
best target spectrum for the range picture before the loop starts. That is possible
because of section 6: the autocorrelation is a linear function of the power
spectrum, so choosing the spectrum is a convex optimization with a guaranteed best
answer. The hard part, which no one has a formula for, is making that spectrum with
constant amplitude.

## 8. What the designed waveform actually looks like

The dotted line in the frequency figure is the result of the loop (the "ceiling-only"
design). It is a bent chirp:

- It follows the straight chirp, then **hovers just below the band** (about
  +13 MHz) around 1.0 to 1.2 µs.
- It **leaps across** the band.
- It **hovers just above it** (about +45 MHz), then finishes the sweep.

Its notch is **−34.8 dB** and its peak sidelobe −11.4 dB, at 1 m resolution.

Two honest observations:

- **The hovering piles energy against the notch edges.** The spectrum figure shows
  peaks of about +7 dB just outside the band. That energy has to go somewhere.
- **The raw sweep is jittery.** The figure averages over 9 samples. The actual turns
  for samples 340 to 360 are
  `21, 3, −9, −11, −2, 15, 29, 37, 39, 35, 22, 1, −16, −20, −17, 4, 31, 47, 54, 60, 62`
  degrees: not smooth at all. In fact 9.2% of all its turns land in the forbidden 21°
  to 51° range, and the notch is still −34.8 dB. The contributions of those jitters
  cancel each other inside the notch. That cancellation is what the loop finds and
  the simple jump does not. Whether real amplifiers and filters tolerate this jitter
  is an open question (rule R5 in the problem statement).

## 9. A mechanical picture: a pen that cannot lift

This analogy is ours, offered as intuition. Imagine a chart-recorder pen sweeping
across a paper strip:

| Pen plotter | Radar waveform |
| --- | --- |
| Pen position across the strip | Instantaneous frequency |
| Ink density at each spot (how long the pen lingered) | Power at that frequency (the dwell rule) |
| A stripe that must stay nearly ink-free | The protected band |
| The pen can never lift off the paper | Constant envelope: the transmitter never turns off |
| Yanking the pen across the stripe makes the arm ring and spatter ink | An abrupt frequency jump splatters energy across the spectrum |
| A smooth, shaped crossing: slow, cross quickly but smoothly, settle | The designed waveform's hover, leap, hover |

Three areas of control engineering map onto this (recalled from general knowledge,
not yet checked against sources):

- **Input shaping** (Singer and Seering, around 1990) shapes a crane's or robot
  arm's move command so it contains almost no energy at the structure's resonant
  frequency. That is designing a command with a spectral notch, the same idea as
  ours.
- **Minimum-jerk and S-curve motion profiles** make fast moves without shaking.
- **Iterative learning control** repeats the same move and corrects the whole
  trajectory from the last attempt's error, much as each pass of the design loop
  corrects the whole waveform.

Where the analogy breaks: ink cannot cancel ink, but waves can cancel waves. The
design loop arranges the splatter to cancel itself inside the notch (section 8). A
pen plotter has nothing like that.

The analogy suggests a method worth testing (open question 4 in the problem
statement): **design the pen's path directly as a smooth curve with a few knobs**,
such as the sweep rate before and after the band, how long the crossing takes, and
the crossing's shape, then optimize those few numbers. It would be smooth by
construction, and in hardware it is just a phase accumulator (a numerically
controlled oscillator) stepping through a frequency profile. Related prior work:
tapered notch edges (Jakabosky et al., 2016) and a gradual notch-sidewall transition
in Sandia's notching patent (U.S. Patent 9,645,227).

## 10. What this can and cannot do

- **Power.** Detection depends on pulse energy, which is peak power times duration.
  A long chirp at modest peak power detects as well as a short, high-power pulse and
  still resolves 1 m, because resolution comes from bandwidth, not pulse length
  (pulse compression). Constant envelope lets the power amplifier run saturated, at
  full efficiency. The notch itself costs a little energy. It helps indirectly: when
  an interferer sits in the notch, the receiver can cut it out at almost no cost to
  the echo, which lowers the floor the echo must rise above.
- **Coexistence, not stealth.** The notch keeps the radar's energy out of another
  user's channel, so the radar does not interfere with them. It does not hide the
  radar: it is still loud everywhere else in its 150 MHz, and any receiver outside the
  notch sees it plainly. (Amateur rules require station identification anyway.)
- **Resolution.** About 1 m with 150 MHz. The notch alone barely changes that.
  Lowering sidelobes by widening the main lobe (larger K) costs resolution: our best
  balanced design so far is at 2 m. A least-squares mismatched receive filter is the
  most promising way back toward 1 m with low sidelobes (Owen et al., 2023).
