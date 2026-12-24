# Passive 3-way loudspeaker with a printed flower head

A floor-standing passive speaker for a do-it-yourself build. An 8" woofer and two passive radiators play the bass
from a 50 L MDF box. A 5.5" coaxial driver plays the mid and the treble from a sealed, 3D-printed head shaped like a
flower, which sits on top of the box. Everything needed to build it is here: the print files, dimensioned drawings
and a step-by-step guide for the box, the crossover with stocked parts, the printed crossover boards, and the
scripts that designed and checked it all.

**Status: designed and checked in software, not yet built or measured.** Every figure below is a prediction from
the makers' published data and measurement files. The crossover is meant to be confirmed, and probably touched up,
by measuring the built speaker.

![The whole speaker](box/renders/assembly_front_three_quarter.png)

## At a glance

| | |
|---|---|
| Type | passive 3-way: woofer with two passive radiators in an MDF box; coaxial mid/tweeter in a sealed printed head |
| Drivers | woofer **SB Acoustics SB23CACS45-4** (8", ceramic cone); 2 x passive radiator **SB Acoustics SB20PFCR-00**, 35 g added to each; coax **SICA 5.5 C 1.5 CP** (Z002810) |
| Crossover | 219 Hz (woofer to mid) and 2.9 kHz (mid to tweeter); 19 stocked parts on two printed boards, with an impedance-compensation network across the woofer |
| Bass | box tuned to 29.6 Hz: 3 dB down at 32 Hz, 6 dB down at 28 Hz (free field) |
| Response | the listening window (0-30°) stays within about 2 dB of its level from 60 Hz to 15 kHz |
| Sensitivity | about 85 dB at 2.83 V, 1 m |
| Impedance | 4 Ω nominal, lowest 2.9 Ω at 27 Hz: use an amplifier rated for 4 Ω loads |
| Loudest clean sine | 95 dB at 40 Hz and 101 dB at 80 Hz at 1 m in free field (about 6 dB more against a wall); above about 165 Hz a 200 W amplifier clips first |
| Box | 260 wide x 360 deep x 771 tall, 19 mm MDF with a 22 mm front, two window braces, 50 L of net air |
| Overall | about 1.09 m tall on rubber feet, leaning back 2°; the tweeter 906 mm above the floor, aimed at seated ear height |
| Head | 381 mm wide, 6 L of air behind the coax, 6.7 kg with the coax; printed in PETG on a 381 x 381 mm bed, 268 mm high |

## How it works

- **Bass.** The woofer faces forward. The two passive radiators sit on the side panels, facing each other, so their
  push on the cabinet cancels. With 35 g added to each, the box tunes to 29.6 Hz: deep bass without a port's noise
  and without a port's length to fit.
- **Mid and treble.** The coax puts the mid cone and the tweeter on one axis, so they stay in step as you move off
  axis. Its sealed bubble holds 6 L and is damped with wool. The flower's petals shape the front around the driver,
  and the head is placed so that the coax lines up in time with the woofer at the 219 Hz crossover.
- **Crossover.** Fitted as VituixCAD's optimiser does, all parts at once, on SB's and SICA's measured files. A
  resistor, coil and capacitor across the woofer keep its low-pass filter from resonating with the cone's mass. Without
  them the woofer would play about 2.5 dB too loud near 80 Hz. The coax is wired with reversed
  polarity on purpose (see the build guide).

![Predicted response](analysis/charts/13_response.png)

More charts are in `analysis/charts/`: bass and radiator options (11), cone travel (12), directivity (14),
impedance (15), the two SICA coaxes compared (16), maximum level (17), the crossover's filters (18) and the stocked
parts against the fitted values (19). The reasoning behind every choice is in
[`docs/sound-design.md`](docs/sound-design.md).

| | | |
|---|---|---|
| ![The head from the side](head/renders/01_side_left.png) | ![Inside the box](box/renders/assembly_cutaway_left_side_off.png) | ![Crossover board C](box/renders/board_C_face.png) |
| the head | the box with its left side off: braces, radiator, boards, feet | crossover board C, with recessed part outlines and values |

## What you need (one speaker)

- **Drivers:** 1 x SB23CACS45-4, 2 x SB20PFCR-00, 1 x SICA 5.5 C 1.5 CP (Z002810). The aluminium-cone SB23NBACS45-4
  has the same bass, but the crossover was fitted to the ceramic one.
- **Crossover:** 19 parts (Jantzen and Intertechnik coils; Mundorf, Monacor and Audaphon capacitors; a 50 W resistor on
  an aluminium plate). The
  list with shop references is `analysis/parts_bom.json`; section 2 of the build guide repeats it with the boards.
- **Wood and hardware:** half a 2440 x 1220 sheet of 19 mm MDF (one sheet makes the pair), a 260 x 733 piece of
  22 mm MDF, glue, sealant, screws, T-nuts, inserts, rubber-metal feet, felt, binding posts. All are itemised in
  section 2 of [`docs/box-build.md`](docs/box-build.md).
- **Printing:** PETG. The head needs a bed of at least 381 x 381 mm and 268 mm of height (a Kobra 3 Max class
  printer); every other part fits a common bed. The head alone is about 4.2 kg of plastic.
- **Tools:** a table or track saw, a router with a circle jig, a drill with a depth stop, a soldering iron, and for
  the final check a measurement microphone with REW (or an impedance meter for the tuning).

## Building it

1. **Read the open points** below and order the parts.
2. **Print the test pieces first:** for the head, the seam, the seat, a foot, a corner and the magnets
   (`head/README.md`, "Before printing"); for the box, the grommet test.
3. **Print the parts:** the head, its tail, ring and guard, the drilling and cable guides (`head/print/`); the two
   crossover boards and the driver guards (`box/print/`).
4. **Build the box** with [`docs/box-build.md`](docs/box-build.md): cut list, every hole, the glue-up compartment by
   compartment, sealing, lining, wiring, and the feet's tilt. The dimensioned sheets are in
   `box/drawings/box_drawings.pdf`, and the hole and screw tables in `box/drawings/B00_tables.md`.
5. **Wire and mount the crossover**, then the drivers (build guide, section 10).
6. **Fit the head** on the box (`head/README.md`).
7. **Check the tuning** (build guide, section 13), then measure the speaker in its room and confirm the crossover.

The whole speaker can be looked at in 3D: `box/assembly.glb` (the head alone: `head/closed_head.glb`). Both open in
Windows 3D Viewer or any glTF viewer.

## What is where

| Path | Contents |
|---|---|
| `head/` | the flower head: the Blender build script, the print files (`print/*.stl`), renders, checks and tests. Start with `head/README.md` |
| `box/` | the MDF box (layout, drawings, cut list), the two printed crossover boards, the whole-speaker 3D model (`assembly.glb`), and the guards for the woofer and the passive radiators. The build guide is `docs/box-build.md` |
| `analysis/` | the sound design: bass alignment, crossover model, system response, loudness limits; the makers' measured driver files, and curves traced from the datasheets |
| `docs/` | the box's build guide, the sound-design note, and the design documents with their drawings (`docs/superpowers/specs/`) |
| `datasheets/` | the drivers' datasheets and the passive radiators' data |
| `passive_3_way_speaker_build_plan.md` | the original build plan |

## Rebuilding the files

Blender 5.3, run headless, builds the head, the guards, the crossover boards and the whole-speaker model. Python 3 with
NumPy, SciPy, Matplotlib, PyMuPDF and openpyxl runs the analysis. The box's sizes all come from one file,
`box/box_layout.py`, and the head's from `head/layout.py`; change a number there and rebuild.

```bash
B="/path/to/blender"                                   # Blender 5.3
cd head && "$B" -b --factory-startup --python build_closed_head.py && cd ..   # the head (more steps in head/README.md)
python analysis/sound_design.py                       # bass, crossover and system charts 11-18
python analysis/parts_round.py                        # the stocked parts (parts_bom.json) and chart 19
python box/box_layout.py && python box/box_drawings.py  # box report, drawings B01-B09, hole tables
cd box && "$B" -b ../head/closed_head.blend --python build_box.py             # the whole-speaker model
```

The tests run with pytest from each folder (`head/tests`, `analysis/tests`, `box/tests`). The ones that need Blender
skip where it is missing, and the box's two build tests also wait for the head's model (build the head first).

## Open points

- **The crossover is a prediction.** It rests on the makers' measured files and a model of the head. Measure the
  built speaker (VituixCAD or similar) and refit if the curves differ.
- **The tweeter's power rating is unknown:** SICA publishes none. Music carries little power above 8 kHz, but long
  full-power test tones could harm it.
- **The radiators' added mass:** SB gives no maximum for the SB20PFCR-00. Check the 35 g with SB or a dealer.
- **The compensation resistor gets hot on test tones:** up to 66 W from a 100 W sine at 50 Hz, about 1 W with music.
  That is why it sits on an aluminium plate.
- **The amplifier must be happy with 4 Ω**, since the load dips to 2.9 Ω in the deep bass.

## Not included

This public copy leaves out the working notes (`tasks/`, `docs/superpowers/plans/`), an owner's sketch, the first
flush study, and the charts and drawings that show a superseded design. Some files still mention them.

A few analysis scripts and one test read two other projects from the folder next to this one:
`printed-transmission-line-speaker` (the earlier transmission-line speaker the flower's shape comes from) and
`loudspeaker-sim`. They are not part of this repository; the test skips without them.

## Licences

- Code (the Python scripts and the slicer settings): MIT, see `LICENSE`.
- Everything else made for this project (the designs, print files, renders, drawings, data and documents):
  CC BY-SA 4.0, see `LICENSE-DESIGN.txt`.
- The PDFs in `datasheets/` are the manufacturers' documents (SB Acoustics, SICA), included for reference. Neither
  licence covers them.
- The manufacturers' measurement files are theirs too, included for reference and not covered by either licence:
  `analysis/sb23cacs45_4/*.frd` and `*.zma` (SB Acoustics) and `analysis/sica_z002810/rz002810frdandzma.zip` (SICA).
  Each folder's `SOURCES.md` says where they come from. The files written from SICA's zip
  (`analysis/sica_z002810/Z002810_*.frd`, `.zma`) are SICA's measurements in another format, with a phase calculated
  here.
- `analysis/head_gain.json` comes from the owner's earlier project, `printed-transmission-line-speaker` (MIT).
