# Eigenmannia hardware station (Remote Labs)

How to set up, check and use the Eigenmannia test station in ORI Remote Labs: a
ZC706 FPGA board with an ADRV9009 radio card, wired as a **cabled loopback** so that
nothing radiates. Written for the person building the station; no radar background
needed.

**Station owner:** Paul (setup and maintenance). **Users:** Eigenmannia contributors,
through Remote Labs access.

Every fact below is marked as one of:
- **Documented**: from Analog Devices' published documentation (sources at the end).
- **To verify**: from memory or inference; check it on the real station and update
  this page.

## 1. What the station is for

The first hardware goal (Phase 3a in the [statement of work](statement-of-work.md))
needs **no custom FPGA logic**. A laptop anywhere computes a radar waveform, loads it
into the radio's transmit buffer, the radio plays it continuously, and the laptop
captures what comes back through a cable and measures the notch and range response.
Everything runs on Analog Devices' standard reference design.

The station also injects a second signal, a narrowband "interferer", into the
protected band, so we can test how well the notch avoids it.

## 2. At a glance

    ZC706 (Zynq-7045 FPGA + ARM, Linux)
      └─ FMC HPC connector
          └─ ADRV9009-W/PCBZ radio card
               TX1 ─► 30 dB attenuator ─┐
                                        ├─► 2-way combiner ─► 10 dB attenuator ─► ORX1 input
               TX2 ─► 30 dB attenuator ─┘
               RX1, RX2, ORX2 ─► 50-ohm terminations
      Ethernet ─► Remote Labs network (remote control and data)
      USB serial ─► station computer (console, for recovery)
      Power ─► remotely switchable outlet

- **TX1** carries the radar waveform.
- **TX2** carries the interferer.
- Both are combined into the **observation receiver (ORX1)**, which is our radar
  receiver for loopback (section 5 explains why).
- Attenuator values are starting points, not verified safe limits; see section 4.

## 3. Parts list

| Item | Have? | Why |
| --- | --- | --- |
| ZC706 evaluation board (Zynq-7045) | Yes | The carrier. Analog Devices supports the ADRV9009 card on it (documented). |
| ADRV9009-W/PCBZ radio card | Yes | The radio: two transmitters, two receivers, an observation receiver; tunes 75 MHz to 6 GHz (documented). |
| ZC706 power supply | Yes | Comes with the board. |
| SD card with the Linux image from earlier trials | Yes (to verify which image) | Boots the board with the reference design. |
| Ethernet cable and a Remote Labs network port | Need | Remote control and data. Gigabit preferred. |
| USB cable for the ZC706's serial (UART) port | Need | Console access when the network is down or Linux will not boot. |
| Remotely switchable power outlet | Need | A hard power cycle is the usual fix for a stuck radio link; without one, a person must visit the station. |
| SMA cables, short, good quality | Need, about 6 | Interconnect. Keep them short and matched in length where practical. |
| Fixed SMA attenuators: 2 × 30 dB, 1 × 10 dB, plus a few 3 and 6 dB | Need | Protect the receiver and set signal levels. Must be rated to at least 6 GHz. |
| 2-way SMA power combiner/splitter, rated to at least 6 GHz | Need | Combines radar and interferer into one receiver input. |
| 50-ohm SMA terminations, about 4 | Need | Every unused RF port gets one, so nothing can radiate and unterminated ports do not reflect. |
| Optional: networked spectrum analyzer and a directional coupler | Nice to have | Measures the real transmitted spectrum independently of the radio's own receiver. |
| Optional: camera on the station | Nice to have | Lets a remote user see status lights and confirm cabling. |

**No antennas.** Nothing on this station connects to an antenna. Over-the-air work
comes later, after a re-check of the amateur radio rules (Part 97) for the 5.65 GHz
band.

## 4. Wiring the cabled loopback

1. **Power off** the ZC706.
2. Seat the ADRV9009 card on the ZC706's **FMC HPC** connector (documented as the
   connector Analog Devices uses for this card on the ZC706). Support the card
   mechanically so the cables do not stress the connector.
3. Connect, in this order, with power still off:
   - **TX1** → 30 dB attenuator → combiner input A
   - **TX2** → 30 dB attenuator → combiner input B
   - combiner output → 10 dB attenuator → **ORX1** (the observation receiver input;
     use the port names printed on the card)
   - **RX1, RX2, ORX2** and any other unused RF port → 50-ohm terminations
4. Connect Ethernet, the USB serial cable and power (through the switchable outlet).
5. Label every cable at both ends.

**Signal levels (to verify).** The attenuator values are a conservative starting
point, not a verified safe limit. Before the first transmission, check the maximum
safe input level for the observation receiver and the maximum transmitter output in
the ADRV9009 hardware reference manual (UG-1295, section "Observation Receiver") and
the datasheet, and adjust. Always start with the **transmitters at their lowest power
setting** and raise them in small steps while watching the captured signal for
clipping.

## 5. Why the observation receiver is our radar receiver

Two reasons, both checked against documentation:

- **Time sharing.** The ADRV9009 is a time-division duplex (TDD) transceiver: its
  observation receiver is a time-shared path for TDD applications (documented). As we
  read the documentation, the main receivers listen during receive slots, while the
  observation receiver works during transmit slots. In a cabled loopback the "echo"
  arrives while we are still transmitting, so the observation receiver is the one
  that hears it. **To verify** on the bench.
