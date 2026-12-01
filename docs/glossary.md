# Glossary

Terms and acronyms used in this repository, in alphabetical order.

| Term | Meaning |
| --- | --- |
| ADRV9002 | A narrower-band Analog Devices transceiver (about 40 MHz) that ORI uses elsewhere; too narrow for this project. |
| ADRV9009 | Analog Devices wideband transceiver on a plug-in (FMC) card; our planned radio. About 200 MHz receive bandwidth. |
| Alternating projections | Repeatedly forcing a signal to satisfy one set of rules, then another, until it satisfies both as closely as possible. Here: spectrum rules, then constant amplitude. |
| Ambiguity function | A radar waveform's response as a function of both delay (range) and Doppler (speed). Not yet measured here. |
| Autocorrelation | A waveform compared with delayed copies of itself. A matched-filter radar's range response. |
| Beamspoiling | Owen et al.'s term for deliberately widening the main lobe to lower sidelobes. Our K parameter does the same. |
| CAN | Cyclic Algorithm New: an alternating-projection method for constant-modulus sequences with low sidelobes (Stoica, He and Li, 2009). |
| CERN-OHL-W | CERN Open Hardware Licence, weakly reciprocal variant, version 2.0: this project's license. |
| Chirp | A pulse whose frequency sweeps across a band. A linear FM chirp sweeps at a constant rate. |
| Constant envelope, constant modulus, unimodular | Every sample has the same amplitude. Lets a power amplifier run saturated at full efficiency. |
| Convex problem | An optimization problem with one bowl-shaped valley, so the best answer can be found and proven. |
| CSV | Comma-separated values: the plain-text tables in `results/`. |
| DAC | Digital-to-analog converter. |
| dB | Decibel: 10 log₁₀ of a power ratio. −30 dB is one-thousandth of the power. |
| DFT, IDFT | Discrete Fourier transform and its inverse: converting between a list of samples and its spectrum. |
| DSP | Digital signal processing. |
| Dwell rule | Our name for the principle of stationary phase as used here: a sweep's power at a frequency is roughly proportional to the time it spends there. |
| FFT | Fast Fourier transform: a fast way to compute the DFT. |
| FM | Frequency modulation. |
| FMC | FPGA Mezzanine Card: the plug-in card standard the ADRV9009 board uses. |
| FPGA | Field-programmable gate array: reconfigurable digital hardware. |
| Gerchberg–Saxton | The original alternating-projection algorithm, from optics (1972). |
| I/Q | In-phase and quadrature: the two parts of a complex baseband sample. |
| IF | Intermediate frequency. See zero-IF. |
| Input shaping | A control-engineering method that shapes a move command so it avoids exciting a structure's resonance. |
| Instantaneous frequency | The frequency at one moment: the rate at which the phase turns. |
| ISL | Integrated sidelobe level: the total energy in the range sidelobes, relative to the peak. |
| ITAR, EAR | U.S. export-control regulations (International Traffic in Arms Regulations; Export Administration Regulations). Both exempt information already published in the public domain. |
| K | Our main-lobe zone half-width, in samples. Larger K allows a wider main lobe and lower sidelobes. |
| LFM | Linear frequency modulation: a chirp whose frequency sweeps at a constant rate. |
| LoRa | A long-range, low-power radio system whose signals are chirps. |
| Main lobe | The central peak of the range response. Its width sets range resolution. |
| Matched filter | A receiver that correlates the echo with the transmitted pulse. It maximizes signal-to-noise ratio. |
| Mismatched filter | A receiver filter deliberately different from the pulse, trading a little signal-to-noise ratio for lower sidelobes. |
| NCO | Numerically controlled oscillator: digital hardware that turns a phase by a programmable amount each clock tick. |
| NLFM | Nonlinear frequency modulation: a chirp whose sweep rate varies. |
| Notch, protected band | A frequency range where the radar must put almost no energy, to avoid interfering with another user. |
| Occupancy | Our metric: the share of the allowed band that carries a reasonable amount of power. See [metrics.md](metrics.md). |
| ORI | Open Research Institute. |
| Out-of-band | Frequencies outside the radar's swept band. |
| PCFM | Polyphase-coded FM: an FM waveform built from a smoothed sequence of phase codes (University of Kansas). |
| Phase | The angle of a sample on the unit circle. |
| PRO-FM | Pseudo-random optimized FM: alternating projections between a spectral template and constant amplitude, applied to FM radar (University of Kansas). |
| PSD | Power spectral density: how a signal's power is spread across frequency. |
| PSL | Peak sidelobe level: the largest range sidelobe, relative to the peak. |
| Pulse compression | Transmitting a long, wideband pulse and compressing it in the receiver, to get the energy of a long pulse with the resolution of a short one. |
| Range resolution | The smallest separation at which two targets appear distinct: about c / (2B). |
| RCA | Radio Club of America. |
| RMS | Root mean square: the square root of the average of the squares. |
| SARAP | Spectral Approximation Relaxed Alternating Projection: a stopband waveform-design method (2016). |
| SCAN | Stopband CAN: CAN with an added stopband term (He, Stoica and Li, 2010). |
| Semidefinite relaxation | A way to turn some hard problems into convex ones, giving a provable bound. See bound B in the problem statement. |
| SHAPE | A method for constant-modulus sequences whose spectrum stays between upper and lower bounds (Rowe, Stoica and Li, 2014). |
| Sidelobes | Smaller peaks in the range response away from the main lobe. They can hide weak targets near strong ones. |
| Stationary phase | The mathematical principle behind the dwell rule. |
| Time-bandwidth product | Pulse length times swept bandwidth. Larger values allow finer spectral shaping. |
| VHDL | VHSIC (very high speed integrated circuit) Hardware Description Language: the language for ORI's FPGA designs. |
| ZCU102 | AMD (Xilinx) Zynq UltraScale+ evaluation board: our planned FPGA platform. |
| Zero-IF | A radio architecture that converts directly between baseband and RF, with no intermediate frequency. Tends to have a spur at band center from local oscillator leakage. |
| ZOROW | Zero-order reconstruction optimization of waveforms: a University of Kansas method enabling real-time notched waveforms on an FPGA. |
