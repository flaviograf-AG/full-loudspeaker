# Sound design: woofer, radiators, box and crossover

2026-12-18, revised 2026-12-19 for the new coax. Predicted from published data, before anything is built.

**Owner's choices:** option A (2026-12-18, section 7). The box size follows from it (section 3), and the head is
built to that box. **The coax is the SICA 5.5 C 1.5 CP (Z002810)** (2026-12-19, replacing the 6.5 C 1.5 CP): section 4a
compares the two.

**SICA data used:**
- **5.5 C 1.5 CP (Z002810), the coax:** https://sica.it/wp-content/uploads/2023/12/Z002810.pdf, linked from the
  product page the owner gave, saved as `datasheets/Sica_Z002810_2023.pdf` (sha256 78575add...9ca7b). Its pages:
  - driver page dated 14/12/23, "5,5 C 1,5 CP 8+8 ohm": the T/S values, the 8 L / 68 Hz test box curve and the 3 kHz
    tweeter minimum used here all come from it;
  - polar page dated 21/03/2019, named "5,5 C 1,5 PL", same code: not used by this model;
  - crossover page ZC02810 dated 27/06/2023 (2.8 kHz, 18 dB/oct high-pass, 12 dB/oct low-pass).
- **6.5 C 1.5 CP (Z004102), for comparison:** https://sica.it/wp-content/uploads/2023/12/Z004102.pdf, byte for byte
  `datasheets/Sica_Z004102_2023.pdf` (sha256 bfc891b2...9e01, checked 2026-12-18); pages as above, its polar page
  dated 20/12/2018 and its crossover ZC04102.

Both sheets' curves are read from their vector paths by `analysis/sica_trace.py` (forked from TL v2's) into
`analysis/sica_z002810/` and `analysis/sica_z004102/`. The 6.5's traces come out identical to TL v2's.

## In short

> **Open (owner, 2026-12-19):** the woofer's response curves do not match the whole speaker's response curve. Not
> yet investigated; until it is, treat the figures below as unchecked. See `tasks/todo.md`, "Next session".

- **Woofer:** SB23NBACS45-4 (aluminium cone) or SB23CACS45-4 (ceramic cone). In this speaker they behave the same.
  Either one goes deeper than the plan's SB23NRXS45-4 in the same 50 L box. It also distorts much less at 30 Hz and
  gives a flatter bass. The cost is 2 dB of sensitivity, which the owner does not need.
- **Radiators:** two round SB20PFCR-00, one on each side panel, facing each other, each with 35 g added. The plan's
  oval SB15SFCR-00 come out 4 Hz worse with this woofer and 6 Hz worse with the plan's.
- **Bass:** 3 dB down at 32 Hz, 6 dB down at 28 Hz (the plan: 43 and 35 Hz).
- **Coax:** SICA 5.5 C 1.5 CP. Against the 6.5 it gives a flatter listening window, one clean crossing to the tweeter
  instead of three, and a little more spread at 2-3 kHz. Its cone reaches a third of its rated travel 3 dB sooner
  (101 dB at 1 m). The head's effect on its spread is an estimate until the head is simulated with it (section 4a).
