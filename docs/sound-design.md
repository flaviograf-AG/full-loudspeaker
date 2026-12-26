# Sound design: woofer, radiators, box and crossover

2026-12-18, revised 2026-12-19 for the new coax, 2026-12-23 with the makers' measured files and a fix to the
woofer's filter, 2026-12-24: SICA's polar plots for the off-axis response, 14 stocked parts from one shop, the
mid-tweeter crossing held at SICA's 3 kHz minimum; 2026-12-25: the Q head's simulation (section 4a) and the
crossover refitted with it; and 2026-12-26: SICA's 120 W for the whole coax, shared by its mid and tweeter, the
ceiling for test tones and sweeps (a 60 W sine into 4 ohm), and the speaker's power rating, the owner's 120 W of pink
noise, checked against how the crossover shares the power out (section 4, Loudness and Power rating). Predicted from published data, before
anything is built.

> **The speaker is rated 120 W into 4 ohm** (the owner's decision, 2026-12-26: "decided: max rated watts: 120"):
> pink noise from 20 Hz to 20 kHz with a 6 dB crest factor, the way SICA rates the coax. Shared out by the crossover
> (the owner: "for the power rating you need to consider the distribution of wattage as per the power limits imposed
> by crossover"; section 4, Power rating), the parts allow up to 210 W: the first limit is the radiators' mechanical
> travel, SB's Xmech of ±11 mm, reached at 218 W; the woofer's own 60 W comes at 246 W. At 120 W every crossover part
> is inside its rating, and the radiators inside their usable travel. **Test tones and sweeps stay under 15.5 V
> rms at the amplifier, a 60 W sine into 4 ohm** (the owner's earlier choice that day: "I don't listen loud, so we
> can indicate a power limit of our choosing"): a steady sine puts all its power into one frequency, and above 60 W
> the tweeter's resistor is the nearest part to its rating (17.0 of its 20 W at 60 W, 19.9 W at 70 W, past it from
> 70.5 W). In the deep bass travel comes first: the woofer passes its Xmax from about 45 W of noise reaching down to
> 20 Hz (about 110 W from 30 Hz), distortion rather than heat; at 120 W it swings about 10.5 mm, 1.6 times its Xmax,
> and SB publishes no mechanical limit for it. The owner's amplifier clips a 6 dB-crest signal at 212.5 W.

> **Refitted to the Q head (2026-12-25).** The crossover, `analysis/sound_design.json` and its charts (13-19) now take
> the woofer 232 mm under the coax and 1.55 mm behind it (287 and 2.8 with the flower head), and the Q head's and the
> box's simulated effect at each angle, sideways, up and down (section 4a). Four stocked parts changed: L1 5.6 -> 6.8 mH,
> C2 82 -> 56 uF, L2 4.7 -> 6.8 mH, C3 5.1 -> 3.9 uF. The figures below are the refit's; the 2026-12-24 fit's are given
> where a comparison helps. The woofer's move on its own changes little straight ahead (6 mm less path at the seat:
> about 1.4 degrees at 220 Hz); it shows up and down (section 5).

**Owner's choices:** option A (2026-12-18, section 7). The box size follows from it (section 3), and the head is
built to that box. **The coax is the SICA 5.5 C 1.5 CP (Z002810)** (2026-12-19; section 4a). **The woofer in the
model is the SB23CACS45-4** (ceramic cone), the one whose measured files the owner sent (2026-12-23). **The woofer's
compensation network** is the owner's choice of 2026-12-23 (section 4). **One stocked part per position, from
quint-store** is the owner's choice of 2026-12-24 (option A, section 4).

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
(`analysis/sb23cacs45_4/`). Each folder's `SOURCES.md` gives the source, date and checksums. They replace the traced
curves in the model. SICA's agree with the traced ones within 0.2 dB rms.

## In short

> **Fixed (2026-12-23):** "the woofer's response curves do not match the whole speaker's" (owner, 2026-12-19). The
> woofer's low-pass coil resonated with the cone's moving mass and lifted the woofer 2.5 dB near 80 Hz; the fit hid
> that by raising the speaker's level 2.2 dB, which left the deep bass 2.4 dB short at 40 Hz. A resistor, coil and
> capacitor across the woofer (the owner's choice) remove it: the speaker's bass now follows the box's own roll-off
> within 0.40 dB from 30 to 300 Hz (section 4; 2026-12-25).

- **Woofer:** SB23CACS45-4 (ceramic cone), modelled from SB's measured files. The aluminium SB23NBACS45-4 has the same
  bass shape; it would need its own files and fit. Either one goes deeper than the plan's SB23NRXS45-4 in the same
  50 L box. It also distorts much less at 30 Hz and gives a flatter bass. The cost is 2 dB of sensitivity, which the
  owner does not need.
- **Radiators:** two round SB20PFCR-00, one on each side panel, facing each other, each with 35 g added. The plan's
  oval SB15SFCR-00 come out 4 Hz worse with this woofer and 6 Hz worse with the plan's.
- **Bass:** 3 dB down at 32 Hz, 6 dB down at 28 Hz (the plan: 43 and 35 Hz).
- **Coax:** SICA 5.5 C 1.5 CP. Its mid crosses cleanly to the tweeter, once, and its cone reaches a third of its rated
  travel at 101 dB at 1 m. Off axis the model takes SICA's own polar plots. The Q head's effect on them is simulated,
  passed the smoothness check against the study that chose Q, and is in the crossover model since the refit of
  2026-12-25 (section 4a).
- **Crossover:** 14 parts, crossing at 219 Hz and 3.1 kHz (SICA's minimum for the tweeter is 3 kHz). The listening
  window stays within 2.2 dB of its level from 60 Hz to 15 kHz (0.77 dB rms; the largest step is the head's own dip
  near 1 kHz, which no crossover part can fill), and the bass follows the box's own roll-off from 30 Hz. The speaker
  plays 84.7 dB at 2.83 V; its load dips to 3.0 ohm at 27 Hz, so it needs an amplifier rated into 2 ohm (the owner's
  decision of 2026-12-24). (2026-12-24, the head not modelled: within 1.8 dB, 0.67 dB rms, 84.8 dB, 2.97 ohm.)
- **Power rating:** 120 W into 4 ohm (the owner's decision), pink noise from 20 Hz to 20 kHz with a 6 dB crest
  factor, as SICA rates the coax. The crossover shares it out; the parts allow up to 210 W (the radiators' mechanical
  limit comes first, at 218 W; the woofer's own 60 W at 246 W), so at 120 W every part is inside its rating, with a
  margin of 1.75 (section 4, Power rating).
- **Loudness:** the loudest sine. Below about 60 Hz travel sets the limit first: 95 dB at 40 Hz (1 m, sine, free
  field; against a wall about 6 dB more in the deep bass). From about 60 Hz the ceiling for test tones and sweeps does
  (a 60 W sine into 4 ohm, 15.5 V at the amplifier): 97-102 dB up to 20 kHz (chart 17; 99.4 dB at 80 Hz;
  98.0-102.2 dB from 300 Hz to 16 kHz with the stocked parts, `test_the_rating_leaves_margin`). At that ceiling every
  crossover part is inside its rating, with margin (`analysis/parts_bom.json`).
- **Stocked parts (refit of 2026-12-25, prices of 2026-12-24):** the fitted values were rounded to parts quint-store
  stocks, one part per position, one at a time with the rest refitted; between parts that fit about equally well
  (within 2 % of the best fit's cost), the cheaper one wins (`analysis/parts_round.py`, chart 19). 14 parts, EUR 171.91
  a speaker at quint-store's prices (the 50 W resistor from RS: quint-store's largest is 20 W; EUR 179.88 before the
  refit). The response goes from 0.77 to 0.84 dB rms (largest step 2.15 dB against 2.19 as fitted); the level rises
  0.63 dB, still under the woofer's own; the load's lowest point rises from 3.00 to 3.07 ohm. With every part anywhere
  inside its tolerance (300 draws), the worst step is 2.4 dB. The parts list is `analysis/parts_bom.json`, and section 2 of `docs/box-build.md` repeats it with the
  board.
- **What stays open:** these values come from the makers' data and models. The owner's plan (2026-12-24) is to
  measure the built speaker first, refit in this project's own model and only then buy the crossover parts
  (`docs/measuring.md`).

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
  | SB23NRXS45-4, box tuned to 34.6 Hz | 540 | 105 | 26 | 34 | 37 | 29 |
  | SB23NBACS45-4 / CACS45-4, box tuned to 29.6 Hz | 185 | 36 | 49 | 52 | 44 | 32 |

  At 30 Hz the plan's woofer is past its linear range, while the other two use 36 % of it. Between 35 and 50 Hz the
  plan's woofer moves less, but all three stay well inside the linear range there. So the aluminium and ceramic
  woofers distort less in the deep bass. The plan's woofer has about 3.7 dB more headroom at 40 Hz before it reaches
  its limit (104.3 against 100.6 dB).

  Corrected 2026-12-23 (independent review): below the crossover the travel for a given loudness is set by the cone's
  area, the box and the radiators alone, not by the motor or any correction of the level, so the aluminium and ceramic
  woofers need exactly the same. The table of 2026-12-18 had scaled each woofer's travel by its sheet's level
  correction (13-14 % too high), and a first refit claimed the ceramic needed less: neither was true.
- **Above the crossover** the cone material matters: the aluminium and ceramic cones ring strongly at 4-8.5 kHz. With
  SB's measured curve, ringing peaks included (98 dB at 4 kHz, 100 dB at 8.7 kHz), the crossover holds the ceramic
  woofer 43 dB below the total at 4 kHz and 56 dB below at 8.7 kHz, so the cone material does not decide anything in
  this speaker.

**Suited to a passive radiator box.** A radiator box wants a low resonance and a low Qts. In the fixed 50 L, the
lower resonance (23 against 27 Hz) and the heavier cone of the aluminium and ceramic woofers allow a flat tuning
5 Hz deeper (29.6 against 34.6 Hz). The plan's woofer would need a bigger box for the same depth.

**Flatness and directivity.** On 2026-12-19 all three fitted the crossover equally well: 0.87-0.88 dB rms in the
listening window for the aluminium and ceramic woofers, 0.98 dB for the plan's (with the SICA 5.5). Since 2026-12-23
only the ceramic is fitted (0.77 dB rms since the refit of 2026-12-25, with the head in the model; 0.67 on
2026-12-24). Directivity is set by the coax, the head and the
woofer-to-coax spacing, which are the same for all three. The woofer plays only below 220 Hz, where an 8" cone
radiates evenly in all directions.

**Aluminium or ceramic:** the data shows no difference that matters here. The model uses the ceramic, whose
measured files the owner sent.

## 2. Radiators

Eleven radiator types with complete maker data (`datasheets/passive_radiators.json`), two in the 50 L box each.
The added mass is the one giving the deepest bass without a hump (no rise of more than 0.5 dB). Chart 11.

| Woofer + 2 radiators | Added each | Tuning | -3 / -6 / -10 dB | Max at 30 / 40 Hz (1 m, half space) |
|---|---|---|---|---|
| plan: SB23NRXS45-4 + oval SB15SFCR-00 | 0 g | 34.3 Hz | 42.5 / 35.3 / 31.1 Hz | 92.5 / 102.0 dB |
| SB23NRXS45-4 + SB20PFCR-00 | 5 g | 34.6 Hz | 36.5 / 32.6 / 29.7 Hz | 94.6 / 104.3 dB |
| **SB23NBACS45-4 or CACS45-4 + SB20PFCR-00** | **35 g** | **29.6 Hz** | **31.8 / 28.3 / 25.4 Hz** | **99.7 / 100.6 dB** |
| SB23NBACS45-4 or CACS45-4 + Dayton RSS210-PR | 15 g | 29.2 Hz | 31.3 / 27.8 / 25.4 Hz | 102.8 / 100.0 dB |

Maximum levels: the woofer alone, sine, the first limit reached (`analysis/sound_design.json`, `bass`). Travel limits
do not depend on the woofer's level (section 1), so the two woofers reach the same; only a power limit does: the
Dayton pair's 30 Hz figure is the woofer's rated 60 W, 102.8 dB on SB's measured level for the ceramic (101.0 dB for
the aluminium, on its sheet's level, section 6). The tuning and roll-off do not depend on the level either. (Corrected
2026-12-23: the figures before had the level correction added to the travel limits too.)

- **Why the oval SB15SFCR-00 loses:** its mechanical Q is low (2.7). Its cone is also already heavy as supplied, so
  it tunes below the flat point without any added mass.
- **SB20PFCR-00:** round, 218 mm frame, about EUR 30 each (soundimports.eu). The 35 g each is added to the cone. SB's sheet gives no maximum added mass: check with SB or the dealer before buying.
- **At full power near 30 Hz** the SB20PFCR-00 reaches its usable travel first, at 99.7 dB (I count 80 % of its
  11 mm mechanical limit as usable). Dayton's RSS210-PR (EUR 100 each, up to 300 g may be added) never limits there,
  and the woofer's rated 60 W does. That gains 3.1 dB at 30 Hz for EUR 140 more.
- **Placement:** one radiator per side panel, at the same height, facing each other. Their push on the box cancels,
  so the cabinet shakes less than with both on the rear. The owner allowed side-firing radiators. A rear mounting
  works acoustically too (they play below 60 Hz, where direction doesn't matter).

## 3. Box

50 L net, as in the plan. Designed in `box/box_layout.py` (2026-12-23); every cut, hole and step is in
[`docs/box-build.md`](box-build.md), the drawings in `box/drawings/`.

| | |
|---|---|
| Outside | W 260 x D 360 x H 774 mm (19 mm MDF, 22 mm baffle); on four printed feet on gel pads that reach 20 mm past the sides, leaning back 2° (front feet 10.3 mm taller), the box 26.17 mm up at the back, so that the tweeter's centre, 95 above the top, is 906 above the floor; its axis at about 1.01 m 3 m away |
| Inside | 222 x 319 x 736 mm = 52.12 L gross |
| Taken from the air | the two cross braces 1.61 L, the crossover board 0.24 L, the crossover parts 0.46 L, the corner blocks under the feet 0.55 L, the corner cuts and their backing blocks 0.12 L, the resistor's plate, cable guide, wires 0.14 L; the woofer and radiators give back 1.02 L, since the air in their cut-outs counts for the box and their bodies behind the panels take less: 50.02 L net (the itemised budget is in docs/box-build.md) |
| Woofer | centre 137 mm below the box top (637 above the bottom face), 232 mm under the coax's axis |
| Radiators | one per side, between the two braces, centres 433.5 mm below the top and 181.5 behind the front face |
| Braces | two, 19 mm, each with a cross: rails 35 mm and bars 25 mm on the centre lines round four windows, glued to all four walls, the upper one under the woofer's cut-out and T-nuts; lowest panel mode 426 Hz |
| Crossover | one printed board lying face up on the floor of the bottom compartment, on the corner blocks; the 50 W resistor on an aluminium plate on the baffle's inner face beside it |
| Terminals | two 4.5 mm holes, 100 mm above the bottom face, on the back |

The drivers' displacements behind the panels come from the makers' drawings and SB's 3D model;
`box/build_box.py` checks the braces, the board and the corner blocks in the ledger against solids in the 3D model. The box grew from 750 to 760 mm when the
corner blocks under the feet took 0.55 L, then to 771 when the walls went from 18 to 19 mm (owner, 2026-12-23), then to 774 when
the crossover moved to the floor and the braces got their crosses (owner, 2026-12-26; spec
`docs/superpowers/specs/2026-12-26-crossover-on-the-floor-design.md`): the crosses take 0.36 L, and at 771 the net air would
have been 49.80 L, only 0.10 L from the edge of the ±0.3 L allowed.

**The bass at 774 mm (checked 2026-12-26).** The bass model (`analysis/bass_pr.py`'s `simulate`, the drivers and the
radiators' 35 g as `analysis/bass_options.py` sets them) at the new net air, 50.02 L, against the 50.0 L the bass was
designed for: the woofer-alone impedance peaks come out at 18.887 and 45.439 Hz, with the dip between them at
29.545 Hz, against 18.887, 45.446 and 29.550 Hz at 50.0 L. They move by 0.000, -0.007 and -0.005 Hz, far inside the
0.5 Hz that would have called for a change. The radiators keep their 35 g, and the tuning check of the build guide
(section 13) stands.

**The head's BEM case was not re-run for it.** The boundary-element case of the head on the box
(`analysis/head_bem.py`, `head_bem/head_bem.json`) holds the 771 mm box. Of the outside, only the box's bottom edge
moved, 3 mm down: the woofer, the coax and the box's top are placed from the top and stay where they were, and the
feet and the floor are not in the model. That edge is 0.64 m under the woofer's centre and 0.87 m under the coax's
axis, where the mesh is coarsest (beyond 500 mm from the coax) because it hardly counts, and 3 mm is under a twentieth
of a wavelength even at the case's highest frequency, 4.5 kHz. The crossover's move to the floor is inside the box and
does not reach the outside sound field.

## 4. Crossover

![response](../analysis/charts/13_response.png)

Fitted like VituixCAD's optimiser: all parts at once. The listening window (0-30 degrees) should be flat from 30 Hz
to 16 kHz over the box's own bass roll-off (from the T/S model with the voice coil a plain resistance: the coil's own
loss above 100 Hz is for the crossover to make up, not part of the target). Woofer and mid each sit 6 dB down at 220 Hz (the owner's crossover),
and mid and tweeter at 3 kHz (SICA's lowest allowed point for its tweeter). Every polarity pairing was tried. The
overall level may sit up to 4 dB under the woofer's own level, never above it: the coax is padded down to the woofer.

**Why the woofer and the speaker did not match** (owner, 2026-12-19):
- **The cause:** the woofer's low-pass coil (5-6.6 mH) resonated with the woofer's moving mass. Seen from the
  amplifier, the cone's mass acts like a capacitor of Mms / Bl^2 = 734 uF; with the coil it tunes to 70-80 Hz. There
  the filter fed the woofer 2.5 dB more than the amplifier gave it, and below 50 Hz nothing extra. The fit was free to
  raise the speaker's level by up to 4 dB. It rose 2.2 dB to meet that bump, and left the deep bass 2.4 dB short at
  40 Hz (3 dB down at 44 Hz instead of 32 Hz).
- **The fix (owner's choice, 2026-12-23):** a resistor, a coil and a capacitor in series, across the woofer, tuned to
  54 Hz. This is impedance compensation (Dickason, *Loudspeaker Design Cookbook*): the low-pass coil then sees a load
  that stays resistive. From 30 to 150 Hz the woofer's filter now stays under 0 dB (chart 18). The
  speaker's level may no longer sit above the woofer's own.
- **Result:** the speaker's bass follows the box's own roll-off within -0.28 to +0.40 dB from 30 to 300 Hz (chart 13:
  the dashed lines are each driver alone). With the same parts but the network taken out, the lift comes back
  (+4.3 dB at 66 Hz) and the load dips to 2.5 ohm at 71 Hz.
- **What is left:** below the box's tuning the filter still lifts the woofer by 0.88 dB at 23 Hz (0.75 in the fit of
  2026-12-24; the owner kept the lift that day), where the cone
  unloads and moves most. Forbidding that in the fit was tried: it costs a worse bass from 30 to 300 Hz (-1.27 dB
  against -0.73), a load down to 2.74 ohm and a compensation capacitor three times the size (1760 uF), and gains no
  maximum output (the loudest sine before the cone's limit does not depend on the filter). So it is allowed.
- **Corrected (2026-12-23, independent review):** the first refit took the box's roll-off with the measured voice coil
  in it, which made the target flat from 40 Hz where the box is already 1 dB down; the level and several parts moved
  when that was fixed (84.5 to 85.5 dB; the woofer's coil 6.52 to 5.88 mH).

![crossover](../analysis/charts/18_crossover.png)

| Branch | Parts as fitted (SB23CACS45-4, SICA 5.5, the Q head simulated), 2026-12-25 |
|---|---|
| Woofer | series coil 7.6 mH (iron core), shunt capacitor 171 uF; across the woofer, in series: resistor 3.12 ohm (50 W), coil 17.5 mH (iron core), capacitor 607 uF |
| Mid, reversed polarity | series resistor 5.03 ohm, series capacitor 51 uF, shunt coil 8.23 mH, series coil 1.05 mH, shunt capacitor 4.33 uF |
| Tweeter, reversed polarity | series resistor 5.01 ohm, series capacitor 2.91 uF, shunt coil 0.10 mH (its floor, next bullets), series capacitor 20 uF |

- **Parts:** 14 (option A, the owner's choice of 2026-12-24). The fit drove the resistor that SICA puts in series with
  the mid's shunt capacitor to about 0.5 ohm, and taking it out changed nothing measurable (0.72 dB rms with it and
  without), so a plain capacitor does the job. The mid and tweeter network otherwise keeps SICA's own layout
  (ZC02810), with new values. The table gives the values as fitted; the stocked parts that replace them are in
  `analysis/parts_bom.json` and section 2 of `docs/box-build.md`.
- **Held at 3 kHz:** SICA gives 3.0 kHz as the tweeter's lowest crossover. The fit keeps the tweeter at least 0.5 dB
  under the mid below 3 kHz, and its targets cross at 3.15 kHz so that rounding to stocked parts (up to a fiftieth of
  an octave) cannot pull the crossing under 3 kHz. Result: 3129 Hz as fitted, 3044 Hz with the stocked parts.
- **The tweeter's shunt coil from 0.10 mH (2026-12-25, Claude's call at the refit):** with the head in the model the fit
  took it to 0.063 mH, a 3 ohm shunt at 8 kHz, for no gain (0.77 dB rms either way). With stocked parts that put 71 W
  of a 100 W sine into Rt (20 W) near 8 kHz instead of 28 W, and left the window less flat (largest step 2.33 dB
  against 2.15). From 0.10 mH the tweeter's network comes out as before the refit: 4.3 ohm, 2.7 uF, 0.12 mH, 18 uF.
- **The compensation network:** its resistor heats by 1.1 W at 2.83 V; by up to 22 W with the loudest sine within the
  test-tone ceiling (at 60 Hz); and by 33 W with a sine at 45 Hz at the woofer's rated 60 W (15.5 V, past the woofer's
  travel there). With the stocked parts, held to the test-tone ceiling (a 60 W sine into 4 ohm, 15.5 V) and the
  drivers' limits, 28 W at 62 Hz (33 W at 69 Hz at the amplifier's full 41.2 V, above the ceiling); pink noise at the
  speaker's 120 W rating, 9.2 W. Music heats it far less. So
  a 50 W resistor in an aluminium case, on a heat sink sized from its datasheet (such resistors reach their rating only
  on one), clear of the printed board (PLA and PETG soften from 60-80 degrees C).
  Its coil carries up to 2.9 A rms, at 62 Hz at the test-tone ceiling (next bullet). The 560 uF stocked part is one
  non-polar electrolytic rated 100 V; it sees at most 27 V, from a 100 W sine.
- **The two 20 W resistors (Rm, Rt):** quint-store's largest. Music puts under 1 W into each (10 W of pink noise:
  0.45 and 0.59 W; pink noise at the speaker's 120 W rating, 5.4 and 7.1 W). The ceiling for test tones and sweeps
  (a 60 W sine into 4 ohm, 15.5 V) keeps both inside their 20 W: a sine held to it and to the drivers' limits puts at
  most 9.2 W into Rm (near 560 Hz) and 17.0 W into Rt (near 10 kHz; `resistors` in `analysis/parts_bom.json`). Above
  the ceiling Rt is the first past its 20 W, from 70.5 W (19.9 W at 70 W): a
  100 W sine puts 28.4 W into Rt near 10 kHz, while Rm, at 15.3 W, is still inside; the drivers' limits alone, at the
  amplifier's full 41.2 V, would allow 63 W in Rm near 480 Hz and 70 W in Rt near 5.4 kHz, both over. So test tones
  stay under 15.5 V (the build guide).
- **The iron-core coils (checked 2026-12-24, again at the refit).** Jantzen gives no saturation figure for L1 (6.8 mH
  since the refit; 5.6 mH before) or Lz (15 mH), and
  no shop does. They are Jantzen H-core coils, 1.4 mm wire. MTG Designs measured the 1.0 mH 000-5117 of that series in
  series with 4 ohm up to 1200 W: 0.5 % distortion (the core's hysteresis, mostly the 3rd harmonic) at 12.3 A rms, and
  no saturation at 16.6 A rms. On one core the same flux comes at sqrt(1/L) of the current (MTG found 0.72-0.73 per
  doubling on steel-cored coils; theory 0.71), which gives 6.4 A rms for L1 and 4.3 A rms for Lz. The heaviest duty, a
  sine held to the first driver limit and to the test-tone ceiling, 15.5 V (`analysis/parts_round.py`, `iron_coils` in
  `parts_bom.json`): L1 4.15 A rms and Lz 2.91 A rms, both at 62 Hz; margins 1.53 and 1.47. Under pink noise at the
  speaker's 120 W rating the peaks (taken as twice the rms; probably higher after the coil branches' filtering, so
  these margins are probably optimistic) are 6.10 A in L1 and 3.35 A in Lz, against the same bounds as peaks, 9.00 and
  6.06 A (Power rating, below). Above the ceiling, at the
  amplifier's full 41.2 V: L1 5.38 A at 196 Hz, 1.18, and Lz 3.16 A at 69 Hz, 1.36 (with a 200 W amplifier: L1
  5.02 A at 137 Hz, 1.27; L1 at 5.6 mH before the refit: 5.21 A against 7.0, 1.35).
  **Not one core, though:** Jantzen's list gives each coil's iron, and the measured 1.0 mH has 0.252 kg (as every value
  up to 4.7 mH but 2.7), while L1 and Lz sit on a larger core with 0.325 kg. A wider core of the same steel carries
  more current before it saturates, about 1.2 times by its section, so the bounds above should be on the safe side.
  That is reasoned, not measured: nobody publishes a test of these two coils. Within the test-tone ceiling both stay
  under the 0.5 % distortion that MTG saw, scaled the same way (L1 4.15 A against 4.72 A, Lz 2.91 A against
  3.18 A); at the amplifier's full 41.2 V, above the ceiling, L1 would pass it (5.38 A) and Lz come just under it
  (3.16 A). Music stays far below. Assumed: the core material unchanged since MTG's test.
- **Big parts:** one part per position, the largest the 560 uF electrolytic (22 x 44 mm). Iron core is fine for the
  woofer's coils. The coax coils are air core, 0.7-1.0 mm wire.
- **Polarity:** the mid and the tweeter are both wired reversed. Then the woofer and the mid are 13 degrees apart at
  220 Hz (chart 18, right). Wired alike they cancel: the sum drops to 76.3 dB or less at 150-300 Hz, against
  84.4-84.9 dB when reversed.
- **Crossover points reached:** woofer to mid at 219 Hz; mid to tweeter once, at 3.1 kHz. On axis the mid and tweeter
  are 44 degrees apart at 3 kHz (34 before the refit; 50 with the stocked parts). How far apart they really are depends on the tweeter's timing against the mid, which
  SICA's files don't carry (section 6).
- **Load:** the impedance dips to 3.0 ohm at 27 Hz, just below the box's 29.6 Hz tuning (3.07 ohm with the stocked
  parts; chart 15). The owner's decision (2026-12-24): keep the 4 ohm woofer, use an amplifier rated into 2 ohm, and
  in the refit after measuring hold the compensation network to about 4 ohm. The owner's amplifier (named 2026-12-26),
  an Audiophonics LPA-S400ET with two Purifi 1ET400A modules, is rated 227 W into 8 ohm, 425 W into 4 ohm and 450 W
  into 2 ohm: 41.2 V rms, and 15 A rms at its 2 ohm rating, which holds that voltage down to 2.75 ohm. So its current
  does not bind: at full voltage it would give 13.7 A into the speaker's lowest 3.0 ohm (13.4 A into the stocked
  parts' 3.07), and within the test-tone ceiling the speaker draws at most 4.3 A (4.19 A with the stocked parts, at
  62 Hz). **Test tones and sweeps stay under 15.5 V, a 60 W sine into 4 ohm:** the amplifier could give 41.2 V, so
  its volume is what keeps a steady tone under the ceiling. At the LPA-S400ET's lowest gain setting (20 dB) a 2 V
  source at full scale gives about 20 V as a steady tone (100 W into 4 ohm), so for test tones the volume's top end
  sits about 2 dB over the ceiling: keep them below the top. Music, whose average is far below its peaks, stays well
  under. A signal of 6 dB crest factor the amplifier clips at 29.15 V rms (212.5 W into 4 ohm), well over the
  speaker's 120 W rating (Power rating, below).

Since 2026-12-23 only the owner's woofer is fitted. The part values are in `analysis/sound_design.json`.

**Loudness** (chart 17): each part's limit through the crossover, as the loudest sine before it is reached (1 m,
listening window, free field: full space in the deep bass, where the box's front is small against the wavelength, so
5.7 dB under the half-space figures of section 2 by the box's simulated step, 5.9 by the one-pole step used before
the refit; a speaker against a wall gets most of that back): the woofer's and radiators' travel and the woofer's rated 60 W (IEC, on its rated 4 ohm), the
mid's travel (SICA's Xmax, at 10 % distortion; uncertain by about 2 dB, section 6), the coax's rated power, and the
ceiling for test tones and sweeps.

- **The coax's 120 W is for the whole driver,** cone and tweeter together (the owner, 2026-12-26; SICA's sheet:
  "Rated Power AES 120 W", 2 h of pink noise, 6 dB crest factor, in free air, the power on the rated Zmin; continuous
  program 240 W). On the cone section's lowest impedance above resonance, 6.45 ohm, that is a test voltage of
  27.8 V rms. **SICA states neither the test's band nor how the power splits between the two sections, so the split
  here is the model's estimate:** pink noise from 20 Hz to 20 kHz, the tweeter behind SICA's minimum filter (a
  2nd-order high-pass at 3.0 kHz, SICA's "12 dB/oct or higher order", taken as Butterworth), the cone behind the
  matching low-pass. That gives the cone 72.5 % of the power, 23.7 V rms on its own terminals, and the tweeter 27.5 %,
  14.6 V rms on its own (`sound_design.coax_volts`). Until 2026-12-26 the model read the 120 W as the cone's alone
  (27.8 V: its limit is now 1.4 dB lower) and left the tweeter unlimited. The split rests on the assumed band
  (section 6). Within the test-tone ceiling neither share is reached: they bind only above it (chart 17, dotted).
  Under pink noise they are the last of the heat limits reached (Power rating, below).
- **The ceiling for test tones and sweeps, a 60 W sine into 4 ohm** (15.5 V rms at the amplifier; the owner's choice
  of 2026-12-26: "I don't listen loud, so we can indicate a power limit of our choosing"): the woofer's own rated
  power; there every
  crossover part is inside its rating with margin under a steady sine (`analysis/parts_bom.json`: Rz 27.9 of 50 W,
  Rm 9.2 of 20, Rt 17.0 of 20; the iron coils' margins 1.53 and 1.47). At 70 W Rt would take 19.9 W, and it passes
  20 W from 70.5 W (`test_the_rating_leaves_margin`). The owner's amplifier, the
  Audiophonics LPA-S400ET, could give 41.2 V (425 W into 4 ohm); its current would hold that into loads down to
  2.75 ohm (Load, above).

![loudness](../analysis/charts/17_max_level.png)

| Hz | 25 | 30 | 40 | 50 | 63 | 80 | 100 | 150 |
|---|---|---|---|---|---|---|---|---|
| Loudest sine, dB at 1 m | 83.6 | 93.6 | 94.9 | 96.6 | 99.0 | 99.4 | 99.0 | 99.7 |
| First limit | woofer travel | radiator travel | woofer travel | woofer travel | test-tone ceiling | test-tone ceiling | test-tone ceiling | test-tone ceiling |
| Amplifier, V rms | 6.9 | 12.4 | 9.9 | 11.9 | 15.5 | 15.5 | 15.5 | 15.5 |

From 61 Hz up the first limit is the test-tone ceiling everywhere, 15.5 V at the amplifier:

| Hz | 220 | 300 | 500 | 1k | 2k | 3k | 4k |
|---|---|---|---|---|---|---|---|
| Loudest sine, dB at 1 m | 99.3 | 99.4 | 100.4 | 97.5 | 100.1 | 98.5 | 99.0 |

| Hz | 5k | 6.3k | 8k | 10k | 12.5k | 16k | 20k |
|---|---|---|---|---|---|---|---|
| Loudest sine, dB at 1 m | 99.3 | 98.3 | 101.2 | 98.5 | 99.8 | 101.3 | 101.0 |

Below about 60 Hz travel sets the limit (the radiators' near 30 Hz, the woofer's elsewhere); from 61 Hz the
test-tone ceiling does: 97.3-101.8 dB up to 20 kHz, the lowest at 1.1 kHz in the head's dip (98.0-102.2 dB from
300 Hz to 16 kHz with the stocked parts, which play 0.6 dB louder: `test_the_rating_leaves_margin`). Above the ceiling
(chart 17, dotted; `at_amplifier_full` in `analysis/sound_design.json`) the drivers' limits and the amplifier's
41.2 V would allow 106-110 dB from 0.2 to 5.8 kHz and 102-107 dB above, the coax's shares binding from 0.7 kHz; but
there the 20 W resistors pass their rating. Music carries far less power at the top than a sine. At 3 m the levels
are 9.5 dB lower in free field. (Corrected 2026-12-23: the travel limits no longer include the woofer's level
correction, which had put them 0.6 dB high.)

**Power rating: how the crossover shares the power** (`power_rating` in `analysis/parts_bom.json`, from
`parts_round.power_rating`). **The speaker is rated 120 W into 4 ohm**, the owner's decision (2026-12-26: "decided:
max rated watts: 120"). The signal is the one SICA rates the coax with, its "Rated Power AES" (the AES2 pink-noise
method; SICA's sheet gives the 6 dB crest factor): pink noise, equal power per octave from 20 Hz to 20 kHz, with a
6 dB crest factor (peaks twice the rms), at the amplifier; watts on the 4 ohm nominal. How the stocked crossover shares
that power out sets the most the parts allow (the owner: "for the power rating you need to consider the distribution
of wattage as per the power limits imposed by crossover"): each driver's voltage and each resistor's heat against its
own rating, and the radiators' peak travel against their published mechanical limit (SB's Xmech, ±11 mm, from
`datasheets/passive_radiators.json`; the full limit, not the 80 % the bass study counts as usable). The first one
reached is the radiators' Xmech, at 218 W (29.5 V): the parts allow 210 W, 1.75 times the rating. At 120 W (21.9 V
rms):

