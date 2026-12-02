# Eigenmannia: Notched Constant-Envelope Waveforms

An open-source study and reference design for **radar waveforms that avoid a
protected frequency band while keeping a constant envelope**, with the goal of
running in real time on Open Research Institute (ORI) field-programmable gate array
(FPGA) hardware: a ZC706 board with an ADRV9009 transceiver, in the 5.65 GHz amateur
band.

The name comes from *Eigenmannia*, the glass knifefish. When a neighbor's electric
signal comes close to its own frequency, it shifts away so that both fish can keep
sensing: the jamming avoidance response. This project asks a radar to do the same.

## The problem in brief

A radar pulse here is a list of samples that all have the same amplitude, so the
transmitter's power amplifier can run flat out. The only freedom is each sample's
phase, which sets how fast the frequency sweeps at each moment. We want to choose
those phases so that:

1. almost no energy (about −30 dB) lands in a protected band used by someone else,
2. the radar's range response has low sidelobes, so weak targets are not hidden next
   to strong ones, and
3. range resolution stays near 1 m (150 MHz of bandwidth).

There is no formula for the best answer. This repository documents what is known,
what we have measured, and what is still open, including our wrong turns.

## Where things stand

| Design (N = 512 samples, 1.7 µs) | Notch, mean / worst bin | Peak sidelobe | Band used | Resolution |
| --- | --- | --- | --- | --- |
| Plain linear FM chirp (reference) | none | −13.5 dB | all | 1 m |
| Ceiling-only alternating projections | −34.8 / −29.7 dB | −11.4 dB | 97% | 1 m |
| SHAPE with ±6 dB passband, from a convex start | −30.2 / −24.1 dB | −20.7 dB | 99.5% | 2 m |

Main lessons so far: deep notches are easy; deep notches with low sidelobes at full
resolution are hard; the starting waveform largely sets the sidelobes; notches near
band center cost about 8 dB of sidelobe level in the spectrum itself. Much of the
underlying theory is already published, mainly by the University of Kansas Radar
Systems Lab; we credit it in [related work](docs/related-work.md). What this project
adds is an open, reproducible implementation with baselines, and a hardware
demonstration. All numbers are simulations; nothing has been on hardware yet.

## Documentation

Read in this order:

| Document | What it covers |
| --- | --- |
| [How it works](docs/how-it-works.md) | Plain-language explanation with real numbers and figures: phases on a circle, the dwell rule, the range response, the design loop, a mechanical analogy |
| [Problem statement](docs/problem-statement.md) | The precise problem, notation, rules, provable bounds, and open questions |
| [Results](docs/results.md) | Everything measured so far, with links to the data |
| [Metrics](docs/metrics.md) | Exact definition of every number, with limitations |
| [Lab notebook](docs/lab-notebook.md) | Dated record of what we tried, including wrong turns |
| [Related work](docs/related-work.md) | Prior work we build on, with which papers were checked in full |
| [Glossary](docs/glossary.md) | Every term and acronym |
| [Statement of work](docs/statement-of-work.md) | Project phases and plan |
| [Hardware station](docs/hardware-station.md) | The Remote Labs test station: parts, cabled loopback wiring, remote access, acceptance test |
| [The talk, as we heard it](docs/the-talk.md) | Notes on the presentation that started the project |

## Running it

Python 3.13 with the package versions in `requirements.txt`. All commands run from
the repository root.

```bash
pip install -r requirements.txt

# Main comparison of six designs: metrics as JSON, plus a spectrum and range plot
python prototype/notched_waveform.py --N 512 --K 4 --outdir results/N512

# Baselines and their built-in checks (about a minute each)
python prototype/scan_baseline.py --check
python prototype/scan_baseline.py --N 512
python prototype/shape_baseline.py --check
python prototype/shape_baseline.py --N 512

# Characterization sweeps (several minutes each; all of them take about 20 minutes)
python prototype/sweep.py                       # or name sweeps: tolerance notch length ...
python prototype/plot_sweeps.py

# Experiments recorded in the lab notebook, and the figures in How it works
python prototype/notebook_experiments.py
python prototype/explain_figures.py
```

Options for `notched_waveform.py`: `--N` (samples per pulse), `--K` (main-lobe zone),
`--tol-db` (passband tolerance, default 6), `--notch-cap-db` (notch ceiling, default
−45) and `--iters` (projection passes, default 2000).

Every result file records the git commit and package versions that produced it.

## Contributing

Corrections are especially welcome: a wrong number, a misread paper, a missing
citation. Please open an issue. ORI maintainers merge all changes.

## License and attribution

Open source, CERN-OHL-W version 2.0. The project was started by Spencer Markowitz's
talk at the Radio Club of America Technical Symposium (November 21, 2026); credit for
the method as presented there is his, and any errors of interpretation are ours.
Credit for the published methods we build on belongs to their authors, listed in
[related work](docs/related-work.md).

## Public availability

This project is available to the general public at no cost from its first commit.
It is based on a public presentation (Radio Club of America Technical Symposium,
New York, November 21, 2026) and on published methods in the open literature. It
contains no proprietary, controlled, or non-public information.
