# PowerGuard B8

A three-phase power monitor for farms, designed to raise the alarm when the power fails. Two custom boards, drawn in KiCad 10.

> **Design stage.** No board has been made yet. This is a design under review. Do not build it or connect it to mains power.

![PowerGuard B8 with both boards lifted out of the enclosure, CAD rendering](docs/B8-boards.jpg)

## The problem

Fish and shrimp ponds need aeration through the night, and aeration needs power. A farm can lose power at the moment it most needs to send an alert.

## The two boards

| | A1: meter and alarm | V1: voltage inputs |
|---|---|---|
| Job | Measures, decides, drives the alarm relay | Isolates four voltage inputs |
| Layers | 4 | 2 |
| Parts | 131 | 64 |
| Main parts | ESP32-S3-WROOM-1, ADS131M08, three ZMCT102F-1 current sensors | Four ZMPT101B transformers |
| Files | [Schematic](A1/review/Schematic.pdf) · [Layers](A1/review/Layers.pdf) | [Schematic](V1/review/Schematic.pdf) · [Layers](V1/review/Layers.pdf) |

![A1 board, CAD rendering](docs/A1-front.jpg)

![V1 board, CAD rendering](docs/V1-front.jpg)

## Design decisions

- **Current sensing sits on A1.** The 5 A sensor loops pass through the three cores without touching the board.
- **The voltage inputs have their own board**, apart from the electronics that measure them.
- **The LTE modem plugs in**, so it can be replaced without a new board.

## Checked so far

KiCad's rule checks report zero electrical errors, zero layout errors, zero unconnected items, and no difference between schematic and board, on both boards. A few library-style checks are switched off in the project. The reports in each `checks` folder list them.

These checks show that the drawing agrees with itself. They do not show that the hardware works.

## Still open

- Measure voltage and current accuracy against a reference
- Qualify insulation, spacing and input protection
- Check the clock, SPI and feedback return paths
- Finish the ADS131M08 driver, communications and alarm firmware
- Test the modem, the siren and eight hours on backup power
- Get an independent electrical safety review

## Open the design

Open `A1/PowerGuard-A1.kicad_pro` or `V1/PowerGuard-V1.kicad_pro` in KiCad 10. The symbols and footprints are in the same folders. Part positions are in [docs/placement.csv](docs/placement.csv).

[See it in my portfolio](https://mathe-mohan-chandra.vercel.app/#powerguard)
