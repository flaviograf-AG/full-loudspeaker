# Passive 3-way loudspeaker with a printed flower head

A passive 3-way speaker in two parts:

- **Head (3D-printed):** a SICA 5.5 C 1.5 CP coaxial in a sealed, printed bubble shaped like a flower. It plays the
  mid and the treble, above the crossover at about 220 Hz, and stands on the box on four bolted feet.
- **Box (MDF):** an SB Acoustics SB23 8" woofer on the front baffle and two side-firing SB20PFCR-00 passive
  radiators, with the passive crossover inside.

**Status:** designed and checked in software, not built yet. Nothing has been printed or drilled. The measurements and
test prints to do first are listed in `head/README.md` under "Before printing". The crossover was refitted on
2026-12-23 to the current head and to the makers' measured driver files, and rounded to stocked parts
(`docs/sound-design.md`). The MDF box is drawn and its build guide written (`docs/box-build.md`).

![The head on the box](head/renders/closed_head_side.png)

## What is where

| Path | Contents |
|---|---|
| `head/` | the flower head: the Blender build script, the print files (`print/*.stl`), renders, checks and tests. Start with `head/README.md` |
| `box/` | the MDF box (layout, drawings, cut list), the two printed crossover boards, the whole-speaker 3D model (`assembly.glb`), and the guards for the woofer and the passive radiators. The build guide is `docs/box-build.md` |
| `analysis/` | the sound design: bass alignment, crossover model, system response, loudness limits; the makers' measured driver files, and curves traced from the datasheets |
| `docs/` | the sound-design note, and the design documents with their drawings (`docs/superpowers/specs/`) |
| `datasheets/` | the drivers' datasheets and the passive radiators' data |
| `passive_3_way_speaker_build_plan.md` | the original build plan |

## Tools

Blender 5.3, run headless, builds the head, the guards, the crossover boards and the whole-speaker model. Python 3 with NumPy, SciPy, Matplotlib, PyMuPDF and
openpyxl runs the analysis. The tests run with pytest from each folder (`head/tests`, `analysis/tests`, `box/tests`); the ones that need
Blender skip where it is missing, and the box's two build tests also wait for the head's model (build the head
first).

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
