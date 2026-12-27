# Sound design: woofer, radiators, box and crossover

2026-12-18, last revised 2026-12-27 for the new woofer, the SB23MFCL45-4, and its simpler filter. Earlier revisions:
2026-12-19 the new coax; 2026-12-23 the makers' measured files; 2026-12-24 SICA's polar plots, stocked parts from one
shop, the mid-tweeter crossing held at SICA's 3 kHz minimum; 2026-12-25 the Q head's simulation (section 4a);
2026-12-26 SICA's 120 W for the whole coax, the ceiling for test tones and the speaker's power rating. Predicted from
published data, before anything is built.

> **The speaker is rated 120 W into 4 ohm** (the owner's decision, 2026-12-26: "decided: max rated watts: 120"):
> pink noise from 20 Hz to 20 kHz with a 6 dB crest factor, the way SICA rates the coax. Shared out by the crossover
> (section 4, Power rating), the parts allow up to 440 W: the first limit is the tweeter's 20 W resistor, at 448 W. At
> 120 W every crossover part is inside its rating, the woofer inside its linear travel (6.7 of 12 mm) and the radiators
> inside theirs (5.2 of 8.8 mm). **Test tones and sweeps stay under 15.5 V rms at the amplifier, a 60 W sine into
> 4 ohm** (the owner: "I don't listen loud, so we can indicate a power limit of our choosing"): a steady sine puts all
> its power into one frequency. Up to 15.5 V everything is inside its rating (Rw 30.2 of 50 W, Rt 13.4 of 20 W); Rt
> passes its rating from 90 W, Rw from 99.5 W. **The amplifier can give 41.2 V, and a steady tone near 119 Hz at that
> voltage would put 141 W into the 50 W Rw**, so the volume is what protects it. The amplifier clips a 6 dB-crest
> signal at 212.5 W.

> **New woofer and filter (the owner, 2026-12-27).** The SB23MFCL45-4 replaces the SB23CACS45-4, and one 1.5 ohm
> resistor in series with the woofer's coil replaces the three-part compensation network across it: 12 parts instead of
> 14, EUR 103.66 a speaker instead of 171.91. **What it buys:** twice the linear travel, so at the test-tone ceiling the
> bass is limited by the ceiling, not by the cone, from 30 Hz up, and 4 to 5 dB more bass is there above it from 35 to
> 50 Hz. **What it costs:** about 3 dB of sensitivity (82.0 against 85.3 dB with stocked parts), and a bass that
> follows the box's own roll-off within -2.1 to +1.6 dB instead of within 0.4 dB. The cheaper filter would have worked
> with the ceramic woofer too; the travel is what the new woofer brings.

**Owner's choices:** option A (2026-12-18, section 7). The box size follows from it (section 3), and the head is
built to that box. **The coax is the SICA 5.5 C 1.5 CP (Z002810)** (2026-12-19; section 4a). **The woofer is the
SB23MFCL45-4** (2026-12-27; the ceramic SB23CACS45-4 from 2026-12-23), **with one series resistor** in place of the
compensation network ("will be series resistor") **and the same radiators** ("keep the sb radiators"). **The woofer
lies flush in the baffle and the box leans back 4°** (the owner, 2026-12-27; 2° before). The lean moves the coax 16 mm back
against the woofer, about half of the woofer's 31 mm. It is worth under 0.1 dB at 220 Hz, and at 3 m, for ears 0.9 to 1.1 m
up (0.3° to 4.1° under the coax's axis), the modelled response stays within 0.3 dB of the axis's. **One stocked part per position, from
quint-store** is the owner's choice of 2026-12-24 (section 4).

**The owner's rule for the coax (2026-12-24):** every SICA figure comes from SICA's product page, SICA's Z002810.pdf
or SICA's measurement workbooks that the owner sent. Where those don't give something, this note says so.

**SICA data used:**
- **5.5 C 1.5 CP (Z002810), the coax:** https://sica.it/wp-content/uploads/2023/12/Z002810.pdf, linked from the
  product page the owner gave, saved as `datasheets/Sica_Z002810_2023.pdf` (sha256 78575add...9ca7b). Its pages:
  - driver page dated 14/12/23, "5,5 C 1,5 CP 8+8 ohm": the T/S values, the 8 L / 68 Hz test box curve and the 3 kHz
    tweeter minimum used here all come from it;
  - polar page dated 21/03/2019, named "5,5 C 1,5 PL", same code: the mid's and the tweeter's off-axis curves
    (0-60 degrees), used since 2026-12-24 for the whole speaker off axis;
  - crossover page ZC02810 dated 27/06/2023 (2.8 kHz, 18 dB/oct high-pass, 12 dB/oct low-pass).

The sheet's curves are read from their vector paths by `analysis/sica_trace.py` (forked from TL v2's) into
`analysis/sica_z002810/` (`curves.json`, `polar.json`).

**Measured files (2026-12-23), from the owner:** SICA's own measurements of the 5.5 (`analysis/sica_z002810/`, the zip
as sent; `analysis/sica_measured.py` writes the driver files from it) and SB Acoustics' of the SB23CACS45-4
(`analysis/sb23cacs45_4/`, kept for the comparison). SB publishes no such files for the SB23MFCL45-4, so its curves are
read off the data sheet's chart (`analysis/sb23mfcl45_4/`, `analysis/sb23mfcl45_trace.py`). Each folder's `SOURCES.md` gives the source, date and checksums. They replace the traced
curves in the model. SICA's agree with the traced ones within 0.2 dB rms.

## In short

- **Woofer:** SB23MFCL45-4 (mineral-filled polypropylene cone, long-stroke motor, 12 mm of linear travel each way,
  150 W), modelled from SB's data sheet. It has the bass depth of the ceramic SB23CACS45-4 in the same 50 L box with
  nearly twice the travel, and is about 3 dB less sensitive in this crossover.
- **Radiators:** two round SB20PFCR-00, one on each side panel, facing each other, each with 35 g added.
- **Bass:** the finished speaker is 3 dB down at 30 Hz and 6 dB down at 27 Hz (the plan: 43 and 35 Hz).
- **Coax:** SICA 5.5 C 1.5 CP. Its mid crosses cleanly to the tweeter, once, and its cone reaches a third of its rated
  travel at 98.5 dB at 1 m. Off axis the model takes SICA's own polar plots. The Q head's effect on them is simulated,
  passed the smoothness check against the study that chose Q, and is in the crossover model since the refit of
  2026-12-25 (section 4a).