- **Crossover:** 11 parts, crossing at 222 Hz and 2.9 kHz. The listening window stays within 2.0 dB of its level from
  60 Hz to 15 kHz (0.87 dB rms; below that the box's own bass roll-off begins). The speaker plays 86.0 dB at 2.83 V and
  dips to 2.7 ohm at 89 Hz, so it needs an amplifier rated for 4 ohm.
- **What stays open:** these values come from data sheets and models. The final crossover is set by measuring the
  built speaker in VituixCAD, as the build plan already says.

## 1. The three woofers

All three SB23s have the same frame, motor, voice coil (45.5 x 19 mm), gap (6 mm), magnet, shorting ring and
linear travel (13 mm peak to peak). They differ in the cone. Sources: SB data sheets in `datasheets/` (the NRXS sheet
is marked "Preliminary data", REV.1 30.04.2026; NBAC REV 04.05.2026; CAC REV.1 04.05.2026).

| | SB23NRXS45-4 (plan) | SB23NBACS45-4 | SB23CACS45-4 |
|---|---|---|---|
| Cone | not named on the sheet | aluminium | ceramic |
| Fs, Qts, Vas | 27 Hz, 0.30, 87.5 L | 23 Hz, 0.33, 95 L | 23 Hz, 0.33, 95 L |
| Moving mass, Qms | 27.2 g, 5.55 | 32 g, 5.4 | 33 g, 6.0 |
| Sensitivity (2.83 V, 1 m) | 92 dB | 90 dB | 90 dB |
| Cone ringing (on axis, sheet) | mild, 3 and 7 kHz | +6 dB at 4 kHz, +6 dB at 7-8 kHz | +6 dB at 4 kHz, +8 dB at 8.5 kHz |

**Distortion.** SB publishes no distortion curves for any of the three, and I found no independent measurements.
I didn't search further: the web reading budget was used up. What the data does settle:

- **Below the 220 Hz crossover** the motor and suspension set the distortion, and the motor is identical. For the
  same cone travel they distort alike. What differs is how far the cone must travel for the same loudness. That
  depends on how deep the box can be tuned (chart 12):

  | Cone travel for 95 dB at 1 m, % of the linear range | 25 Hz | 30 Hz | 35 Hz | 40 Hz | 50 Hz | 63 Hz |
  |---|---|---|---|---|---|---|
  | SB23NRXS45-4, box tuned to 34.6 Hz | 627 | 122 | 31 | 40 | 43 | 34 |
  | SB23NBACS45-4 / CACS45-4, box tuned to 29.6 Hz | 211 | 41 | 56 | 60 | 50 | 36 |

  At 30 Hz the plan's woofer is past its linear range, while the other two use 41 % of it. Between 35 and 50 Hz the
  plan's woofer moves less, but all three stay well inside the linear range there. So the aluminium and ceramic
  woofers distort less in the deep bass. The plan's woofer has about 3.5 dB more headroom at 40-50 Hz before it
  reaches its limit (103 against 99.4 dB at 40 Hz).
- **Above the crossover** the cone material matters: the aluminium and ceramic cones ring strongly at 4-8.5 kHz. Here
  the crossover holds the woofer 52 dB below the total at 4 kHz and 69 dB below at 8.5 kHz. Even with the 6-8 dB
  ringing peaks it stays more than 40 dB down, so the cone material does not decide anything in this speaker.

**Suited to a passive radiator box.** A radiator box wants a low resonance and a low Qts. In the fixed 50 L, the
lower resonance (23 against 27 Hz) and the heavier cone of the aluminium and ceramic woofers allow a flat tuning
5 Hz deeper (29.6 against 34.6 Hz). The plan's woofer would need a bigger box for the same depth.

**Flatness and directivity.** All three fit the crossover equally well: 0.87-0.88 dB rms in the listening window for
the aluminium and ceramic woofers, 0.98 dB for the plan's (with the SICA 5.5). Directivity is set by the coax, the head and the
woofer-to-coax spacing, which are the same for all three. The woofer plays only below 220 Hz, where an 8" cone
radiates evenly in all directions.

**Aluminium or ceramic:** the data shows no difference that matters here. Choose on price and availability.

## 2. Radiators

Eleven radiator types with complete maker data (`datasheets/passive_radiators.json`), two in the 50 L box each.
The added mass is the one giving the deepest bass without a hump (no rise of more than 0.5 dB). Chart 11.

| Woofer + 2 radiators | Added each | Tuning | -3 / -6 / -10 dB | Max at 30 / 40 Hz (1 m, half space) |
|---|---|---|---|---|
| plan: SB23NRXS45-4 + oval SB15SFCR-00 | 0 g | 34.3 Hz | 42.5 / 35.3 / 31.1 Hz | 91.2 / 100.7 dB |
| SB23NRXS45-4 + SB20PFCR-00 | 5 g | 34.6 Hz | 36.5 / 32.6 / 29.7 Hz | 93.3 / 103.0 dB |
| **SB23NBACS45-4 or CACS45-4 + SB20PFCR-00** | **35 g** | **29.6 Hz** | **31.8 / 28.3 / 25.4 Hz** | **98.5 / 99.4 dB** |
| SB23NBACS45-4 or CACS45-4 + Dayton RSS210-PR | 15 g | 29.2 Hz | 31.3 / 27.8 / 25.4 Hz | 101.0 / 98.8 dB |

- **Why the oval SB15SFCR-00 loses:** its mechanical Q is low (2.7). Its cone is also already heavy as supplied, so
  it tunes below the flat point without any added mass.
- **SB20PFCR-00:** round, 218 mm frame, about EUR 30 each (soundimports.eu). The 35 g each is added to the cone. SB's sheet gives no maximum added mass: check with SB or the dealer before buying.
- **At full power near 30 Hz** the SB20PFCR-00 reaches its usable travel first, at 98.5 dB (I count 80 % of its
  11 mm mechanical limit as usable). Dayton's RSS210-PR (EUR 100 each, up to 300 g may be added) never limits there,
  and the amplifier's 60 W does. That gains 2.5 dB at 30 Hz for EUR 140 more.
- **Placement:** one radiator per side panel, at the same height, facing each other. Their push on the box cancels,
  so the cabinet shakes less than with both on the rear. The owner allowed side-firing radiators. A rear mounting
  works acoustically too (they play below 60 Hz, where direction doesn't matter).

## 3. Box

50 L net, as in the plan. My estimate (Claude's call, to be measured from the real parts):

| | |
|---|---|
| Outside | W 260 x D 360 x H about 800 mm (18 mm MDF, 22 mm baffle) |
| Inside | 224 x 320 x about 764 mm = about 54.8 L gross |
| Taken from the air | woofer about 1.5 L, two radiators about 0.8 L, braces about 1.5 L, crossover board about 1 L: about 4.8 L |
| Woofer | centre 287 mm below the coax centre, 192 mm below the box top |
| Radiators | side panels, low (below the woofer's magnet), centres level |
| Crossover | inside the box, on the 3D-printed board with feet |
| Terminals | two 8 mm holes, low on the back panel |

SB publishes no displacement for the woofer or the radiators, so the 4.8 L is a guess. The height is fixed once the
parts are in hand.

## 4. Crossover

![response](../analysis/charts/13_response.png)

Fitted like VituixCAD's optimiser: all parts at once. The listening window (0-30 degrees) should be flat from 40 Hz
to 16 kHz over the box's own bass roll-off. Woofer and mid each sit 6 dB down at 220 Hz (the owner's crossover),
and mid and tweeter at 3 kHz (SICA's lowest allowed point for its tweeter). Every polarity pairing was tried. The
overall level was left free, since the owner does not need sensitivity.

| Branch | Parts (aluminium/ceramic woofer, SICA 5.5 coax) |
|---|---|
| Woofer | series coil 5.1 mH (iron core, about 0.3 ohm), shunt capacitor 73 uF |
| Mid, reversed polarity | series resistor 5.1 ohm, series capacitor 128 uF, shunt coil 4.4 mH, series coil 0.79 mH, shunt capacitor 5.3 uF |
| Tweeter, reversed polarity | series resistor 3.4 ohm, series capacitor 1.63 uF, shunt coil 0.25 mH, series capacitor 11.1 uF |

- **Parts:** 11, plus an optional 0.5 ohm resistor. The fit drove the resistor that SICA puts in series with the
  mid's shunt capacitor to its lower limit, so a plain capacitor does the job. The mid and tweeter network keeps
  SICA's own layout (ZC02810), with new values. The mid's low-pass coil is small (0.79 mH, the 6.5 needed 1.86 mH)
  because the 5.5 rolls off smoothly by itself.
- **Big parts:** the 128 uF capacitor is made of several film capacitors in parallel. Iron core is fine for the
  woofer coil. The coax coils are air core, 1.0-1.2 mm wire.
- **Polarity:** the mid and the tweeter are both wired reversed. With 12 dB/oct slopes at 220 Hz the woofer and mid
  sounds arrive about 120 degrees apart. Wired alike they cancel: the sum drops to 76.5 dB or less at 150-300 Hz,
  against 85.2-86.1 dB when reversed.
- **Crossover points reached:** woofer to mid at 222 Hz; mid to tweeter once, at 2.9 kHz. (With the 6.5 the mid's
  peak near 3.5 kHz made the levels cross three times, at 2.4, 3.1 and 3.6 kHz.)
- **Load:** the impedance dips to 2.7 ohm at 89 Hz (chart 15). There, the woofer's 3.3 ohm coil sits in parallel
  with the mid's filter. Asking the fit for 3.2 ohm lifted the dip only from 2.5 to 2.7 ohm. Any amplifier rated
  for 4 ohm drives it.

**With the plan's woofer** the same layout gives 88.1 dB at 2.83 V and 0.98 dB rms, with a 2.6 ohm dip at 98 Hz.
The part values are in `analysis/sound_design.json`.

## 4a. The coax: SICA 5.5 against 6.5

![coax](../analysis/charts/16_coax_compare.png)

The owner chose the 5.5 on 2026-12-19, for three reasons: the 220 Hz crossover is easy for it, its upper range is
more even, and a smaller coax could sit deeper in the waveguide. Each, against this model (same woofer, each coax with
its own fitted crossover):

| | 5.5 C 1.5 CP (chosen) | 6.5 C 1.5 CP |
|---|---|---|
| Listening window, worst / rms | 2.04 / 0.87 dB | 2.36 / 1.00 dB |
| Mid to tweeter crossing | once, 2.9 kHz | three times, 2.4-3.6 kHz |
| Mid's cone travel at 95 dB | 0.66 mm peak, at 126 Hz | 0.53 mm, at 110 Hz |
| A third of Xmax reached at | 101 dB at 1 m | 104 dB |
| 50 degrees off axis, 2 / 2.5 / 3 / 4 kHz | -1.9 / -3.7 / -4.7 / -8.9 dB | -3.0 / -5.3 / -5.5 / -7.5 dB |
| Directivity index, 2 / 3 / 4 kHz | 1.2 / 3.3 / 4.5 dB | 1.9 / 3.8 / 4.4 dB |

- **The crossover at 220 Hz:** easy. Its cone moves under a sixth of its rated travel at 95 dB. SICA rates travel
  at 10 % distortion, so a third of it is taken as the clean limit: the 5.5 reaches it 3 dB sooner than the 6.5.
- **The more even upper range:** confirmed. SICA's own curves show the 6.5's mid rising 4 dB from 500 Hz to 1 kHz,
  peaking at 3.5-4 kHz and notching at 6 kHz; the 5.5's mid is flatter and rolls off smoothly above 2.5 kHz. The
  window is flatter and the crossing clean.
- **The spread:** the 5.5 holds 1-2 dB more at 50-60 degrees from 1 to 3.7 kHz, so it is closer to the tweeter's at
  the crossover. Then it has one dip at 4.1 kHz, 1.4 dB deeper than the 6.5's at 3.6 kHz. Overall the directivity
  index is no smoother. These off-axis figures rest on an estimate: the head's BEM was run with the 6.5's cone, and
  the mid's spread is moved to the 5.5's by the ratio of two flat pistons (`system.cone_spread`). That ratio is least
  reliable around 4 kHz at 50-60 degrees, where the 6.5's cone has its first null. A BEM run of the head reworked
  round the 5.5 would replace it.
- **Deeper in the waveguide:** the waveguide's curve starts at the coax's own cone and frame edge, so a smaller coax
  does not slide down a fixed curve. Re-drawn from the 5.5's edge with the same formula, and with the petal tips
  held, how deep it sits depends on the cone's exit angle, which SICA does not publish: each degree moves it about 3 mm.
  At the owner's 23 degrees (2026-12-19; the 5.5's cone is a third narrower than the 6.5's but only a quarter shallower,
  so it ends steeper than the 6.5's 20.8) it sits 8.15 mm deeper. Its sound starts 5.6 mm nearer its front, so the
  woofer ends up 2.8 mm behind the coax instead of 4.7 mm: 0.65 degrees of phase at 220 Hz instead of 1.1. The box's
  front follows the flower's lower edge, which moves back 0.78 mm (closed-head design, revision 2026-12-19). The
  vertical spacing (287 mm) is set by the flower's size and does not change. The real cone's angle is measured
  before printing.

## 5. Directivity

![directivity](../analysis/charts/14_directivity.png)

- **Off axis** (chart 13, right): the curves fall smoothly with angle. At 30 degrees the level drops 0-2.6 dB across
  the band; at 60 degrees it drops 3.3 dB at 500 Hz, 6.1 dB at 1 kHz, 7 dB at 3 kHz and 10.4 dB at 10 kHz.
- **Directivity index** (on axis against the 0-60 degree average): it rises from 0.7 dB at 300 Hz to 3.1 dB at
  1 kHz, falls back to 1.2 dB at 2 kHz, then holds 3.3-4.5 dB from 3 to 8 kHz.
- **The one irregularity** is the dip at 2 kHz, which comes from the head and the coax's mid cone, not from the
  crossover. The head's BEM gain shows the mid widening there before the tweeter takes over; the 5.5's smaller cone
  widens a little more (section 4a). Crossing lower would match the two better, but SICA forbids crossing below 3 kHz.
- **Up and down at the woofer-to-coax crossover** (150-350 Hz): the woofer sits 287 mm below the coax. Above the
  axis the response changes by 0.2 dB at +15 degrees and 0.7 dB at +30. Below it changes by 0.7 dB at -15 and
  1.9 dB at -30. A seated listener sits slightly above the coax axis (about 0.9 m high), so on the good side.

## 6. What the model leaves out

- **Woofer baffle step:** a one-pole estimate (f = 115 / width, Linkwitz and Olson's rule of thumb), not a
  calculation of the real box with the head on top. A BEM run would replace it. TL v2's BEM pipeline needs
  bempp-cl, which isn't installed on this machine any more.
- **Head:** the effect of the head on the mid and tweeter comes from TL v2's BEM (`analysis/waveguide/gain.json`),
  computed sideways, with the 6.5's cone. Upwards is taken to be the same, because the head is a revolved shape
  with petals. For the 5.5 the mid's spread is moved by the ratio of two flat pistons; the tweeter's is kept. Both
  are estimates until the head reworked round the 5.5 is simulated (`waveguide_bem.py` needs bempp-cl installed).
- **Coax curves:** traced from SICA's data sheets. On both sheets the crossover page and the driver page disagree
  on the tweeter: SICA's own network on the driver curves is 3-8 dB louder at 1.5-3 kHz than SICA's measured result.
  The 5.5's two pages also disagree on the mid at 400-700 Hz: the driver page has it about 4 dB louder there than the
  crossover page allows; from 1 to 3 kHz they agree within 2.2 dB. So the mid's level against the woofer and the
  tweeter from 300 Hz to 1 kHz is uncertain by up to 4 dB. All are known failing tests in
  `analysis/tests/test_xover.py`; only a measurement settles them.
- **Coax offset:** the tweeter's depth inside the coax, relative to the mid, is unknown. It sets the phase at 3 kHz.
- **The bubble and the timing:** the model reads both from the head as built round the 5.5 (2026-12-19): 14.14 L of
  net air and the woofer 2.8 mm behind the coax. Both rest on the 5.5's cone exit angle, estimated at 23 degrees until
  the real driver is measured (section 4a).
- **Levels:** the T/S model reads 1.2-1.3 dB above SB's measured sensitivities. All levels here are scaled to the
  data sheets.
- **Volume:** the box volume and the displacement of the parts are estimates (section 3).

## 7. Options

| | Woofer | Radiators | Bass -3 dB | Max at 30 Hz | Level at 2.83 V | Note |
|---|---|---|---|---|---|---|
| **A (chosen)** | SB23NBACS45-4 or SB23CACS45-4 | 2x SB20PFCR-00 + 35 g, sides | 32 Hz | 98.5 dB | 86.0 dB | radiators cost about EUR 60 |
| B | same | 2x Dayton RSS210-PR + 15 g, sides | 31 Hz | 101.0 dB | 86.0 dB | +2.5 dB at 30 Hz, about EUR 140 more |
| C | SB23NRXS45-4 (plan) | 2x SB20PFCR-00 + 5 g | 36.5 Hz | 93.3 dB | 88.1 dB | cone past its linear range at 30 Hz at 95 dB |

Levels with the SICA 5.5 coax. **Why A:** it meets the owner's three criteria. Its deep bass distorts least: 41 % of
the linear travel at 30 Hz, against 122 % for the plan's woofer. Its response is the flattest of the three (0.87 dB
rms). Its directivity equals the others'. B only buys headroom at 30 Hz, at full power.

## 8. Found along the way

- **Owner's simulator:** `loudspeaker-sim` labels its woofer excursion "peak", but the value is rms, which is
  1.41 times smaller (`analysis/tests/test_bass_pr.py`). Worth fixing there.
- **SICA's data:** the crossover page (27/06/2023) and the driver page (14/12/23) of each SICA sheet disagree on
  the tweeter, and the 5.5's on the mid at 400-700 Hz too (section 6). The 5.5's sheet gives 6 holes 4.2 mm on a
  138 mm circle; its web page says 5 mm on 139 mm. The sheet is used; the real driver is checked before printing.
- **sculta** (github wrong-nebula/sculta, GPL-3.0, a headless mesh modeller with watertight checks) could replace
  Blender for building the head. It isn't installed, and installing it needs the owner's approval. It has no
  acoustics.
- **Two faults in my own first fit, now fixed and covered by tests** (`analysis/tests/test_system.py`):
  - The fit had no polarity setting, so the woofer and mid cancelled at 150-300 Hz.
  - Its flat target included the woofer's treble roll-off, which pulled the treble down 10-15 dB.

## Files

- `analysis/bass_pr.py`, `analysis/bass_options.py` (+ `.json`): the box and radiator study.
- `analysis/xover.py`: the ladder-network solver.
- `analysis/sica_trace.py`: SICA's curves read from the data sheets' vector paths (`analysis/sica_z002810/`,
  `analysis/sica_z004102/`).
- `analysis/system.py`: the three drivers (either coax), the networks and the fit.
- `analysis/sound_design.py` (+ `.json`): everything in this note.
- Charts: `analysis/charts/11_bass.png`, `12_travel.png`, `13_response.png`, `14_directivity.png`,
  `15_impedance.png`, `16_coax_compare.png`.
- Tests: `python -m pytest analysis/tests` (19 pass; 3 known SICA mismatches marked as expected to fail).

Prior art checked:
- the owner's `loudspeaker-sim`: Small's radiator model, used as a cross-check;
- TL v2's BEM gain, reused as data; TL v2's `sica_trace.py`, forked to read any SICA coax sheet;
- the flat piston's directivity 2 J1(ka sin t) / (ka sin t) (Kinsler; Beranek), for moving the BEM's mid spread
  from the 6.5's cone to the 5.5's;
- VituixCAD, XSim and WinISD, installed and left for the owner's measurement-based tuning;
- Small 1974 (radiator box) and Thiele 1961 (vented limit), as the model;
- the VituixCAD-style optimiser, built with scipy `least_squares`.

Nothing installed: bempp-cl, PySpice, lcapy and scikit-rf are not on this machine. The ladder solver is about
60 lines of numpy, checked against closed forms.