- **Sample rate.** The radar sweeps 150 MHz. Analog Devices' default ZC706 build runs
  its radio links at 5 Gbps per lane (documented). From that, our own calculation
  gives about 245.76 million samples per second for transmit and for the observation
  receiver, enough for 150 MHz, but only about 122.88 million for the main receivers,
  roughly 100 MHz usable. **To verify** with the commands in section 7.

The observation receiver handles one input at a time (it is "dual input shared",
documented), which is why only ORX1 is wired.

A real radar would transmit a pulse, then switch to its main receivers for the echo.
That comes later, with antennas.

## 6. Network and remote access

- Give the board a **fixed address** (static IP or a reserved DHCP lease) and record
  it in the station log (section 9).
- **Remote data access** uses the IIO network server on the board, which `pyadi-iio`
  and IIO Oscilloscope connect to with a URI like `ip:<board address>`. The server
  listens on TCP port 30431 (**to verify**). Remote Labs' firewall must allow it from
  wherever contributors connect.
- **SSH** to the board for commands and logs.
- **Serial console** through the USB cable, from the station computer. Typical
  settings are 115200 baud, 8 data bits, no parity, 1 stop bit (**to verify** on the
  image).
- **Power cycling** through the switchable outlet, controllable by Remote Labs users.
- Access policy, accounts and virtual private network details follow Remote Labs'
  existing practice (Paul's call).

## 7. First power-up: read-only checks

These commands only read; they change nothing. Run them from the station computer
(or any machine with the libiio tools installed) and paste the output into the
station log. Command spellings are from memory of the libiio tools (**to verify**).

```bash
# 1. List every IIO device and its settings
iio_info -u ip:<board address>

# 2. Just the device names
iio_attr -u ip:<board address> -d

# 3. Sample rates, the key numbers for section 5
iio_attr -u ip:<board address> -c adrv9009-phy . sampling_frequency
```

What to look for:
- Devices named `adrv9009-phy`, `axi-adrv9009-rx-hpc` (main receivers),
  `axi-adrv9009-rx-obs-hpc` (observation receiver) and a transmit device
  (documented names for the first three; check the transmit name).
- The sampling frequency of the receive, observation and transmit paths. Record all
  three.
- On the board (over SSH), `dmesg` should show the radio links coming up without
  repeated errors. Copy any JESD204 link messages into the log.

## 8. Acceptance test

Run before handing the station over, and after any change to the hardware or image.
Record each result in the station log.

| Step | What to do | Pass if |
| --- | --- | --- |
| A. Boot | Power on through the switchable outlet. | Console shows Linux booting to a login prompt; the board answers on its fixed address. |
| B. Devices | Run the section 7 commands. | All the radio devices are listed and sample rates are readable. |
| C. Links | Check `dmesg` over SSH. | No repeating link errors after boot. |
| D. Remote power | Power-cycle through the outlet, then repeat A to C. | The station comes back without anyone touching it. |
| E. Tone loopback | With IIO Oscilloscope connected remotely, set TX1's built-in tone generator to a single tone at low power, and view the observation receiver's spectrum. | One clean tone at the expected frequency, well below clipping. |
| F. Interferer path | Repeat E with TX2's tone instead. | The second tone appears through the combiner. |
| G. Chirp loopback | Run the Eigenmannia playback script (to be added to `prototype/`) with a plain chirp. | Range response peak about 1 m wide, sidelobes near −13 dB, matching simulation within a few dB. |

Steps A to F need nothing from the Eigenmannia repository. Step G needs the playback
script, which will be written once section 7's sample rates are known.

## 9. Station log

Keep a dated log (in the repository as `docs/station-log.md`, or in Remote Labs'
own system, with a link here). Record at least:

| Field | Value |
| --- | --- |
| Date and who | |
| SD card image name and version | |
| Board address | |
| Transmit, main receive and observation sample rates | |
| Local oscillator (center) frequency used | |
| Attenuators and cabling as wired | |
| Transmitter power settings | |
| Acceptance test results (A to G) | |
| Anything changed or anything odd | |

## 10. Rules of use

- **Cabled only.** No antennas on this station until the Part 97 re-check is done
  and recorded.
- **Every unused RF port terminated.**
- **Start at minimum transmit power** after any wiring change.
- **Log every change** to wiring, image or settings.
- If the station is stuck, power-cycle it remotely before asking for help.

## 11. Still to verify (please update this page as items are confirmed)

- [ ] Which SD card image the earlier trials used, and its software versions
- [ ] Actual sample rates of the transmit, main receive and observation paths
- [ ] Whether the main receivers can capture while transmitting (section 5)
- [ ] Maximum safe observation receiver input level and transmitter output power
      (UG-1295 and the datasheet), and final attenuator values
- [ ] IIO network server port, serial console settings, transmit device name
- [ ] Card port names as printed on the board

## Sources

- Analog Devices, ADRV9009 datasheet (Rev. B): bandwidths, tuning range, TDD
  observation receiver.
- Analog Devices, ADRV9009 HDL reference design page (analogdevicesinc.github.io/hdl):
  ZC706 default link settings (5 Gbps lanes, CPLL, 125 MHz reference) and connector.
- Analog Devices, ADRV9009 quickstart guides: ZC706 as a supported carrier, with HDL
  and Linux support.
- Analog Devices, IIO Oscilloscope ADRV9009 page: receive and observation device
  names.
- Analog Devices, pyadi-iio ADRV9009 class documentation: `orx_sample_rate`,
  `obs_rf_port_select`, cyclic transmit buffers.
- Analog Devices, ADRV9008-1W/9008-2W/9009-W hardware reference manual (UG-1295).