- **Crossover:** 12 parts, crossing at 219 Hz and 3.2 kHz (SICA's minimum for the tweeter is 3 kHz). With the stocked
  parts the listening window stays within 1.9 dB of its level from 60 Hz to 15 kHz (0.78 dB rms; the head's own dip
  near 1 kHz is part of it). The speaker plays 82.0 dB at 2.83 V; its load dips to 3.28 ohm at 72 Hz, just inside
  what IEC 60268-5 allows for 4 ohm (3.2).
- **Power rating:** 120 W into 4 ohm (the owner's decision), pink noise from 20 Hz to 20 kHz with a 6 dB crest
  factor, as SICA rates the coax. The parts allow up to 440 W, a margin of 3.67 (section 4, Power rating).
- **Loudness:** the loudest sine. From 30 Hz up the ceiling for test tones and sweeps sets it (a 60 W sine into 4 ohm,
  15.5 V at the amplifier): 93.8 dB at 30 Hz, 96.2 at 40 Hz (1 m, free field; against a wall about 6 dB more in the
  deep bass), 95-99.5 dB from 50 Hz to 20 kHz (chart 17; 94.9-99.1 dB from 300 Hz to 16 kHz with the stocked parts,
  `test_the_rating_leaves_margin`). Below 30 Hz the radiators' travel does.
- **Stocked parts (2026-12-27, prices of 2026-12-24):** the fitted values were rounded to parts quint-store
  stocks, one part per position, one at a time with the rest refitted; between parts that fit about equally well
  (within 2 % of the best fit's cost), the cheaper one wins (`analysis/parts_round.py`, chart 19). 12 parts, EUR 103.66
  a speaker (the 50 W resistor from RS: quint-store's largest is 20 W). The response stays as good as fitted (0.78
  against 0.79 dB rms, largest step 1.85 against 1.90 dB); the level falls 0.6 dB. With every part anywhere inside its
  tolerance (300 draws), the worst step is 2.2 dB. The parts list is `analysis/parts_bom.json`, and section 2 of
  `docs/box-build.md` repeats it with the board.
- **What stays open:** these values come from the makers' data and models. The owner's plan (2026-12-24) is to
  measure the built speaker first, refit in this project's own model and only then buy the crossover parts
  (`docs/measuring.md`).

## 1. The woofers

The three SB23s compared at first have the same frame, motor, voice coil (45.5 x 19 mm), gap (6 mm), magnet, shorting
ring and linear travel (13 mm peak to peak), and differ in the cone. The SB23MFCL45-4 shares the frame and cut-out but
has a longer coil (32 mm in an 8 mm gap), a 2.0 kg magnet and a heavier cone. Sources: SB data sheets in `datasheets/`
(MFCL REV.5 04.05.2026; the NRXS sheet is marked "Preliminary data", REV.1 30.04.2026; NBAC REV 04.05.2026; CAC REV.1
04.05.2026).

| | SB23MFCL45-4 (chosen) | SB23NRXS45-4 (plan) | SB23NBACS45-4 | SB23CACS45-4 (until 2026-12-27) |
|---|---|---|---|---|
| Cone | mineral-filled polypropylene | not named on the sheet | aluminium | ceramic |
| Fs, Qts, Vas | 27 Hz, 0.34, 37 L | 27 Hz, 0.30, 87.5 L | 23 Hz, 0.33, 95 L | 23 Hz, 0.33, 95 L |
| Moving mass, Qms | 59 g, 7.7 | 27.2 g, 5.55 | 32 g, 5.4 | 33 g, 6.0 |
| Sensitivity (2.83 V, 1 m) | 87.5 dB | 92 dB | 90 dB | 90 dB |
| Linear travel, peak to peak | 24 mm | 13 mm | 13 mm | 13 mm |
| Rated power | 150 W | 60 W | 60 W | 60 W |
| Depth behind the flange's back | 122 mm (131 behind the baffle's face, flush) | 81 mm | 81 mm | 81 mm |

**Distortion.** SB publishes no distortion curves for any of them, and I found no independent measurements (looked for the first
three on 2026-12-18). What the data does settle:

- **Below the 220 Hz crossover** travel sets the distortion: how much of its linear range a woofer uses for the same
  loudness (chart 12). That depends on that range and on how deep the box can be tuned:

  | Cone travel for 95 dB at 1 m, % of the linear range | 25 Hz | 30 Hz | 35 Hz | 40 Hz | 50 Hz | 63 Hz |
  |---|---|---|---|---|---|---|
  | **SB23MFCL45-4, box tuned to 29.6 Hz** | 102 | 18 | 27 | 29 | 25 | 18 |
  | SB23NRXS45-4, box tuned to 33.5 Hz | 443 | 82 | 27 | 38 | 39 | 30 |
  | SB23NBACS45-4 / CACS45-4, box tuned to 29.6 Hz | 182 | 33 | 48 | 52 | 44 | 32 |

  The chosen woofer uses a little over half of what the aluminium and ceramic ones do at every frequency: for the same
  loudness and box its cone moves about as far, but its linear range is almost twice theirs. At 30 Hz the plan's woofer
  uses four times as much of its range, and at 25 Hz it is far past it.

  Corrected 2026-12-23 (independent review): below the crossover the travel for a given loudness is set by the cone's
  area, the box and the radiators alone, not by the motor or any correction of the level, so the aluminium and ceramic
  woofers (the same area) need exactly the same. The table of 2026-12-18 had scaled each woofer's travel by its sheet's level
  correction (13-14 % too high), and a first refit claimed the ceramic needed less: neither was true.
- **Above the crossover** the cone material does not matter here: the crossover holds the woofer 34 dB below the total at
  1 kHz and 57 dB below at 4 kHz.

**Suited to a passive radiator box.** SB calls the MFCL "optimized for smaller enclosures": with a Vas of 37 L the box's
air is the softer spring, and in the fixed 50 L it plays flat to a lower corner (28.3 Hz against 31.5 for the ceramic,
section 2) with the same radiators and the same 35 g.

**Its price is sensitivity:** the cone weighs 59 g, so it needs about twice the power for the same loudness.

**Directivity** is set by the coax, the head and the woofer-to-coax spacing. The woofer plays only below 220 Hz, where
an 8" cone radiates evenly in all directions. Its deeper motor and the flush mounting put its acoustic centre 31.4 mm behind the coax's (the
ceramic: 1.55 mm), 7.3 degrees of phase at 220 Hz; the fit takes that into account.

**The choice (2026-12-27).** An outside review the owner supplied proposed the MFCL with a simpler filter. Checked in
this model, its case for the woofer holds: 4 to 5 dB more output from 35 to 50 Hz. The simpler filter does not depend
on the woofer (section 4).

## 2. Radiators

Eleven radiator types with complete maker data (`datasheets/passive_radiators.json`), two in the 50 L box each.
The added mass is the one giving the deepest bass without a hump (no rise of more than 0.5 dB), except the chosen pair's:
there that rule asks for 70 g each (3 dB down at 25.8 Hz), and the 35 g is kept, because heavier radiators run out of travel
no later and lose level at 30 to 40 Hz through the crossover. Chart 11.

Corrected 2026-12-27: the added weight changes a radiator's mass, not its friction. Until then the model kept the sheet's Qms
with the weight on, which gave the SB20PFCR-00 21 % too much friction at 35 g. The comparison with Speaker Box Genius 2.1.0
(an independent box simulator: same inputs, 20 to 100 Hz, within 0.3 dB, 0.05 mm of cone travel and 0.4 ohm) showed it. All
figures and charts were recalculated: up to 0.3 dB more near 27 Hz, 3 % more radiator travel, and the same parts to buy.

| Woofer + 2 radiators | Added each | Tuning | -3 / -6 / -10 dB | Max at 30 / 40 Hz (1 m, half space) |
|---|---|---|---|---|
| **SB23MFCL45-4 + SB20PFCR-00 (chosen)** | **35 g** | **29.6 Hz** | **28.3 / 26.6 / 24.8 Hz** | **99.6 / 105.5 dB** |
| SB23MFCL45-4 + oval SB15SFCR-00 | 25 g | 28.9 Hz | 31.8 / 27.9 / 25.5 Hz | 98.9 / 104.6 dB |
| SB23MFCL45-4 + Dayton RSS210-PR | 40 g | 26.7 Hz | 26.1 / 24.5 / 23.0 Hz | 105.0 / 104.0 dB |
| plan: SB23NRXS45-4 + oval SB15SFCR-00 | 0 g | 34.3 Hz | 42.5 / 35.3 / 31.1 Hz | 92.5 / 102.0 dB |
| SB23NRXS45-4 + SB20PFCR-00 | 10 g | 33.5 Hz | 36.3 / 32.0 / 28.9 Hz | 96.3 / 103.4 dB |
| SB23NBACS45-4 or CACS45-4 + SB20PFCR-00 | 35 g | 29.6 Hz | 31.5 / 27.9 / 25.2 Hz | 99.6 / 100.6 dB |
| SB23NBACS45-4 or CACS45-4 + Dayton RSS210-PR | 10 g | 29.8 Hz | 31.3 / 28.1 / 25.8 Hz | 101 / 100.4 dB |

Maximum levels: the woofer alone, sine, the first limit reached (`analysis/sound_design.json`, `bass`). Travel limits
do not depend on the woofer's level (section 1); only a power limit does. The chosen woofer is limited by its rated
150 W from 40 Hz up, and by the radiators' travel below.

- **Why the oval SB15SFCR-00 loses:** its mechanical Q is low (2.7). Its cone is also already heavy as supplied, so
  it tunes below the flat point without any added mass.
- **SB20PFCR-00:** round, 218 mm frame, about EUR 30 each (soundimports.eu). The 35 g each is added to the cone. SB's sheet gives no maximum added mass: check with SB or the dealer before buying.
- **What the new woofer asks of the radiators** (the owner's question, 2026-12-27). At the speaker's 120 W they work less:
  5.3 mm at their peaks against about 8.4 with the ceramic, because the MFCL plays quieter from the same voltage. For the same
  loudness they work the same, since near 30 Hz they make most of the sound. At full output they are the limit from
  about 23 to 35 Hz (99.6 dB at 30 Hz, 80 % of their 11 mm mechanical limit counted as usable), so below 35 Hz the new
  woofer adds nothing. A loud steady tone there could drive them to their stops.
- **Dayton's RSS210-PR** (EUR 100 each) would allow 5 dB more at 30 Hz, for about EUR 280 more a pair of speakers and new
  holes and guards. Not taken: "keep the sb radiators" (the owner, 2026-12-27).
- **Placement:** one radiator per side panel, at the same height, facing each other. Their push on the box cancels,
  so the cabinet shakes less than with both on the rear. The owner allowed side-firing radiators. A rear mounting
  works acoustically too (they play below 60 Hz, where direction doesn't matter).

## 3. Box

50 L net, as in the plan. Designed in `box/box_layout.py` (2026-12-23); every cut, hole and step is in
[`docs/box-build.md`](box-build.md), the drawings in `box/drawings/`.

| | |
|---|---|
| Outside | W 260 x D 360 x H 774 mm (19 mm MDF, 22 mm baffle); on four printed feet on gel pads that reach 20 mm past the sides, leaning back 4° (front feet 20.7 mm taller), the box 15.80 mm up at the back, so that the tweeter's centre, 95 above the top, is 905 above the floor; its axis at about 1.12 m 3 m away |
| Inside | 222 x 319 x 736 mm = 52.12 L gross |
| Taken from the air | the two cross braces 1.61 L, the crossover board 0.24 L, the crossover parts 0.26 L, the woofer 0.57 L, the corner blocks under the feet 0.55 L, the corner cuts and their backing blocks 0.12 L, the resistor's heat sink, cable guide, wires 0.16 L; the radiators give back 0.83 L, since the air in their cut-outs counts for the box and their bodies behind the panels take less: 49.43 L net (the itemised budget is in docs/box-build.md) |
| Woofer | centre 137 mm below the box top (637 above the bottom face), 232 mm under the coax's axis, flush in a recess Ø235 x 10 |
| Radiators | one per side, between the two braces, centres 433.5 mm below the top and 181.5 behind the front face, flush in recesses Ø219 x 8 (the owner, 2026-12-27) |
| Braces | two, 19 mm, each with a cross: rails 35 mm and bars 25 mm on the centre lines round four windows, glued to all four walls, the upper one under the woofer's cut-out and T-nuts; lowest panel mode 426 Hz |
| Crossover | one printed board lying face up on the floor of the bottom compartment, on the corner blocks; the 50 W resistor on a finned heat sink on the baffle's inner face above its front edge |
| Terminals | two 4.5 mm holes, 100 mm above the bottom face, on the back |

The drivers' displacements behind the panels come from the makers' drawings and SB's 3D model;
`box/build_box.py` checks the braces, the board and the corner blocks in the ledger against solids in the 3D model. The box grew from 750 to 760 mm when the
corner blocks under the feet took 0.55 L, then to 771 when the walls went from 18 to 19 mm (owner, 2026-12-23), then to 774 when
the crossover moved to the floor and the braces got their crosses (owner, 2026-12-26; spec
`docs/superpowers/specs/2026-12-26-crossover-on-the-floor-design.md`): the crosses take 0.36 L, and at 771 the net air would
have been 49.80 L, only 0.10 L from the edge of the ±0.3 L then allowed.

**The new woofer in it (2026-12-27).** The SB23MFCL45-4 has a bigger motor and lies flush in the baffle, so the net air is
49.43 L, 0.57 L under the 50 L the bass is designed for. The box keeps its 774 mm: 8.0 mm more height would restore the
50 L, for less than 0.1 Hz of tuning. The radiators keep their 35 g. The woofer-alone impedance peaks sit at 21.5 and 41 Hz,
with the dip between them at 29.4 Hz; the build guide's tuning check (section 13) uses these figures.

**The head's BEM case was not re-run for it.** The boundary-element case of the head on the box
(`analysis/head_bem.py`, `head_bem/head_bem.json`) holds the 771 mm box. Of the outside, only the box's bottom edge
moved, 3 mm down: the woofer, the coax and the box's top are placed from the top and stay where they were, and the
feet and the floor are not in the model. That edge is 0.64 m under the woofer's centre and 0.87 m under the coax's
axis, where the mesh is coarsest (beyond 500 mm from the coax) because it hardly counts, and 3 mm is under a twentieth
of a wavelength even at the case's highest frequency, 4.5 kHz. The crossover's move to the floor is inside the box and
does not reach the outside sound field.

Nor do the changes of 2026-12-27 call for a new run. The case holds the woofer as a flat piston level with the baffle, which
the flush woofer is closer to than the old one on the baffle's face; its surround, 7.1 mm proud, is not in it. The radiators,
the feet and the floor are not in it either, and in a free field leaning the whole speaker back only turns the result, which
the seat's angle takes (section 3). The piston is still the ceramic woofer's 216 cm² against 210 now, 1.4 % in radius, and it
is only compared with the same piston in an endless wall.

## 4. Crossover

![response](../analysis/charts/13_response.png)

Fitted like VituixCAD's optimiser: all parts at once. The listening window (0-30 degrees) should be flat from 30 Hz
to 16 kHz over the box's own bass roll-off (from the T/S model with the voice coil a plain resistance: the coil's own
loss above 100 Hz is for the crossover to make up, not part of the target). Woofer and mid each sit 6 dB down at 220 Hz (the owner's crossover),
and mid and tweeter at 3 kHz (SICA's lowest allowed point for its tweeter). Every polarity pairing was tried. The
overall level may sit up to 4 dB under the woofer's own level, never above it: the coax is padded down to the woofer.

**Why the bass filter needs damping** (found 2026-12-23, from the owner's "response curves of woofer dont match response
curve of overall loudspeaker"). Seen from the amplifier, the cone's moving mass acts like a capacitor, and the low-pass
coil resonates with it. With the MFCL and the stocked parts, but no damping, the filter would feed the woofer 4.55 dB more
than the amplifier gives at 67 Hz, and the load would fall to 1.83 ohm at 73 Hz. Two cures were compared on 2026-12-27:

| | Compensation network (R-L-C across the woofer) | One resistor in series with the coil |
|---|---|---|
| Parts in the woofer's filter | 5 | 3 |
| Woofer filter, per speaker | EUR 115 | EUR 47 |
| Bass against the box's own roll-off, 30-300 Hz | within 0.4 dB (ceramic woofer) | -2.7 to +1.2 dB as fitted, -2.1 to +1.6 dB stocked (MFCL) |

**The owner chose the series resistor** ("will be series resistor"): a room changes the bass by more than the difference.
I had recommended the network on 2026-12-23 without testing the plain resistor or offering it; an outside review the owner
supplied raised it. It would have worked with the ceramic woofer too. With Rw in, what is left of the lift is 0.97 dB at
51 Hz.

![crossover](../analysis/charts/18_crossover.png)

| Branch | Parts as fitted (SB23MFCL45-4 flush, SICA 5.5, the Q head simulated), 2026-12-27 | Stocked |
|---|---|---|
| Woofer | series coil 5.47 mH (iron core), series resistor 1.5 ohm (50 W), shunt capacitor 330 uF | 5.6 mH, 1.5 ohm, 330 uF |
| Mid, reversed polarity | series resistor 7.04 ohm, series capacitor 39 uF, shunt coil 12 mH, series coil 1.41 mH, shunt capacitor 3.64 uF | 6.2 ohm, 39 uF, 10 mH, 1.5 mH, 3.3 uF |
| Tweeter, reversed polarity | series resistor 7.13 ohm, series capacitor 2.38 uF, shunt coil 0.10 mH (its floor), series capacitor 16.2 uF | 7.5 ohm, 1.8 uF, 0.12 mH, 12 uF |

- **Parts:** 12. The mid and tweeter network keeps SICA's own layout (ZC02810) with new values, less the resistor SICA puts
  in series with the mid's shunt capacitor (the fit drove it to about 0.5 ohm, and taking it out changed nothing).
- **Held at 3 kHz:** SICA gives 3.0 kHz as the tweeter's lowest crossover. The fit keeps the tweeter at least 0.5 dB
  under the mid below 3 kHz, and its targets cross at 3.15 kHz so that rounding to stocked parts cannot pull the crossing
  under 3 kHz. Result: 3129 Hz as fitted, 3173 Hz with the stocked parts.
- **The tweeter's shunt coil from 0.10 mH** (2026-12-25): a smaller one gained nothing and put far more of a high tone's
  power into Rt.
- **Rw, 1.5 ohm, 50 W:** 1.0 W at 2.83 V; 30.2 W with a sine near 73 Hz at the test-tone ceiling (15.5 V); 11.1 W of pink
  noise at the speaker's 120 W rating. It passes its 50 W from a 99.5 W sine. **At the amplifier's full 41.2 V a tone near
  119 Hz would put 141 W into it.** It sits in an aluminium case on a heat sink, clear of the printed board (PETG softens
  from 70-80 degrees C). It must never be bridged: without it the load falls to 1.83 ohm.
- **The two 20 W resistors (Rm, Rt):** quint-store's largest. 10 W of pink noise puts 0.41 and 0.45 W into them; the 120 W
  rating, 4.9 and 5.4 W. A sine at the test-tone ceiling puts at most 8.3 W into Rm (near 590 Hz) and 13.4 W into Rt (near
  13 kHz). Rt passes its 20 W from a 90 W sine; at 100 W it takes 22.3 W and Rm 13.9 W. At the full 41.2 V they would take
  59 W (Rm) and 74 W (Rt). So test tones stay under 15.5 V (the build guide).
- **The iron-core coil L1.** Jantzen gives no saturation figure for it. MTG Designs measured the 1.0 mH of the same H-core
  series up to 1200 W: 0.5 % distortion at 12.3 A rms, no saturation at 16.6 A rms. On one core the same flux comes at
  sqrt(1/L) of the current, which gives 5.2 and 7.0 A rms for 5.6 mH. The heaviest duty at the test-tone ceiling is 4.48 A
  rms at 73 Hz, a margin of 1.56. At the 120 W rating its peaks are 5.44 A against 9.92 A (peaks taken as twice the rms,
  probably optimistic); they reach that bound at 400 W. At the full 41.2 V a steady tone would put 9.71 A rms through it,
  past the bound. L1 has a larger core than the coil MTG measured (0.325 kg of iron against 0.252), so the bounds should be
  on the safe side: reasoned, not measured.
- **Polarity:** the mid and the tweeter are both wired reversed. Then the woofer and the mid are 28 degrees apart at 220 Hz
  with the stocked parts (chart 18, right). Wired alike they cancel: the sum drops to 69-75 dB at 150-300 Hz, against
  81.0-81.9 dB when reversed.
- **Crossover points reached:** woofer to mid at 219 Hz; mid to tweeter once, at 3.2 kHz. On axis the mid and tweeter are 39
  degrees apart at 3 kHz with the stocked parts (42 as fitted). How far apart they really are depends on the tweeter's
  timing against the mid, which SICA's files don't carry (section 6).
- **Load:** the impedance dips to 3.28 ohm at 72 Hz (chart 15), just inside what IEC 60268-5 allows a 4 ohm speaker (3.2).
  The amplifier is still best rated into 2 ohm. The owner's, an Audiophonics LPA-S400ET with two Purifi 1ET400A modules, is
  rated 425 W into 4 ohm and 450 W into 2 ohm: 41.2 V rms, held down to 2.75 ohm, so its current does not bind. Its volume
  is what keeps a steady tone under the ceiling: at its lowest gain setting (20 dB) a 2 V source at full scale gives about
  20 V as a steady tone (100 W into 4 ohm), about 2 dB over. Music, whose average is far below its peaks, stays well under.

Only the owner's woofer is fitted. The part values are in `analysis/sound_design.json`.

**Loudness** (chart 17): each part's limit through the crossover, as the loudest sine before it is reached (1 m, listening
window, free field, so 5.7 dB under the half-space figures of section 2 in the deep bass; a speaker against a wall gets most
of that back): the woofer's and radiators' travel, the woofer's rated 150 W, the mid's travel (SICA's Xmax, at 10 %
distortion; uncertain by about 2 dB, section 6), the coax's rated power, and the ceiling for test tones and sweeps.

- **The coax's 120 W is for the whole driver,** cone and tweeter together (the owner, 2026-12-26; SICA's sheet: "Rated
  Power AES 120 W", 2 h of pink noise, 6 dB crest factor, in free air, on the rated Zmin). On the cone section's lowest
  impedance above resonance, 6.45 ohm, that is a test voltage of 27.8 V rms. **SICA states neither the test's band nor how
  the power splits between the two sections, so the split here is the model's estimate:** pink noise from 20 Hz to 20 kHz,
  the tweeter behind SICA's minimum filter (a 2nd-order high-pass at 3.0 kHz, taken as Butterworth), the cone behind the
  matching low-pass. That gives the cone 72.5 % of the power, 23.7 V rms on its own terminals, and the tweeter 27.5 %,
  14.6 V rms (`sound_design.coax_volts`). Neither share is reached within the test-tone ceiling.
- **The ceiling for test tones and sweeps, a 60 W sine into 4 ohm** (15.5 V rms at the amplifier; the owner's choice of
  2026-12-26: "I don't listen loud, so we can indicate a power limit of our choosing"): there every crossover part is inside
  its rating under a steady sine (Rw 30.2 of 50 W, Rm 8.3 of 20, Rt 13.4 of 20; L1's margin 1.56).

![loudness](../analysis/charts/17_max_level.png)

| Hz | 25 | 30 | 40 | 50 | 63 | 80 | 100 | 150 |
|---|---|---|---|---|---|---|---|---|
| Loudest sine, dB at 1 m | 85.5 | 93.8 | 96.2 | 96.9 | 96.7 | 95.6 | 95.7 | 97.7 |
| First limit | radiator travel | test-tone ceiling | test-tone ceiling | test-tone ceiling | test-tone ceiling | test-tone ceiling | test-tone ceiling | test-tone ceiling |
| Amplifier, V rms | 12.9 | 15.5 | 15.5 | 15.5 | 15.5 | 15.5 | 15.5 | 15.5 |

From 30 Hz up the first limit is the test-tone ceiling everywhere:

| Hz | 220 | 300 | 500 | 1k | 2k | 3k | 4k |
|---|---|---|---|---|---|---|---|
| Loudest sine, dB at 1 m | 97.0 | 96.5 | 98.0 | 95.7 | 98.2 | 96.4 | 96.9 |

| Hz | 5k | 6.3k | 8k | 10k | 12.5k | 16k | 20k |
|---|---|---|---|---|---|---|---|
| Loudest sine, dB at 1 m | 97.3 | 96.1 | 99.0 | 96.3 | 97.7 | 99.5 | 99.4 |

Above the ceiling (chart 17, dotted) the amplifier's 41.2 V would allow 104-107 dB from 150 Hz to 6 kHz, and the tweeter's
share of the coax's power 103-107 dB above; but there the resistors pass their ratings. At 3 m the levels are 9.5 dB lower
in free field.

**Power rating: how the crossover shares the power** (`power_rating` in `analysis/parts_bom.json`, from
`parts_round.power_rating`). **The speaker is rated 120 W into 4 ohm**, the owner's decision (2026-12-26: "decided:
max rated watts: 120"). The signal is the one SICA rates the coax with, its "Rated Power AES": pink noise, equal power per
octave from 20 Hz to 20 kHz, with a 6 dB crest factor, at the amplifier; watts on the 4 ohm nominal. How the stocked
crossover shares that power out sets the most the parts allow (the owner: "for the power rating you need to consider the
distribution of wattage as per the power limits imposed by crossover"): each driver's voltage and each resistor's heat
against its own rating, and the radiators' peak travel against their published mechanical limit (SB's Xmech, 11 mm each way).
The first one reached is Rt's 20 W, at 448 W (42.3 V): the parts allow 440 W, 3.67 times the rating. At 120 W (21.9 V rms):

| Part | Takes | Its rating |
|---|---|---|
| Radiators, peak travel | 5.33 mm | usable 8.8 mm (80 % of Xmech); Xmech 11 mm (mechanical) |
| Woofer | 10.8 V (29.1 W on 4 ohm), 6.7 mm peak | 150 W on 4 ohm (24.5 V), Xmax 12 mm |
| Coax mid | 6.59 V | its share of SICA's 120 W: 23.7 V |
| Coax tweeter | 4.29 V | its share: 14.6 V |
| The coax as a whole | 9.6 W on its 6.45 ohm Zmin | 120 W (AES) |
| Rw (in series with the woofer) | 11.1 W | 50 W |
| Rm (mid) | 4.9 W | 20 W |
| Rt (tweeter) | 5.4 W | 20 W |
| L1, peak current | 5.44 A | 9.92 A peak (no saturation, scaled) |

Above it the limits come in this order (watts of pink noise into 4 ohm): Rt at 448 W, Rm at 489 W, the radiators'
Xmech at 511 W, Rw at 540 W, the woofer's 150 W at 619 W, the tweeter's share at 1384 W, the mid's at 1551 W. Travel shows first as
distortion: with the noise reaching down to 20 Hz the radiators pass their usable 8.8 mm from 327 W and the woofer its Xmax
from 380 W. SB publishes no mechanical limit for the woofer. The owner's amplifier clips such a signal at 212.5 W, before any
of these.

Assumed, and what moves it:
- SICA states no band for its test; 20 Hz to 20 kHz is taken. With the noise from 30 Hz the radiators move far less and
  the resistors take more: Rt is first at 421 W, then Rm at 461 W.
- Peaks are taken as twice the rms. After the box's and the coil branches' filtering they are likely higher, so the travel
  figures and the coil's peak margin are probably optimistic (reasoned, not measured).
- The watts are stated on the 4 ohm nominal (V^2 / 4 ohm, as IEC 60268-5 does). The real power drawn at the rating is 45 W.
- Each resistor's rating is its catalogue watts (Rw's only on its heat sink).

## 4a. The coax: SICA 5.5 C 1.5 CP

![coax](../analysis/charts/16_coax_mid.png)

The owner chose the 5.5 on 2026-12-19: the 220 Hz crossover is easy for it, its upper range is even, and it sat
deep in the head's waveguide of that time. The Q head (2026-12-24) has no waveguide: the coax sits in a flat ring that
starts at the cone's line, and the front rolls back from r 90 (below, "In the head").

| | SICA 5.5 C 1.5 CP |
|---|---|
| Listening window, worst / rms | 1.89 / 0.79 dB (as fitted, the Q head simulated) |
| Mid to tweeter crossing | once, 3.1 kHz |
| Mid's cone travel at 95 dB | 0.89 mm peak, at 114 Hz (chart 16, left) |
| A third of Xmax reached at | 98.5 dB at 1 m |
| 30 degrees off axis, 1 / 2 / 3 / 5 kHz | -1.2 / -2.3 / -3.2 / -2.2 dB |
| 50 degrees off axis, 1 / 2 / 3 / 5 kHz | -3.4 / -5.9 / -7.6 / -6.5 dB |
| 60 degrees off axis, 1 / 2 / 3 / 5 kHz | -4.8 / -7.6 / -9.6 / -9.1 dB |

- **The crossover at 220 Hz:** easy. Its cone moves under a quarter of its rated travel at 95 dB. SICA rates travel
  at 10 % distortion, so a third of it is taken as the clean limit.
- **The upper range:** SICA's own curves show the mid flat and rolling off smoothly above 2.5 kHz, so it crosses the
  tweeter once.
- **Off axis (since 2026-12-24):** the mid and the tweeter each take SICA's polar plots (sheet page 2, read as vectors
  into `analysis/sica_z002810/polar.json`), as level only. They replace the earlier estimate, a BEM of the head made
  for a larger coax and scaled down, which had no source on SICA's side. The cost: the printed head's own effect on the
  sound was no longer in the model, until the Q head's simulation went in at the refit of 2026-12-25 (next bullet). That estimate had put about +2.5 dB on the mid at 500 Hz-1 kHz and a widening near
  2 kHz. Only a measurement of the built head settles it.
- **The Q head, simulated (2026-12-25):** the head as built, standing on the box with its corner cuts, by the
  boundary-element method (`analysis/head_bem.py`, cases head, head_box and head_box_mh: about 70 minutes), scored by
  `analysis/smoothness.py` against the bar of the 2026-12-24 study that chose Q (its Q with the 180 mm tips and the
  printable backs, on the box as built; spec `docs/superpowers/specs/2026-12-24-q-head-design.md`, section 9). The
  score adds up the bumps the head leaves in the listening window, in the directivity and in the off-axis curves once
  each smooth trend is taken out (weighted RMS in dB, 450 Hz-4.5 kHz, 1-4 kHz counted twice; lower is smoother; SICA's
  own box scores 0.49 sideways). **Passed** (`analysis/head_bem/q_check.json`):

  | | Built head | Bar | Allowed |
  |---|---|---|---|
  | Side | 1.03 | 1.10 | within 0.2 |
  | Up | 1.03 | 1.03 | within 0.2 |
  | Down | 1.41 | 1.52 | within 0.2 |
  | Woofer's box step, largest departure from the study's | 0.43 dB | | within 0.5 dB |

  Against SICA's test box, the head on the box changes the 0-30 degree window by -0.5 to +0.9 dB sideways (-1.2 to
  +1.1 dB downwards) from 450 Hz to 4.5 kHz (the flower, on the box, had lifted the mid by 2-4 dB at 450-1350 Hz;
  study of 2026-12-24); its directivity to the side (the window against the front half) rises from 2.0 dB at 450 Hz to
  4.9 dB at 3 kHz.
  `analysis/head_gain.py` turns the results into the gains the model takes (`analysis/head_gain.json`, chart 20), and
  `analysis/system.py` takes them (`USE_HEAD = True`) since the crossover refit of 2026-12-25.
- **In the head:** the coax's flange front is fixed in the head, and the Q head's flat ring starts at the cone's line,
  3.07 mm in front of the flange. Read off SICA's drawing and the product photo (2026-12-24): the cone to radius
  42.5-43 mm, the surround to 57.5, the clamping ring to 63.5, the frame to 74. Where the cone's line lies depends on
  its exit angle, which SICA does not publish (the owner's estimate: 23 degrees); the real cone's angle is measured
  before printing (the seat test print). The box front stands 1 mm behind the flat ring, so the woofer's acoustic
  centre is 31.4 mm behind the coax's (the SB23MFCL45-4, flush; 1.55 mm with the ceramic woofer), and the woofer sits
  232 mm under the coax (287 mm with the flower, whose lower petals it had to clear). The fit and the charts take both
  since the refit of 2026-12-25.

## 5. Directivity

![directivity](../analysis/charts/14_directivity.png)

- **Off axis** (chart 13, right; SICA's polar plots times the Q head's simulated effect sideways): the curves fall
  with angle. At 30 degrees the level drops 1.0 dB at 500 Hz, 1.2 dB at 1 kHz, 3.2 dB at 3 kHz and 2.8 dB at 10 kHz;
  at 60 degrees 3.2, 4.8, 9.6 and 12.2 dB.
- **Directivity index** (on axis against the 0-60 degree average): 0.9 dB at 300 Hz, 1.8 dB at 500 Hz, 2.5 dB
  at 1 kHz, 4.9 dB at 3 kHz, 4.1 dB at 5 kHz, 5.4 dB at 8 kHz, with dips near 1 and 4 kHz. The two dips are the head's, as simulated
  (with SICA's plots alone it rose smoothly: 2.8 dB at 1 kHz, 4.4 at 3 kHz); a measurement of the built head confirms
  them or not.
- **Up and down at the woofer-to-coax crossover** (150-350 Hz; chart 14, left), the woofer 232 mm below the coax and the
  head and box simulated up and down: above the axis the response changes by 0.9 dB at +15 degrees and 2.3 dB at
  +30; below it by 0.6 dB at -15 and at -30. Most of what is left above the axis is the box and head's own step there, not the spacing.
  A seated listener at 3 m is within a few degrees of the coax axis, where it changes by under 0.5 dB.

## 6. What the model leaves out

- **Woofer baffle step:** since the refit of 2026-12-25 the boundary-element run of the box with the Q head on it
  (`analysis/head_gain.json`, `woofer_box`; section 4a), at each angle, in place of the one-pole estimate (f = 115 /
  width, Linkwitz and Olson's rule of thumb). Computed to 1.35 kHz and held above, where the woofer is 40 dB down.
- **Head:** in the fit since the refit of 2026-12-25: the mid and the tweeter off axis are SICA's polar plots, measured
  in SICA's test baffle, times what the Q head adds, simulated (section 4a). Above 8 kHz the head's part fades to 0 dB
  by 10 kHz (`system.head_gain`: the driver beams there and the edge gets little sound). The measurement of the built
  head confirms it.
- **Coax curves:** SICA's measured files since 2026-12-23. They agree with the curves traced off the sheet within
  0.2 dB rms, so the sheet's own contradictions stand. On both sheets the crossover page and the driver page disagree
  on the tweeter: SICA's own network on the driver curves is 3-8 dB louder at 1.5-3 kHz than SICA's measured result.
  The 5.5's two pages also disagree on the mid at 400-700 Hz: the driver page has it about 4 dB louder there than the
  crossover page allows; from 1 to 3 kHz they agree within 2.2 dB. So the mid's level against the woofer and the
  tweeter from 300 Hz to 1 kHz is uncertain by up to 4 dB. All are known failing tests in
  `analysis/tests/test_xover.py` (run on the traced files, from the same sheet as SICA's crossover measurement); only
  a measurement settles them.
- **Phase:** SICA's files carry no phase; the model uses minimum phase. Where SB gives both, its measured phase is the
  minimum phase plus a straight delay, within 0.6 degrees rms from 100 Hz to 5 kHz (`analysis/tests/test_measured.py`).
- **Coax offset:** the tweeter's timing against the mid is unknown: SICA's files carry no phase, and the model takes
  each driver as minimum phase with no delay between them (42 degrees apart at 3 kHz as fitted, 39 with the stocked
  parts). It matters at the 3.2 kHz crossing. With the stocked parts (scratch checks of 2026-12-27), the deepest dip it
  opens in the listening window:

  | Tweeter against the model | 100 us early | 76 us early | 50 us early | 40 us late | 60 us late | 65 us late |
  |---|---|---|---|---|---|---|
  | Deepest dip | 8.1 dB at 4.9 kHz | 4.2 dB at 5.0 kHz | 2.2 dB at 6.7 kHz | 5.5 dB at 4.0 kHz | 11.5 dB at 4.0 kHz | 14.1 dB at 4.0 kHz |

  **Every fit since the head went into the model is more sensitive to this than the ones before:** on the 2026-12-24 parts, 40, 60 and 65 us late gave
  3.0, 5.8 and 6.8 dB. They fit the head's simulated response more closely by sitting nearer a cancellation between the mid and the tweeter.
  - **SICA's own crossover holds no delay.** Its network (data sheet page 3, ZC02810, crossing at 2.8 kHz) is a plain
    two-way: the mid at 12 dB/oct (1.5 mH in series; 4.7 uF with 3.3 ohm across the driver), the tweeter at 18 dB/oct
    (5.6 ohm and 1.5 uF in series, 0.36 mH across, 4.7 uF in series), both drawn with normal polarity, and no all-pass
    or other delay section. Its unequal slopes may make up for an offset (different filter orders shift the two
    drivers' phase differently near the crossing), but the sheet does not say so.
  - **SICA's measurement does not settle it.** SICA's network on SICA's driver curves, against SICA's measured sum
    (`analysis/xover.py`, `sica_check`, 600 Hz-12 kHz), with the tweeter wired as SICA draws it: rms error 1.91, 1.90,
    2.08, 2.12, 1.87 and 1.76 dB with the tweeter 100, 76 and 50 us early, on time, 50 and 100 us late. The error hardly
    changes. The best match of all, 76 us early (1.74 dB), needs the tweeter wired reversed, against SICA's schematic;
    this note gave it without that condition until 2026-12-25. SICA's sheet also contradicts itself by 3-8 dB on the
    tweeter (below), more than the timing changes.
  - **The construction points to an early tweeter (reasoned, not measured).** The tweeter sits in the throat of the
    mid's cone, and the mid's voice coil is 43 mm behind the flange front (`analysis/driver_depths.json`), so the
    tweeter's coil is very likely ahead of the mid's, perhaps by 20-30 mm (60-90 us). SICA does not dimension how deep
    the tweeter sits. On that reading the late cases in the table are the unlikely side.
  - Nothing is bought before the measurement with a timing reference (`docs/measuring.md`), which sets the real timing.
    If it leaves the timing uncertain, the refit after it makes the crossover safe on the early side first, trading
    some flatness.
- **The bubble and the timing:** the model reads both from the head's build files: 5.99 L of net air and, since the Q
  head, the woofer 31.4 mm behind the coax (`head/layout.py`; the SB23MFCL45-4, flush). Both rest on the 5.5's cone exit angle, estimated at 23 degrees until the real driver is measured
  (section 4a).
- **Woofer curve:** SB publishes no measured files for the SB23MFCL45-4, so its response and impedance are read off the data
  sheet's chart. The response ripples by about +-2 dB below 500 Hz where the impedance is smooth (as the ceramic's files do): the ripple is the measurement's (the room, or SB's own joint
  of near and far measurements), not the driver's. So the model takes the T/S model below 400 Hz and SB's measurement
  above 700 Hz, joined in between (as VituixCAD's merger does). There SB's test baffle acts as an infinite one; below
  about 300 Hz it no longer does, which is why SB's measured bass sits low.
- **Woofer level (changed 2026-12-27):** the T/S model with the sheet's plain inductance is moved to meet SB's response at
  400-700 Hz. Until then it took the coil fitted to the impedance, which loses too much at 500 Hz (5 dB for the MFCL where
  SB's curve falls about 2) and put the bass too high: the ceramic woofer's figures before this date are about 1.5 dB high.
  The fitted coil still sets the load the crossover sees. The plan's and the aluminium woofer's power-limited levels here
  (sections 2 and 7) are still on that older basis; their travel figures do not depend on it.
- **The mid's travel:** from SICA's T/S values, while its level is SICA's measurement. The two differ by -2.3 to
  +2.4 dB from 150 Hz to 1 kHz (mostly SICA's test baffle below 300 Hz), with no single offset, so the mid's travel and
  its travel limit are uncertain by about 2 dB.
- **The coax's power split:** SICA's 120 W (AES) is for the whole coax (the owner, 2026-12-26), and SICA states
  neither the test's band nor the split between the mid and the tweeter. The model's split (section 4, Loudness)
  takes pink noise from 20 Hz to 20 kHz through SICA's minimum 3 kHz filter, 2nd order. The band moves it: from
  100 Hz up the tweeter would get 16.6 V rms (0.358 of the power) and the mid 22.3 V; up to 10 kHz only, the tweeter
  12.3 V (0.194) and the mid 25.0 V. Nothing in SICA's sheet settles it. Neither share is reached within the 60 W
  test-tone ceiling, nor under pink noise below 1384 W, well above the speaker's 120 W rating.
- **SB's measured unit of the ceramic woofer was new** (kept for the comparison): its impedance file shows Fs 33.6 Hz and Qes 0.60 (the sheet's broken-in values:
  23 Hz and 0.35), and 0.35 ohm more resistance, most likely the test leads. The model keeps the sheet's T/S values
  and takes only the voice coil's behaviour from the file (`analysis/sb23cacs45_4/SOURCES.md`).
- **Volume:** the box volume and the displacement of the parts are estimates (section 3).

## 7. Options

| | Woofer | Radiators | Bass -3 dB | Max at 30 Hz | Level at 2.83 V | Note |
|---|---|---|---|---|---|---|
| **A (chosen; the woofer since 2026-12-27)** | SB23MFCL45-4 | 2x SB20PFCR-00 + 35 g, sides | 30 Hz | 99.6 dB | 82.0 dB | radiators cost about EUR 60 a speaker |
| A until 2026-12-27 | SB23CACS45-4 (or SB23NBACS45-4) | same | 32 Hz | 99.6 dB | 85.3 dB | half the linear travel |
| B | SB23MFCL45-4 | 2x Dayton RSS210-PR + 40 g, sides | 26 Hz (box alone) | 105.0 dB | about 82 dB | +5 dB at 30 Hz, about EUR 140 more a speaker |
| C | SB23NRXS45-4 (plan) | 2x SB20PFCR-00 + 10 g | 36.3 Hz | 96.3 dB | 88.1 dB | cone at 82 % of its linear range at 30 Hz at 95 dB |

Levels with the SICA 5.5 coax. Max at 30 Hz: the woofer alone (section 2). Level at 2.83 V: A with the stocked crossover (2026-12-27); B the same
woofer and crossover (its radiators change only the deep bass); C as of 2026-12-19. **Why A:** it meets the owner's three criteria. Its
deep bass distorts least: 18 % of the linear travel at 30 Hz for 95 dB, against 33 % for the ceramic woofer and 82 % for
the plan's. Its response stays within 1.9 dB (0.78 dB rms, the head's simulated dip near 1 kHz included). Its directivity
equals the others'. B only buys
headroom at 30 Hz, at full power.

## 8. Found along the way

- **Owner's simulator:** `loudspeaker-sim` labels its woofer excursion "peak", but the value is rms, which is
  1.41 times smaller (`analysis/tests/test_bass_pr.py`). Worth fixing there.
- **SICA's data:** the crossover page (27/06/2023) and the driver page (14/12/23) of SICA's sheet disagree on the
  tweeter, and on the mid at 400-700 Hz too (section 6). The sheet and its drawing give 6 holes 4.2 mm on a 138 mm
  circle and a 113 mm cut-out; the product page says 6 holes 5 mm on 139 mm. The sheet is used (owner, 2026-12-24); the
  seat test print checks the real driver before the head is printed.
- **sculta** (github wrong-nebula/sculta, GPL-3.0, a headless mesh modeller with watertight checks) could replace
  Blender for building the head. It isn't installed, and installing it needs the owner's approval. It has no
  acoustics.
- **Three faults in my own fits, now fixed and covered by tests** (`analysis/tests/test_system.py`):
  - The fit had no polarity setting, so the woofer and mid cancelled at 150-300 Hz.
  - Its flat target included the woofer's treble roll-off, which pulled the treble down 10-15 dB.
  - (2026-12-23, the owner's mismatch) The woofer's low-pass coil resonated with the cone's moving mass, and the free
    level hid it (section 4): `test_the_bass_follows_the_woofer`, and the tests beside it.
- **Three faults in my first refit, found by an independent review (2026-12-23) and fixed:** the bass target carried
  the voice coil's loss (`test_bass_shape_leaves_out_the_voice_coil`); the cone's travel and the travel limits carried
  the level correction (sections 1, 2 and 4); and "no part reaches its limit" above 150 Hz overlooked the tweeter,
  which was not modelled then. (Since 2026-12-26 it is limited: its share of SICA's 120 W, section 4.)
- **SB's files** (2026-12-23): the measured unit was new, and its response ripples below 500 Hz where its impedance
  does not (section 6).

## Files

- `analysis/bass_pr.py`, `analysis/bass_options.py` (+ `.json`): the box and radiator study.
- `analysis/xover.py`: the ladder-network solver, and the SICA driver files (measured where SICA sent them).
- `analysis/sica_trace.py`: SICA's curves and polar plots read from the data sheet's vector paths
  (`analysis/sica_z002810/`).
- `analysis/sica_measured.py`: SICA's measured workbooks (the 5.5) written as driver files.
- `analysis/phase_tools.py`: minimum phase and the lumped impedance fit, shared by the two above.
- `analysis/sb23cacs45_4/`: SB's measured files for the owner's woofer.
- `analysis/system.py`: the three drivers, the networks and the fit.
- `analysis/sound_design.py` (+ `.json`): everything in this note.
- `analysis/parts_round.py` (+ `parts_catalogue.json`, `parts_bom.json`): the rounding to stocked parts, their
  tolerance spread, stresses and price. The catalogue is quint-store's crossover range (prices of 2026-12-24, VAT
  included), with sizes and coil resistances from the Jantzen lists linked from its pages.
- `box/`: the MDF box (`box_layout.py`, drawings, `build_box.py` for the whole-speaker model) and the printed
  crossover board (`board_layout.py`, `build_board.py`, `board_wiring.py`).
- `analysis/head_bem.py` (+ `head_bem/head_bem.json`): the head and the box by the boundary-element method;
  `analysis/smoothness.py` (+ `head_bem/q_bar.json`, `head_bem/q_check.json`): the smoothness score and the check of the
  built head against the study's bar; `analysis/head_gain.py` (+ `head_gain.json`): the gains for the crossover model.
- Charts: `analysis/charts/11_bass.png`, `12_travel.png`, `13_response.png`, `14_directivity.png`,
  `15_impedance.png`, `16_coax_mid.png`, `17_max_level.png`, `18_crossover.png`, `19_stocked_parts.png` (the fit
  of 2026-12-27), `20_head_gain.png` (the Q head, 2026-12-25), `21_circuit_to_build.png` (the circuit with the stocked parts).
- Tests: `python -m pytest analysis/tests` (73 pass; 2 known SICA mismatches marked as expected to fail).

Prior art checked:
- the owner's `loudspeaker-sim`: Small's radiator model, used as a cross-check;
- TL v2's `sica_trace.py`, forked to read SICA's sheet, its polar page included;
- VituixCAD, XSim and WinISD: the owner does not want to run VituixCAD (2026-12-24), so the refit after measuring is
  done in this project's own model;
- (2026-12-24) quint-store's crossover range and Jantzen's part lists, for the stocked parts and their sizes;
- Small 1974 (radiator box) and Thiele 1961 (vented limit), as the model;
- the VituixCAD-style optimiser, built with scipy `least_squares`;
- (2026-12-23) minimum phase by the cepstrum, as VituixCAD and REW compute it; VituixCAD's merger, for joining the
  woofer's T/S model to SB's measurement; impedance compensation (a series R-L-C across the woofer), as in Dickason's
  *Loudspeaker Design Cookbook*; openpyxl, to read SICA's workbooks; schemdraw, the usual library for drawing a
  circuit, is not installed, so chart 18 draws it with matplotlib;
- (2026-12-24/25) the head simulation: bempp-cl (TL v2's validated script) with gmsh's STL remeshing, against ABEC /
  AKABAK (no free scripting) and the flat-baffle tools; the smoothness score is the 2026-12-24 study's scorer, ported
  (CTA-2034-A's listening window and directivity, Toole and Olive on smoothness); no outside smoothness metric fits the
  owner's weighting of 1-4 kHz.

bempp-cl and gmsh, for the head simulation, run in their own git-ignored environment (`.venv-bem`). PySpice, lcapy and
scikit-rf are not on this machine. The ladder solver is about 60 lines of numpy, checked against closed forms.