| Part | Takes | Its rating |
|---|---|---|
| Radiators, peak travel | 8.17 mm | usable 8.8 mm (80 % of Xmech); Xmech 11 mm (mechanical) |
| Woofer | 10.8 V (29.2 W on 4 ohm) | 60 W on 4 ohm (15.5 V) |
| Coax mid | 9.16 V | its share of SICA's 120 W: 23.7 V |
| Coax tweeter | 6.21 V | its share: 14.6 V |
| The coax as a whole | 19 W on its 6.45 ohm Zmin | 120 W (AES) |
| Rz (compensation) | 9.2 W | 50 W |
| Rm (mid) | 5.4 W | 20 W |
| Rt (tweeter) | 7.1 W | 20 W |
| L1, peak current | 6.10 A | 9.00 A peak (no saturation, scaled; section 4, iron-core coils) |
| Lz, peak current | 3.35 A | 6.06 A peak |

At 120 W the radiators stay inside their usable travel too. Above it the limits come in this order (watts of pink
noise into 4 ohm): the radiators' Xmech at 218 W, the woofer's 60 W at 246 W, Rt at 339 W, Rm at 442 W, Rz at 650 W,
the tweeter's share at 662 W, the mid's at 803 W. L1's peaks reach its no-saturation bound at 262 W and Lz's at
394 W; those bounds are reasoned (section 4), so the coils are reported beside the limits, not among them. **The
woofer's mechanical limit is not published:** SB gives its linear coil travel, 13 mm peak to peak (its Xmax, 6.5 mm),
and nothing beyond. At 120 W, with the noise reaching down to 20 Hz, the woofer swings 10.5 mm at its peaks, 1.6
times its Xmax. Short of the mechanical limits, travel shows first as distortion, not heat: with the noise reaching
down to 20 Hz the woofer passes its Xmax from 46 W (13.6 V) and the radiators their usable 8.8 mm from 139 W; with the
noise from 30 Hz, from 112 W (21.1 V) and 762 W.

