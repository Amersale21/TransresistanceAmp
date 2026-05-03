# Transresistance Amplifier — PCB Design, Assembly, and Validation

A discrete-BJT current-to-voltage amplifier designed end-to-end: hand analysis → schematic capture → PCB layout → assembly → bench validation. Built as the final project for ECE 342 (Spring 2026).

**Headline result:** measured **33 kΩ transresistance gain at 1 kHz** with a **~232 Hz to ~464 kHz −3 dB bandwidth**, validated against small-signal hand analysis (predicted 27.5 kΩ).

![Assembled PCB](images/assembled_pcb.jpg)

---

## Quick specs

| | |
|---|---|
| Topology | Common-emitter BJT with shunt-shunt feedback |
| Active device | 2N2222A |
| Supply | 9 V single rail |
| Feedback resistor (sets ideal gain) | R_f = 47 kΩ |
| Measured midband gain | **33 kΩ at 1 kHz**, peak 34.6 kΩ (5 kHz – 100 kHz) |
| Measured −3 dB bandwidth | **≈ 232 Hz to 464 kHz** |
| Best test point | 1 kHz, 50 mV_pp input → 1.65 V_pp out across R_L = 10 kΩ |
| Tools | EasyEDA (schematic + PCB), Keysight DSO + WaveGen, bench DMM |

---

## Why this project

Many sensors — photodiodes, current shunts, transimpedance front-ends — produce a current that needs to be converted into a voltage before anything else can read it. A transresistance amplifier is the canonical interface for that job. I wanted a project where I'd have to take a circuit from a textbook equation all the way to a soldered board on the bench, including the parts that don't show up in the textbook: footprint mistakes, bias drift, noisy test points, and how you debug them.

## What's in this repo

```
.
├── README.md                          ← you are here
├── images/
│   ├── assembled_pcb.jpg              ← final soldered board
│   ├── schematic.png                  ← EasyEDA schematic
│   ├── pcb_2d.png                     ← PCB layout (2D)
│   ├── pcb_3d.png                     ← PCB layout (3D render)
│   ├── bench_setup.jpg                ← test setup with DMM, supply, scope
│   ├── frequency_response.png         ← measured Bode plot (this repo)
│   └── gain_linearity.png             ← gain vs input amplitude (this repo)
├── docs/
│   ├── Final_Report.pdf               ← full ECE 342 report
│   └── Project_Summary.pdf            ← polished 6-page summary
└── scripts/
    └── generate_plots.py              ← regenerates the two plots from raw data
```

---

## 1. Design

The circuit is a common-emitter BJT stage with shunt-shunt feedback through R_f. In the ideal transresistance model, the closed-loop gain is set entirely by the feedback resistor:

> **V_out / i_s = −R_f = −47 kΩ** (ideal)

The DC bias was designed for I_C ≈ 1 mA, V_CE ≈ 4.5 V (mid-rail) so the transistor would have symmetric headroom for swing.

| Component | Value | Role |
|---|---|---|
| R_C | 3.3 kΩ | Collector load, sets V_C |
| R_E | 1.0 kΩ | Emitter degeneration |
| R_f | 47 kΩ | Feedback — sets ideal transresistance |
| R_L | 10 kΩ | Output load |
| C_S, C_L | 1 µF | Input/output AC coupling |
| C_E | 100 µF | Emitter bypass for AC gain |

### Small-signal analysis

With g_m = I_C / V_T ≈ 0.04 S and β ≈ 100, r_π ≈ 2.5 kΩ. The feedforward gain is large (T_N ≈ −1880), but the loop gain T_D works out to only ≈ 1.41 — not >> 1, which means the closed-loop gain will fall short of the ideal −R_f.

Solving the full feedback expression predicted **G_v/i ≈ −27.5 kΩ**, vs the −47 kΩ ideal. This was the most useful part of the analysis: it told me before I ever soldered anything that I should expect the measured gain to land somewhere between those two numbers, *not* at −47 kΩ.

![Schematic](images/schematic.png)

## 2. PCB

Schematic and layout were done in EasyEDA. The first revision was deliberately oversized — generous spacing between footprints, exposed test points at every key node (V_CC, base, collector, emitter, GND, V_in). For a first-time solder job, "easy to probe and easy to inspect" beat "compact."

