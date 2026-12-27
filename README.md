# Passive 3-way loudspeaker with a printed three-petal head

A floor-standing passive speaker for a do-it-yourself build. An 8" woofer and two passive radiators play the bass
from a 50 L MDF box. A 5.5" coaxial driver plays the mid and the treble from a sealed, 3D-printed head with a rounded
three-petal front (the "Q" front), which sits on top of the box. Everything needed to build it is here: the print
files, dimensioned drawings and a step-by-step guide for the box, the crossover with stocked parts, the printed
crossover board, and the scripts that designed and checked it all.

**Status: designed and checked in software, not yet built or measured.** Every figure below is a prediction from
the makers' published data and measurement files. The crossover is meant to be confirmed, and probably touched up,
by measuring the built speaker.

[![The whole speaker](box/renders/assembly_front_three_quarter.png)](box/assembly.stl)

**Turn it in 3D:** click the picture, or open [`box/assembly.stl`](box/assembly.stl). GitHub shows it in its 3D viewer: drag to
turn, scroll to zoom. It shows the outside in one colour.

## At a glance

| | |
|---|---|
| Type | passive 3-way: woofer with two passive radiators in an MDF box; coaxial mid/tweeter in a sealed printed head |
| Drivers | woofer **SB Acoustics SB23MFCL45-4** (8", long-stroke, mounted flush); 2 x passive radiator **SB Acoustics SB20PFCR-00**, 35 g added to each; coax **SICA 5.5 C 1.5 CP** (Z002810) |
| Crossover | 219 Hz (woofer to mid) and 3.2 kHz (mid to tweeter, held above SICA's 3 kHz minimum); 12 stocked parts, one per position: 11 on one printed board lying on the box's floor, and a 50 W resistor in series with the woofer on its own heat sink |
| Bass | box tuned to 29.4 Hz: 3 dB down at 30 Hz, 6 dB down at 27 Hz (free field) |
| Response | as modelled, the listening window (0-30°) stays within about 2 dB of its level from 60 Hz to 15 kHz; what the model can't know is under Open points |
| Sensitivity | about 82 dB at 2.83 V, 1 m |
| Impedance | 4 Ω nominal, lowest 3.3 Ω at 72 Hz: use an amplifier rated into 2 Ω |
| Power rating | **120 W into 4 Ω** of pink noise, 20 Hz to 20 kHz with a 6 dB crest factor, as SICA rates the coax (the owner's choice). The crossover shares it out: the parts allow up to 440 W, set by the tweeter's 20 W resistor, and at 120 W every crossover part is inside its rating ([`docs/sound-design.md`](docs/sound-design.md), section 4, Power rating) |
| Test tones | sine and sweeps: **under 15.5 V rms at the amplifier (a 60 W sine into 4 Ω)**. A steady sine puts all its power into one frequency; the tweeter's 20 W resistor passes its rating from 90 W, the woofer's 50 W resistor from 99.5 W |
| Deep bass | at the 120 W rating, on noise reaching down to 20 Hz, the woofer swings 6.7 of its 12 mm Xmax and the radiators 5.3 of their 8.8 mm usable travel. The radiators pass theirs from 327 W and the woofer its Xmax from 380 W |
| Loudest clean sine | 93 dB at 30 Hz, 96 dB at 40 Hz and 96 dB at 80 Hz at 1 m in free field (about 6 dB more against a wall); from 30 Hz up the 60 W test-tone ceiling sets it: 93 to 99.5 dB up to 20 kHz |
| Box | 260 wide x 360 deep x 774 tall, 19 mm MDF with a 22 mm front, its two upper front corners cut at 45°, two braces with a cross in each, 49.5 L of net air; the woofer 232 mm under the coax; woofer and radiators flush, the crossover on the floor of the bottom compartment |
| Overall | about 1.08 m tall on four printed feet on gel pads that reach 20 mm past the sides, leaning back 4° (the front feet are 20.7 mm taller); the tweeter 905 mm above the floor, its axis rising to 1.12 m at 3 m |
| Head | 360 mm wide, 6 L of air behind the coax, 6.6 kg with the coax; printed in PETG nose up without supports, 360 x 282 mm on the bed and 228 mm high, with one pause to set its four magnets in |

## How it works

- **Bass.** The woofer faces forward. The two passive radiators sit on the side panels, facing each other, so their
  push on the cabinet cancels. With 35 g added to each, the box tunes to 29.4 Hz: deep bass without a port's noise
  and without a port's length to fit.
- **Mid and treble.** The coax puts the mid cone and the tweeter on one axis, so they stay in step as you move off
  axis. Its sealed bubble holds 6 L and is damped with wool. Round the driver the head's front is a flat ring that
  rolls back to three rounded petals, chosen in a simulation study for the smoothest sound across angles; the head as
  built was simulated on the box again and passed against that study (`head/README.md`, "Head simulation"). Its lower
  part is cut flush with the box, and it sits as close over the woofer as it can. The
  woofer's acoustic centre lies 31 mm behind the coax's, 7° of phase at the 219 Hz crossover, which the crossover's fit
  takes into account.
- **Crossover.** Fitted as VituixCAD's optimiser does, all parts at once, on SICA's measured files and the curves of SB's
  data sheet, with the
  coax's off-axis response from SICA's polar plots and the Q head's and the box's effect from their simulation
  (refitted 2026-12-27 for the new woofer). The mid hands over to the tweeter at 3.2 kHz, above the 3 kHz that
  SICA gives as the tweeter's minimum. One 1.5 Ω resistor in series with the woofer's coil damps its resonance with
  the cone's mass; without it the filter would lift the woofer by 4.6 dB near 67 Hz and the load would fall to 1.8 Ω. The coax is
  wired with reversed polarity on purpose (see the build guide).

![Predicted response](analysis/charts/13_response.png)

More charts are in `analysis/charts/`: bass and radiator options (11), cone travel (12), directivity (14),
impedance (15), the coax mid's cone travel and the speaker off axis (16), maximum level (17), the crossover's filters (18) and the stocked
parts against the fitted values (19). The reasoning behind every choice is in
[`docs/sound-design.md`](docs/sound-design.md).

| | | |
|---|---|---|
| ![The head from the side](head/renders/01_side_left.png) | ![Inside the box](box/renders/assembly_cutaway_left_side_off.png) | ![The crossover board with its parts](box/renders/board_X_parts.png) |
| the head | the box with its left side off: the cross braces, the right radiator, the crossover board on the floor under the resistor's heat sink, the feet | the crossover board with its parts on, as wired on sheet B10 |

## What you need (one speaker)

- **Drivers:** 1 x SB23MFCL45-4, 2 x SB20PFCR-00, 1 x SICA 5.5 C 1.5 CP (Z002810).
- **Crossover:** 12 parts, one per position: Jantzen coils, capacitors and 20 W resistors from quint-store, and a
  50 W resistor (Arcol HS50, which quint-store doesn't stock) on a finned heat sink. About EUR 104 a speaker at
  quint-store's prices of 2026-12-24. The list with shop references is `analysis/parts_bom.json`; section 2 of the
  build guide repeats it with the board. Buy them after measuring (see Building it): the refit may change values.
- **Wood and hardware:** half a 2440 x 1220 sheet of 19 mm MDF (one sheet makes the pair), a 260 x 736 piece of
  22 mm MDF, wood glue, epoxy, sealant, screws, T-nuts, inserts, M8 bolts and steel pins and gel
  pads for the printed feet, felt, binding posts. All are itemised in section 2 of [`docs/box-build.md`](docs/box-build.md).
- **Printing:** PETG. The head needs a bed of at least 360 x 282 mm and 228 mm of height (a Kobra 3 Max class
  printer), and a pause in its print to drop in four magnets. The braces' router guide, 231 x 328 mm, needs the same large bed, and so do
  the hatch's guide (328 x 222) and ring (290 x 184); every other part fits a common one. The head alone is about 4.0 kg of plastic.
- **Tools:** a table or track saw, a router with a circle jig and a top-bearing pattern bit, a drill with a depth
  stop, a soldering iron, and for the checks a measurement microphone with REW (or an impedance meter for the tuning).

## Building it

**First time? Follow the [easy guide](docs/easy-guide.md):** 12 plain steps with pictures.

Measure first, then fit the crossover: the crossover parts are bought last.

1. **Read the open points** below. Order the drivers, the MDF, the hardware and the gel pads, but not the crossover parts.
2. **Squash-test one gel pad (a bean)** before printing the feet (build guide, section 12): press it under about 4 kg
   overnight and measure it before and after. If it loses 0.5 mm or more, change the feet's numbers first. The box's
   height is final.
3. **Print the test pieces first:** for the head, the seam, the seat, a foot, the gel pads' pockets and the magnets
   (`head/README.md`, "Before printing"); for the box, the grommet test and one back foot.
4. **Print the parts:** the head, its tail, ring and guard, the drilling and cable guides (`head/print/`), the four
   feet, the driver guards and the router guides for the braces and the hatch (`box/print/`). Not the crossover board yet.
5. **Build the box** with [`docs/box-build.md`](docs/box-build.md): cut list, every hole, the glue-up compartment by
   compartment, the corner cuts, the last sealing through the hatch; then the
   drivers (10.2), the feet and their tilt (10.3, before anything goes on the top), the guards and head (11,
   `head/README.md`); then the hatch's lid (10.4) and the air check (8). Leave out the board (10.1).
   The dimensioned sheets are in `box/drawings/box_drawings.pdf`, and the hole and screw tables in
   `box/drawings/B00_tables.md`.
6. **Measure** each driver in the finished speaker ([`docs/measuring.md`](docs/measuring.md)) and send the files. The
   crossover is refitted to them, which fixes the final parts list and the board.
7. **Buy the crossover parts, print the board, wire it and mount it** through the hatch in the right side (build guide, 10.1).
   Screw the lid on, check the speaker against the refit's prediction (10.5), then finish the box (10.6). The crossover can be reached
   through the hatch at any time.
8. **Check the tuning** (build guide, section 13).

The whole speaker can be looked at in 3D. In the browser on GitHub: [`box/assembly.stl`](box/assembly.stl), the outside in
one colour (GitHub's viewer shows only STL files, up to 10 MB). In colour, with the inside, the crossover's
real parts and every wire: `box/assembly.glb` (the crossover board alone: `box/board_X.glb`; the head alone: `head/closed_head.glb`), in Windows 3D Viewer or any glTF viewer.

## What is where

| Path | Contents |
|---|---|
| `head/` | the Q head: the Blender build script, the print files (`print/*.stl`), renders, checks and tests. Start with `head/README.md` |
| `box/` | the MDF box (layout, drawings, cut list), the printed crossover board, the whole-speaker 3D model (`assembly.glb`, and `assembly.stl` for GitHub's viewer), and the guards for the woofer and the passive radiators. The build guide is `docs/box-build.md` |
| `analysis/` | the sound design: bass alignment, crossover model, system response, loudness limits; the makers' measured driver files, and curves traced from the datasheets |
| `docs/` | the box's build guide, the sound-design note, and the design documents with their drawings (`docs/superpowers/specs/`) |
| `datasheets/` | the drivers' datasheets and the passive radiators' data |
| `passive_3_way_speaker_build_plan.md` | the original build plan |

## Rebuilding the files

Blender 5.3, run headless, builds the head, the feet, the guards, the crossover board and the whole-speaker model. Python 3 with
NumPy (2.0 or later: `analysis/sound_design.py` uses `np.trapezoid`), SciPy, Matplotlib, PyMuPDF and openpyxl runs the
analysis. The box's sizes all come from one file, `box/box_layout.py`, and the head's from `head/layout.py`; change a
number there and rebuild.

```bash
B="/path/to/blender"                                   # Blender 5.3
cd head && "$B" -b --factory-startup --python build_closed_head.py && cd ..   # the head (more steps in head/README.md)
python analysis/sound_design.py                       # bass, crossover and system charts 11-18
python analysis/parts_round.py                        # the stocked parts (parts_bom.json) and chart 19
python box/box_layout.py && python box/box_drawings.py  # box report, drawings B01-B08, hole tables
python box/board_layout.py && python box/board_wiring.py  # crossover board: layout B09, joints, wiring sheets B10-B11
cd box && "$B" -b --python build_board.py && "$B" -b --python render_boards.py && cd ..   # the board's print file and renders
cd box && "$B" -b ../head/closed_head.blend --python build_guards.py && cd ..   # the driver guards, sockets, drilling templates, the braces' and the hatch's router guides
cd box && "$B" -b ../head/closed_head.blend --python-exit-code 3 --python build_feet.py && cd ..   # the four feet
cd box && "$B" -b ../head/closed_head.blend --python build_box.py             # the whole-speaker model
```

The tests run with pytest from each folder (`head/tests`, `analysis/tests`, `box/tests`). The ones that need Blender
skip where it is missing, and the box's two build tests also wait for the head's model (build the head first).

## Open points

- **The crossover is a prediction.** It rests on the makers' measured files, SICA's polar plots and the simulation of
  the Q head on the box (refitted on 2026-12-27, with the woofer 232 mm under the coax and 31.4 mm behind it). The woofer's
  curves are read off SB's data sheet, since SB publishes no measured files for it.
  The head's own dip near 1 kHz stays: the listening window is within 1.9 dB (0.78 dB rms). One thing the model cannot
  know: the tweeter's timing against the mid (SICA's files carry no phase, SICA's own crossover holds no delay, and
  SICA's measurement cannot tell). The driver's construction suggests the tweeter is early, perhaps 60-90 µs
  (reasoned, not measured): 50-100 µs early opens a dip of 2-8 dB between 5 and 7 kHz; 40-65 µs late, which is
  less likely, 5-14 dB near 4 kHz.
  So measure the built speaker, refit in this project's model, and only then buy the parts
  ([`docs/measuring.md`](docs/measuring.md)).
- **The coax's power split is estimated:** SICA rates the whole coax 120 W (AES) and states no split between the mid
  and the tweeter; the model gives the tweeter 14.6 V rms and the mid 23.7 V (pink noise 20 Hz to 20 kHz shared at
  SICA's 3 kHz minimum; [`docs/sound-design.md`](docs/sound-design.md), section 4). Neither share is reached within
  the 60 W test-tone ceiling, nor at the 120 W rating (pink noise: the tweeter 4.3 of its 14.6 V, the mid 6.6 of
  23.7 V). Above the ceiling a steady sine overloads the tweeter's 20 W series resistor first: a 100 W sine puts 22 W
  into it near 13 kHz.
- **The radiators' added mass:** SB gives no maximum for the SB20PFCR-00. Check the 35 g with SB or a dealer.
- **The woofer's series resistor gets hot on test tones:** 30 W from a sine near 73 Hz at the 60 W ceiling, 50 W from a
  100 W sine, 11 W from pink noise at the 120 W rating. That is why it sits on a finned heat sink, 150 x 60 x 25. A steady tone near
  119 Hz at the owner's amplifier's full 41.2 V would put 141 W into it: only the volume control prevents that.
- **The bass is a little uneven by choice:** the single resistor leaves it within -2.1 to +1.6 dB of the box's own roll-off;
  the three-part network it replaced held 0.4 dB for about EUR 68 more a speaker.
- **The amplifier should be rated into 2 Ω**, since the load dips to 3.3 Ω at 72 Hz. The owner's Audiophonics LPA-S400ET is rated 450 W into 2 Ω and gives up to 41.2 V rms as a
  sine; a signal of 6 dB crest factor it clips at 29.15 V rms, 212.5 W into 4 Ω, well over the speaker's 120 W
  rating. For steady tones its 41.2 V is far over the 15.5 V ceiling: at its lowest gain setting (20 dB) a 2 V source
  at full scale gives about 20 V (100 W into 4 Ω), so for test tones the volume's top end sits about 2 dB over the
  ceiling. Keep test tones below the top. Music, whose average is far below its peaks, stays well under.
- **The iron-core coil's saturation is reasoned, not measured:** the test the bound comes from was made on a coil
  with a smaller core than L1's ([`docs/sound-design.md`](docs/sound-design.md), section 4).

## Not included

This public copy leaves out the working notes (`tasks/`, `docs/superpowers/plans/`), an owner's sketch, and the
charts and drawings that show a superseded design. Some files still mention them.

One test (`analysis/tests/test_bass_pr.py`) reads another project from the folder next to this one,
`loudspeaker-sim`, as a cross-check. It is not part of this repository; the test skips without it.

## Licences

- Code (the Python scripts and the slicer settings): MIT, see `LICENSE`.
- Everything else made for this project (the designs, print files, renders, drawings, data and documents):
  CC BY-SA 4.0, see `LICENSE-DESIGN.txt`.
- The PDFs in `datasheets/` are the manufacturers' documents (SB Acoustics, SICA), included for reference. Neither
  licence covers them.
- The manufacturers' measurement files are theirs too, included for reference and not covered by either licence:
  `analysis/sb23cacs45_4/*.frd` and `*.zma` (SB Acoustics, the woofer used until 2026-12-27) and `analysis/sica_z002810/rz002810frdandzma.zip` (SICA).
  Each folder's `SOURCES.md` says where they come from.
  `analysis/sb23mfcl45_4/` holds curves read off SB's data sheet. The files written from SICA's zip
  (`analysis/sica_z002810/Z002810_*.frd`, `.zma`) are SICA's measurements in another format, with a phase calculated
  here.
- Several scripts are forked from the owner's earlier project, `printed-transmission-line-speaker` (MIT); each says
  so at its top.