Assumed, and what moves it:
- SICA states no band for its test; 20 Hz to 20 kHz is taken, as for the coax's split. With the noise from 30 Hz the
  radiators move far less, and the woofer's heat and the tweeter's resistor tie as the first limit, at 319.2 and
  319.5 W (the band's edges interpolated).
- Peaks are taken as twice the rms, the 6 dB crest factor at the amplifier. After the box's and the coil branches'
  filtering the peaks are likely higher than that, so the travel figures and the coils' peak margins are probably
  optimistic (reasoned, not measured).
- The watts are stated on the 4 ohm nominal (V^2 / 4 ohm, as IEC 60268-5 states rated noise power on the rated
  impedance). The real power drawn is about half, 59 W at the rating: the load sits above 4 ohm over most of the band
  (chart 15).
- The owner's amplifier gives 41.2 V rms as a sine, 58.3 V at its peaks; a 6 dB-crest signal reaches those peaks at
  29.15 V rms, 212.5 W on this basis: well over the 120 W rating, and just under the parts' first limit (218 W).
- Each resistor's rating is its catalogue watts (Rz's only on its heat sink, section 4).

## 4a. The coax: SICA 5.5 C 1.5 CP

![coax](../analysis/charts/16_coax_mid.png)

The owner chose the 5.5 on 2026-12-19: the 220 Hz crossover is easy for it, its upper range is even, and it sat
deep in the head's waveguide of that time. The Q head (2026-12-24) has no waveguide: the coax sits in a flat ring that
starts at the cone's line, and the front rolls back from r 90 (below, "In the head").