| Layout (2D) | 3D render |
|---|---|
| ![PCB 2D](images/pcb_2d.png) | ![PCB 3D](images/pcb_3d.png) |

## 3. Validation

Tested on a Keysight bench with a 9 V DC supply, the scope's WaveGen as the current source (V_s through R_s = 1 kΩ to make i_s), and probes on T_P_C, T_P_E, and across R_L.

![Bench setup](images/bench_setup.jpg)

### Frequency response

The amplifier shows a textbook midband plateau bracketed by a low-frequency roll-off (set by the coupling and bypass capacitors) and a high-frequency roll-off (transistor parasitics, layout capacitance). Interpolating the −3 dB points from the measured data gives **f_L ≈ 232 Hz** and **f_H ≈ 464 kHz**.

![Frequency Response](images/frequency_response.png)

### Linearity at 1 kHz

Sweeping the input amplitude from 20 µA_pp to 200 µA_pp shows the gain dropping from 35 kΩ down to 21.5 kΩ. The smaller signals sit closer to the small-signal estimate (the dashed red line at 27.5 kΩ); larger signals push the transistor out of small-signal operation, exactly as the hand analysis warned.

![Gain Linearity](images/gain_linearity.png)

### DC bias — design vs measured

| Quantity | Design estimate | Measured | Error |
|---|---|---|---|
| V_CC | 9.00 V | 8.99 V | — |
| V_B | 1.7 V | 2.45 V | +0.75 V |
| V_E | 1.0 V | 1.81 V | +0.81 V |
| V_C | 5.7 V | 3.01 V | −2.69 V |
| V_CE | 4.7 V | 1.20 V | −3.50 V |
| I_C | 1.0 mA | 1.81 mA | +81% |

The bias landed off-target. I_C came in ~1.8× higher than designed, which pulled V_C down to ~3 V and squeezed V_CE to 1.2 V. The amplifier still worked across the input range I tested — the output swing of 1.65 V_pp at the best operating point fits inside the headroom — but a redesign would tighten the bias network so the operating point is less sensitive to β and V_BE variation.

## 4. What I'd change in Rev 2

1. **Stiffer DC bias.** Replace the simple bias scheme with a properly designed voltage divider plus emitter degeneration ratio that makes I_C far less sensitive to β and V_BE. The current design is at the mercy of part-to-part transistor variation; a Rev 2 should bias on the resistor network, not on the transistor.
2. **Through-hole loop test points.** The Rev 1 board used flat exposed pads. They're probeable but unreliable — TP_IN went noisy partway through testing, likely due to insufficient solder coverage on R_S and a small probe contact area. Loop-style through-hole TPs that hold a clip would fix this entirely.
3. **Right-sized capacitor footprints.** C_S and C_L footprints were larger than the actual parts needed, which made for sloppy solder joints and mechanical stress.
4. **Tighter layout.** Now that I've assembled one, Rev 2 can be smaller without sacrificing probe access.

## 5. What this project demonstrates

- **Analog circuit design from scratch:** topology selection, DC bias design, small-signal analysis with explicit loop-gain calculation, frequency response prediction.
- **Feedback theory in practice:** predicted that finite loop gain would pull measured gain below the ideal −R_f, then verified it on the bench (33 kΩ measured vs 27.5 kΩ analytical estimate vs 47 kΩ ideal).
- **PCB design workflow:** schematic capture → footprint selection → routing → DRC → fabrication-ready output in EasyEDA.
- **Hands-on assembly:** through-hole soldering, visual inspection, rework.
- **Bench validation:** DC bias verification with a DMM, AC characterization with a function generator and oscilloscope, frequency sweep across five decades, linearity sweep at fixed frequency.
- **Engineering judgment:** identifying the bias-point error as the largest design-vs-measured deviation, attributing the noisy TP_IN to a layout choice rather than a circuit fault, and writing up Rev 2 changes that target the actual root causes.

---

## Reproducing the plots

```bash
pip install matplotlib numpy
python scripts/generate_plots.py
```

The script encodes the measurement tables from the report directly, so the plots can be regenerated or modified without re-running the bench experiment.

## Full write-ups

- [`docs/Project_Summary.pdf`](docs/Project_Summary.pdf) — 6-page polished summary
- [`docs/Final_Report.pdf`](docs/Final_Report.pdf) — full course report with hand analysis

---

**Author:** Amer Salem · ECE 342, Spring 2026