| | SICA 5.5 C 1.5 CP |
|---|---|
| Listening window, worst / rms | 2.19 / 0.77 dB (as fitted, the Q head simulated) |
| Mid to tweeter crossing | once, 3.1 kHz |
| Mid's cone travel at 95 dB | 0.69 mm peak, at 124 Hz (chart 16, left) |
| A third of Xmax reached at | 101 dB at 1 m |
| 30 degrees off axis, 1 / 2 / 3 / 5 kHz | -1.2 / -2.3 / -3.3 / -2.2 dB |
| 50 degrees off axis, 1 / 2 / 3 / 5 kHz | -3.2 / -5.9 / -7.6 / -6.5 dB |
| 60 degrees off axis, 1 / 2 / 3 / 5 kHz | -4.6 / -7.6 / -9.7 / -9.1 dB |

- **The crossover at 220 Hz:** easy. Its cone moves under a fifth of its rated travel at 95 dB. SICA rates travel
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
  centre is 1.55 mm behind the coax's (2.8 mm with the flower: 0.65 degrees of phase at 220 Hz), and the woofer sits
  232 mm under the coax (287 mm with the flower, whose lower petals it had to clear). The fit and the charts take both
  since the refit of 2026-12-25.

## 5. Directivity

![directivity](../analysis/charts/14_directivity.png)

- **Off axis** (chart 13, right; SICA's polar plots times the Q head's simulated effect sideways): the curves fall
  with angle. At 30 degrees the level drops 0.9 dB at 500 Hz, 1.2 dB at 1 kHz, 3.3 dB at 3 kHz and 2.8 dB at 10 kHz;
  at 60 degrees 2.9, 4.6, 9.7 and 12.2 dB.
- **Directivity index** (on axis against the 0-60 degree average): 0.8 dB at 300 Hz, 2.8 dB at 800 Hz, a dip to 2.3 dB
  at 1 kHz, 5.0 dB at 2.8 kHz, a dip to 3.7 dB at 4 kHz, 5.4 dB at 8 kHz. The two dips are the head's, as simulated
  (with SICA's plots alone it rose smoothly: 2.8 dB at 1 kHz, 4.4 at 3 kHz); a measurement of the built head confirms
  them or not.
- **Up and down at the woofer-to-coax crossover** (150-350 Hz; chart 14, left), the woofer 232 mm below the coax and the
  head and box simulated up and down: above the axis the response changes by 0.7 dB at +15 degrees and 1.8 dB at
  +30; below it by 0.3 dB at -15 and 0.4 dB at -30. With the same parts and the head, the woofer at the flower's 287 mm
  gives 0.7 and 2.0 dB above, 0.2 and 0.4 below (and 1.6 against 1.3 dB at -30 over 100-500 Hz): the move buys a little
  above and below the axis. Most of what is left above the axis is the box and head's own step there, not the spacing.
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
  each driver as minimum phase with no delay between them (44 degrees apart at 3 kHz as fitted, 50 with the stocked
  parts). It matters at the 3.1 kHz crossing. With the stocked parts (scratch checks of 2026-12-25), the deepest dip it
  opens in the listening window:

  | Tweeter against the model | 100 us early | 76 us early | 50 us early | 40 us late | 60 us late | 65 us late |
  |---|---|---|---|---|---|---|
  | Deepest dip | 7.5 dB at 4.9 kHz | 4.1 dB at 5.0 kHz | 1.4 dB at 5.1 kHz | 5.7 dB at 4.0 kHz | 12.8 dB at 4.0 kHz | 16.0 dB at 4.0 kHz |

  **The refit is more sensitive to this than the fit before it:** on the 2026-12-24 parts, 40, 60 and 65 us late gave
  3.0, 5.8 and 6.8 dB. The refit's parts fit the head's simulated response more closely (0.77 dB rms against 1.08 for
  the old parts in the same model) by sitting nearer a cancellation between the mid and the tweeter.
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
  head, the woofer 1.55 mm behind the coax (`head/layout.py`; in the fit since the refit of 2026-12-25). Both rest on the 5.5's cone exit angle, estimated at 23 degrees until the real driver is measured
  (section 4a).
- **Woofer curve:** SB's measured response ripples by +-1.5 dB below 500 Hz (peaks at 180 and 350 Hz, dips at 238 and
  400 Hz) where its impedance stays smooth to 0.01 ohm: the ripple is the measurement's (the room, or SB's own joint
  of near and far measurements), not the driver's. So the model takes the T/S model below 400 Hz and SB's measurement
  above 700 Hz, joined in between (as VituixCAD's merger does). There SB's test baffle acts as an infinite one; below
  about 300 Hz it no longer does, which is why SB's measured bass sits low.
- **Woofer level:** with the voice coil taken from SB's measured impedance, the T/S model sits 0.6 dB under SB's
  measurement at 400-700 Hz and is raised to it. The old way (the sheet's sensitivity at 400 Hz, with a plain
  inductance for the coil) put the bass 1.3 dB too low, because that inductance understates the coil's losses at
  400 Hz: it was the "1.2-1.3 dB high" noted before. The plan's and the aluminium woofer's power-limited levels here
  (sections 2 and 7) are still on that older basis; their travel figures do not depend on it.
- **The mid's travel:** from SICA's T/S values, while its level is SICA's measurement. The two differ by -2.3 to
  +2.4 dB from 150 Hz to 1 kHz (mostly SICA's test baffle below 300 Hz), with no single offset, so the mid's travel and
  its travel limit are uncertain by about 2 dB.
- **The coax's power split:** SICA's 120 W (AES) is for the whole coax (the owner, 2026-12-26), and SICA states
  neither the test's band nor the split between the mid and the tweeter. The model's split (section 4, Loudness)
  takes pink noise from 20 Hz to 20 kHz through SICA's minimum 3 kHz filter, 2nd order. The band moves it: from
  100 Hz up the tweeter would get 16.6 V rms (0.358 of the power) and the mid 22.3 V; up to 10 kHz only, the tweeter
  12.3 V (0.194) and the mid 25.0 V. Nothing in SICA's sheet settles it. Neither share is reached within the 60 W
  test-tone ceiling, nor under pink noise below 662 W, well above the speaker's 120 W rating.
- **SB's measured unit was new:** its impedance file shows Fs 33.6 Hz and Qes 0.60 (the sheet's broken-in values:
  23 Hz and 0.35), and 0.35 ohm more resistance, most likely the test leads. The model keeps the sheet's T/S values
  and takes only the voice coil's behaviour from the file (`analysis/sb23cacs45_4/SOURCES.md`).
- **Volume:** the box volume and the displacement of the parts are estimates (section 3).

## 7. Options

| | Woofer | Radiators | Bass -3 dB | Max at 30 Hz | Level at 2.83 V | Note |
|---|---|---|---|---|---|---|
| **A (chosen)** | SB23NBACS45-4 or SB23CACS45-4 | 2x SB20PFCR-00 + 35 g, sides | 32 Hz | 99.7 dB | 84.7 dB | radiators cost about EUR 60 |
| B | same | 2x Dayton RSS210-PR + 15 g, sides | 31 Hz | 102.8 dB | about 84.7 dB | +3.1 dB at 30 Hz, about EUR 140 more |
| C | SB23NRXS45-4 (plan) | 2x SB20PFCR-00 + 5 g | 36.5 Hz | 94.6 dB | 88.1 dB | cone past its linear range at 30 Hz at 95 dB |

Levels with the SICA 5.5 coax. Max at 30 Hz: the woofer alone (section 2); B's is the ceramic woofer's rated power on
SB's measured level. Level at 2.83 V: A with the refitted crossover (2026-12-25); B the same woofer and crossover
(its radiators change only the deep bass); C as of 2026-12-19. **Why A:** it meets the owner's three criteria. Its
deep bass distorts least: 36 % of the linear travel at 30 Hz, against 105 % for the plan's woofer. Its response was
the flattest of the three (0.87 dB rms; 0.77 dB after the refits, the head's simulated dip near 1 kHz included). Its directivity equals the others'. B only buys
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
    level hid it (section 4): `test_the_bass_follows_the_woofer`, `test_no_filter_lifts_the_woofer_above_the_box_tuning`,
    `test_the_compensation_network_is_what_stops_the_lift`.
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
  `15_impedance.png`, `16_coax_mid.png`, `17_max_level.png`, `18_crossover.png`, `19_stocked_parts.png` (the refit
  of 2026-12-25, with the Q head), `20_head_gain.png` (the Q head, 2026-12-25).
- Tests: `python -m pytest analysis/tests` (71 pass; 2 known SICA mismatches marked as expected to fail).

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
