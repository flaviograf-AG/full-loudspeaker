# Sound design: woofer, radiators, box and crossover

2026-12-18, revised 2026-12-19 for the new coax, and 2026-12-23 with the makers' measured files and a fix to the
woofer's filter. Predicted from published data, before anything is built.

**Owner's choices:** option A (2026-12-18, section 7). The box size follows from it (section 3), and the head is
built to that box. **The coax is the SICA 5.5 C 1.5 CP (Z002810)** (2026-12-19, replacing the 6.5 C 1.5 CP): section 4a
compares the two. **The woofer in the model is the SB23CACS45-4** (ceramic cone), the one whose measured files the
owner sent (2026-12-23). **The woofer's compensation network** is the owner's choice of 2026-12-23 (section 4).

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

**Measured files (2026-12-23), from the owner:** SICA's own measurements of the 5.5 (`analysis/sica_z002810/`, the zip
as sent; `analysis/sica_measured.py` writes the driver files from it) and SB Acoustics' of the SB23CACS45-4
(`analysis/sb23cacs45_4/`). Each folder's `SOURCES.md` gives the source, date and checksums. They replace the traced
curves in the model. SICA's agree with the traced ones within 0.2 dB rms.

## In short

> **Fixed (2026-12-23):** "the woofer's response curves do not match the whole speaker's" (owner, 2026-12-19). The
> woofer's low-pass coil resonated with the cone's moving mass and lifted the woofer 2.5 dB near 80 Hz; the fit hid
> that by raising the speaker's level 2.2 dB, which left the deep bass 2.4 dB short at 40 Hz. A resistor, coil and
> capacitor across the woofer (the owner's choice) remove it: the speaker's bass now follows the box's own roll-off
> within 0.73 dB from 30 to 300 Hz (section 4).

- **Woofer:** SB23CACS45-4 (ceramic cone), modelled from SB's measured files. The aluminium SB23NBACS45-4 has the same
  bass shape; it would need its own files and fit. Either one goes deeper than the plan's SB23NRXS45-4 in the same
  50 L box. It also distorts much less at 30 Hz and gives a flatter bass. The cost is 2 dB of sensitivity, which the
  owner does not need.
- **Radiators:** two round SB20PFCR-00, one on each side panel, facing each other, each with 35 g added. The plan's
  oval SB15SFCR-00 come out 4 Hz worse with this woofer and 6 Hz worse with the plan's.
- **Bass:** 3 dB down at 32 Hz, 6 dB down at 28 Hz (the plan: 43 and 35 Hz).
- **Coax:** SICA 5.5 C 1.5 CP. Against the 6.5 it gives a flatter listening window, one clean crossing to the tweeter
  instead of three, and a little more spread at 2-3 kHz. Its cone reaches a third of its rated travel 3.3 dB sooner
  (100 dB at 1 m). The head's effect on its spread is an estimate until the head is simulated with it (section 4a).
- **Crossover:** 14 parts, crossing at 219 Hz and 2.9 kHz. The listening window stays within 2.0 dB of its level from
  60 Hz to 15 kHz (0.72 dB rms), and the bass follows the box's own roll-off from 30 Hz. The speaker plays 85.5 dB
  at 2.83 V; its load dips to 2.98 ohm at 27 Hz and stays above 3.19 ohm from 30 Hz up, so it needs an amplifier rated
  for 4 ohm.
- **Loudness:** below about 165 Hz travel and the woofer's rated power set the limit: 95 dB at 40 Hz, 101 dB at
  80 Hz (1 m, sine, free field; against a wall about 6 dB more in the deep bass). Above that a 200 W amplifier clips
  before the woofer or the mid reaches its limit (chart 17). The
  tweeter is not checked: SICA gives no rating for it, and a 200 W amplifier at clipping would give it 25-68 W of sine
  at 8-16 kHz.
- **Stocked parts (2026-12-23):** the fitted values were rounded to parts a German shop stocks, one part at a time
  with the rest refitted (`analysis/parts_round.py`, chart 19). 19 parts in all. The response holds its 0.72 dB rms
  over the fit's window (largest step 2.08 dB against 2.00 as fitted). The level drops 0.14 dB, and the load's lowest
  point falls from 2.98 to 2.87 ohm. With every part anywhere inside its tolerance (300 draws), the worst step is
  2.42 dB. The parts list is `analysis/parts_bom.json`, and section 4 of `docs/box-build.md` repeats it with the
  boards.
- **What stays open:** these values come from the makers' data and models. The final crossover is set by measuring the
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
only the ceramic is fitted (0.72 dB rms). Directivity is set by the coax, the head and the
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
| Outside | W 260 x D 360 x H 771 mm (19 mm MDF, 22 mm baffle); 801 on the rubber feet at the back, leaning back 2° (front feet 9 mm out); the tweeter's centre 95 above the top, 906 above the floor, its axis at about 1.01 m 3 m away |
| Inside | 222 x 319 x 733 mm = 51.91 L gross |
| Taken from the air | braces 1.25 L, the two boards 0.25 L, the crossover parts 0.68 L, the corner blocks under the feet 0.55 L, the resistor's plate, cable guide, wires 0.15 L; the woofer and radiators give back 1.02 L, since the air in their cut-outs counts for the box and their bodies behind the panels take less: 50.05 L net (the itemised budget is in docs/box-build.md) |
| Woofer | centre 192 mm below the box top (579 above the bottom face) |
| Radiators | one per side, between the two braces, centres 433.5 mm below the top and 181.5 behind the front face |
| Braces | two window frames 19 mm, rails 35 mm, glued to all four walls, the upper one under the woofer's cut-out and T-nuts; lowest panel mode 426 Hz |
| Crossover | two printed boards on the back's inner face above the upper brace; the 50 W resistor on an aluminium plate on the right side |
| Terminals | two 4.5 mm holes, 100 mm above the bottom face, on the back |

The drivers' displacements behind the panels come from the makers' drawings and SB's 3D model;
`box/build_box.py` checks the braces, boards and corner blocks in the ledger against solids in the 3D model. The box grew from 750 to 760 mm when the corner blocks
under the feet took 0.55 L, then to 771 when the walls went from 18 to 19 mm (owner, 2026-12-23).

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
  that stays resistive. From 30 to 150 Hz the woofer's filter now rises at most 0.06 dB over 0 dB (chart 18). The
  speaker's level may no longer sit above the woofer's own.
- **Result:** the speaker's bass follows the box's own roll-off within -0.73 to +0.49 dB from 30 to 300 Hz (chart 13:
  the dashed lines are each driver alone). With the same parts but the network taken out, the lift comes back
  (+3.6 dB at 70 Hz) and the load dips to 2.1 ohm at 80 Hz (chart 15).
- **What is left:** below the box's tuning the filter still lifts the woofer by 0.65 dB at 23 Hz, where the cone
  unloads and moves most. Forbidding that in the fit was tried: it costs a worse bass from 30 to 300 Hz (-1.27 dB
  against -0.73), a load down to 2.74 ohm and a compensation capacitor three times the size (1760 uF), and gains no
  maximum output (the loudest sine before the cone's limit does not depend on the filter). So it is allowed.
- **Corrected (2026-12-23, independent review):** the first refit took the box's roll-off with the measured voice coil
  in it, which made the target flat from 40 Hz where the box is already 1 dB down; the level and several parts moved
  when that was fixed (84.5 to 85.5 dB; the woofer's coil 6.52 to 5.88 mH).

![crossover](../analysis/charts/18_crossover.png)

| Branch | Parts (SB23CACS45-4, SICA 5.5) |
|---|---|
| Woofer | series coil 5.88 mH (iron core, about 0.35 ohm), shunt capacitor 170 uF; across the woofer, in series: resistor 3.78 ohm (50 W), coil 15.1 mH (iron core, about 0.9 ohm), capacitor 581 uF |
| Mid, reversed polarity | series resistor 5.87 ohm, series capacitor 188 uF, shunt coil 3.76 mH, series coil 0.85 mH, shunt capacitor 5.02 uF |
| Tweeter, reversed polarity | series resistor 3.08 ohm, series capacitor 1.59 uF, shunt coil 0.241 mH, series capacitor 11.7 uF |

- **Parts:** 14, plus an optional 0.5 ohm resistor: the fit again drove the resistor that SICA puts in series with
  the mid's shunt capacitor to its lower limit, so a plain capacitor does the job. The mid and tweeter network keeps
  SICA's own layout (ZC02810), with new values. The table gives the values as fitted. The stocked parts that replace
  them are in section 2's "Stocked parts" and in `analysis/parts_bom.json`.
- **The compensation network:** its resistor heats by 1.3 W at 2.83 V; by up to 32 W with the loudest sine before any
  part reaches its limit (at 69 Hz); and by 40 W with a sine at 50 Hz at the woofer's rated 60 W (15.5 V, past the
  woofer's travel there). Music heats it far less. So a 50 W resistor in an aluminium case, on a heat sink sized from
  its datasheet (such resistors reach their rating only on one), clear of the printed board (PLA and PETG soften from
  60-80 degrees C). Its coil carries up to 3.1 A rms (4.4 A peak), at 69 Hz at the woofer's travel limit (next
  bullet). The 581 uF is several non-polar electrolytics in parallel, each
  rated for the current.
- **The iron-core coils do not saturate (checked 2026-12-24).** Jantzen gives no saturation figure for L1 (5.6 mH) or
  Lz (15 mH), and no shop does. Jantzen lists both as "Iron Core Coil With Discs" (Parts Express sells the series as
  "P-Core"), with the 1.0 mH 000-5117 of the same series: 1.4 mm wire, all 46 mm tall, 45 to 70 mm across, so one core
  with more turns. MTG Designs measured that 1.0 mH coil in series with 4 ohm up to 1200 W: 0.5 % distortion (the
  core's hysteresis, mostly the 3rd harmonic) at 12.3 A rms, and no saturation at 16.6 A rms. On one core the same flux
  comes at sqrt(1/L) of the current (MTG found 0.72-0.73 per doubling on steel-cored coils; theory 0.71), so the bounds
  are 7.0 A rms for L1 and 4.3 A rms for Lz. The heaviest duty, a sine held to the first driver limit and to a 200 W
  amplifier (`analysis/parts_round.py`, `iron_coils` in `parts_bom.json`): L1 5.45 A rms at 162 Hz (4.0 A rms below
  60 Hz), Lz 3.1 A rms at 69 Hz. Margins 1.29 and 1.39, on a test that showed no saturation at its top: so neither
  saturates. Near full power the coils' own distortion reaches the 0.5 % that MTG saw, on a sine at the woofer's
  limits; music stays far below. The earlier figure, 6.5 A at 27 Hz, was a 100 W sine that the radiators cannot take
  there (they reach their travel at 9.6 V). Assumed: the core material unchanged since MTG's test.
- **Big parts:** the 170 and 188 uF capacitors are several capacitors in parallel. Iron core is fine for the woofer's
  coils. The coax coils are air core, 1.0-1.2 mm wire.
- **Polarity:** the mid and the tweeter are both wired reversed. Then the woofer and the mid are 4 degrees apart at
  220 Hz (chart 18, right). Wired alike they cancel: the sum drops to 76.1 dB or less at 150-300 Hz, against
  84.9-85.8 dB when reversed.
- **Crossover points reached:** woofer to mid at 219 Hz; mid to tweeter once, at 2.9 kHz. (With the 6.5 the mid's
  peak near 3.5 kHz made the levels cross three times.) On axis the mid and tweeter are 58 degrees apart at 3 kHz,
  which costs about 1 dB in their sum, taken up by the fit. How far apart they really are depends on the tweeter's
  depth inside the coax, which no data shows (section 6).
- **Load:** the impedance dips to 2.98 ohm at 27 Hz, just below the box's 29.6 Hz tuning, and stays above 3.19 ohm
  from 30 Hz up (chart 15). Any amplifier rated for 4 ohm drives it.

Since 2026-12-23 only the owner's woofer is fitted. The part values are in `analysis/sound_design.json`.

**Loudness** (chart 17): each part's limit through the crossover, as the loudest sine before it is reached (1 m,
listening window, free field: full space in the deep bass, where the box's front is small against the wavelength, so
5.9 dB under the half-space figures of section 2; a speaker against a wall gets most of that back): the woofer's and radiators' travel and the woofer's rated 60 W (IEC, on its rated 4 ohm), the
mid's travel (SICA's Xmax, at 10 % distortion; uncertain by about 2 dB, section 6) and its rated 120 W (AES, on its
lowest impedance, 6.45 ohm). SICA gives no rating for the tweeter, so it is not limited here: above the mid/tweeter
crossover the curve is the mid's limit only (shaded in chart 17).

![loudness](../analysis/charts/17_max_level.png)

| Hz | 25 | 30 | 40 | 50 | 63 | 80 | 100 | 150 |
|---|---|---|---|---|---|---|---|---|
| Loudest sine, dB at 1 m | 83.5 | 93.5 | 94.7 | 96.3 | 99.4 | 101.1 | 102.1 | 105.3 |
| First limit | woofer travel | radiator travel | woofer travel | woofer travel | woofer travel | woofer power | woofer power | woofer power |
| Amplifier, V rms | 7.0 | 12.1 | 9.2 | 10.1 | 15.0 | 18.0 | 19.4 | 26.5 |

Below 63 Hz travel sets the limit (the radiators' near 30 Hz, the woofer's elsewhere); from 80 Hz the woofer's rated
power does. Above about 165 Hz a 200 W amplifier (28 V into 4 ohm) clips before the woofer or the mid reaches its
limit. The tweeter is not checked: at 28 V it would
get 25 W of sine at 8 kHz, 50 W at 12 kHz and 68 W at 16 kHz (on its 8 ohm), which a small coax tweeter is unlikely
to take; ask SICA for its rating. Music carries far less power at the top than a sine. At 3 m the levels are 9.5 dB
lower in free field. (Corrected 2026-12-23: the travel limits no longer include the woofer's level correction, which
had put them 0.6 dB high.)

## 4a. The coax: SICA 5.5 against 6.5

![coax](../analysis/charts/16_coax_compare.png)

The owner chose the 5.5 on 2026-12-19, for three reasons: the 220 Hz crossover is easy for it, its upper range is
more even, and a smaller coax could sit deeper in the waveguide. Each, against this model (same woofer, each coax with
its own fitted crossover):

| | 5.5 C 1.5 CP (chosen) | 6.5 C 1.5 CP |
|---|---|---|
| Listening window, worst / rms | 2.00 / 0.72 dB | 2.35 dB worst |
| Mid to tweeter crossing | once, 2.9 kHz | three times, 2.5-3.6 kHz |
| Mid's cone travel at 95 dB | 0.71 mm peak, at 124 Hz | 0.55 mm, at 126 Hz |
| A third of Xmax reached at | 100 dB at 1 m | 104 dB |
| 50 degrees off axis, 2 / 2.5 / 3 / 4 kHz | -1.9 / -3.7 / -4.7 / -8.8 dB | -3.0 / -5.4 / -5.7 / -7.5 dB |
| Directivity index, 2 / 3 / 4 kHz | 1.2 / 3.3 / 4.5 dB | 1.9 / 3.9 / 4.4 dB |

Figures of 2026-12-23: the 5.5 from SICA's measured files, the 6.5 from the curves traced off its sheet (SICA sent
no files for it); both with the owner's woofer and the compensation network.

- **The crossover at 220 Hz:** easy. Its cone moves under a fifth of its rated travel at 95 dB. SICA rates travel
  at 10 % distortion, so a third of it is taken as the clean limit: the 5.5 reaches it 3.3 dB sooner than the 6.5.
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

- **Off axis** (chart 13, right): the curves fall smoothly with angle. At 30 degrees the level changes by +0.3 to
  -2.8 dB from 100 Hz to 10 kHz (-4.9 dB above 10 kHz); at 60 degrees it drops 3.2 dB at 500 Hz, 6.6 dB at 1 kHz, 7.1 dB at 3 kHz and 10.4 dB at 10 kHz.
- **Directivity index** (on axis against the 0-60 degree average): it rises from 0.7 dB at 300 Hz to 3.3 dB at
  1 kHz, falls back to 1.2 dB at 2 kHz, then holds 2.6-4.6 dB from 3 to 8 kHz (its low at 3.35 kHz).
- **The one irregularity** is the dip at 2 kHz, which comes from the head and the coax's mid cone, not from the
  crossover. The head's BEM gain shows the mid widening there before the tweeter takes over; the 5.5's smaller cone
  widens a little more (section 4a). Crossing lower would match the two better, but SICA forbids crossing below 3 kHz.
- **Up and down at the woofer-to-coax crossover** (150-350 Hz): the woofer sits 287 mm below the coax. Above the
  axis the response changes by 0.5 dB at +15 degrees and 1.3 dB at +30. Below it changes by 0.3 dB at -15 and
  1.1 dB at -30. A seated listener at 3 m is within a few degrees of the coax axis, where it changes by under 0.5 dB.
  (Before the refit the two sides were the other way round: 0.2 / 0.7 dB above, 0.7 / 1.9 dB below.)

## 6. What the model leaves out

- **Woofer baffle step:** a one-pole estimate (f = 115 / width, Linkwitz and Olson's rule of thumb), not a
  calculation of the real box with the head on top. A BEM run would replace it. TL v2's BEM pipeline needs
  bempp-cl, which isn't installed on this machine any more.
- **Head:** the effect of the head on the mid and tweeter comes from TL v2's BEM (`analysis/head_gain.json`, copied
  from TL v2's `analysis/waveguide/gain.json` at 9d32b71),
  computed sideways, with the 6.5's cone. Upwards is taken to be the same, because the head is a revolved shape
  with petals. For the 5.5 the mid's spread is moved by the ratio of two flat pistons; the tweeter's is kept. Both
  are estimates until the head reworked round the 5.5 is simulated (`waveguide_bem.py` needs bempp-cl installed).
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
- **Coax offset:** the tweeter's depth inside the coax, relative to the mid, is unknown. It sets the phase at 3 kHz
  (58 degrees as modelled). Fitting SICA's crossover page suggests the tweeter sits about 76 us ahead, but that fit
  misses SICA's own measurement by 3-8 dB, so it is not used.
- **The bubble and the timing:** the model reads both from the head as built (revision 2026-12-22): 5.99 L of net air
  and the woofer 2.8 mm behind the coax. Both rest on the 5.5's cone exit angle, estimated at 23 degrees until the
  real driver is measured (section 4a).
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
- **SB's measured unit was new:** its impedance file shows Fs 33.6 Hz and Qes 0.60 (the sheet's broken-in values:
  23 Hz and 0.35), and 0.35 ohm more resistance, most likely the test leads. The model keeps the sheet's T/S values
  and takes only the voice coil's behaviour from the file (`analysis/sb23cacs45_4/SOURCES.md`).
- **Volume:** the box volume and the displacement of the parts are estimates (section 3).

## 7. Options

| | Woofer | Radiators | Bass -3 dB | Max at 30 Hz | Level at 2.83 V | Note |
|---|---|---|---|---|---|---|
| **A (chosen)** | SB23NBACS45-4 or SB23CACS45-4 | 2x SB20PFCR-00 + 35 g, sides | 32 Hz | 99.7 dB | 85.5 dB | radiators cost about EUR 60 |
| B | same | 2x Dayton RSS210-PR + 15 g, sides | 31 Hz | 102.8 dB | about 85.5 dB | +3.1 dB at 30 Hz, about EUR 140 more |
| C | SB23NRXS45-4 (plan) | 2x SB20PFCR-00 + 5 g | 36.5 Hz | 94.6 dB | 88.1 dB | cone past its linear range at 30 Hz at 95 dB |

Levels with the SICA 5.5 coax. Max at 30 Hz: the woofer alone (section 2); B's is the ceramic woofer's rated power on
SB's measured level. Level at 2.83 V: A with the refitted crossover (2026-12-23); B the same woofer and crossover
(its radiators change only the deep bass); C as of 2026-12-19. **Why A:** it meets the owner's three criteria. Its
deep bass distorts least: 36 % of the linear travel at 30 Hz, against 105 % for the plan's woofer. Its response was
the flattest of the three (0.87 dB rms; 0.72 dB after the refit). Its directivity equals the others'. B only buys
headroom at 30 Hz, at full power.

## 8. Found along the way

- **Owner's simulator:** `loudspeaker-sim` labels its woofer excursion "peak", but the value is rms, which is
  1.41 times smaller (`analysis/tests/test_bass_pr.py`). Worth fixing there.
- **SICA's data:** the crossover page (27/06/2023) and the driver page (14/12/23) of each SICA sheet disagree on
  the tweeter, and the 5.5's on the mid at 400-700 Hz too (section 6). The 5.5's sheet gives 6 holes 4.2 mm on a
  138 mm circle; its web page says 5 mm on 139 mm. The sheet is used; the real driver is checked before printing.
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
  which is not modelled.
- **SB's files** (2026-12-23): the measured unit was new, and its response ripples below 500 Hz where its impedance
  does not (section 6).

## Files

- `analysis/bass_pr.py`, `analysis/bass_options.py` (+ `.json`): the box and radiator study.
- `analysis/xover.py`: the ladder-network solver, and the SICA driver files (measured where SICA sent them).
- `analysis/sica_trace.py`: SICA's curves read from the data sheets' vector paths (`analysis/sica_z002810/`,
  `analysis/sica_z004102/`).
- `analysis/sica_measured.py`: SICA's measured workbooks (the 5.5) written as driver files.
- `analysis/phase_tools.py`: minimum phase and the lumped impedance fit, shared by the two above.
- `analysis/sb23cacs45_4/`: SB's measured files for the owner's woofer.
- `analysis/head_gain.json`: the head's BEM gain, from TL v2.
- `analysis/system.py`: the three drivers (either coax), the networks and the fit.
- `analysis/sound_design.py` (+ `.json`): everything in this note.
- `analysis/parts_round.py` (+ `parts_catalogue.json`, `parts_bom.json`): the rounding to stocked parts, their
  tolerance spread and stresses.
- `box/`: the MDF box (`box_layout.py`, drawings, `build_box.py` for the whole-speaker model) and the printed
  crossover boards (`board_layout.py`, `build_board.py`).
- Charts: `analysis/charts/11_bass.png`, `12_travel.png`, `13_response.png`, `14_directivity.png`,
  `15_impedance.png`, `16_coax_compare.png`, `17_max_level.png`, `18_crossover.png`, `19_stocked_parts.png`.
- Tests: `python -m pytest analysis/tests` (44 pass; 3 known SICA mismatches marked as expected to fail).

Prior art checked:
- the owner's `loudspeaker-sim`: Small's radiator model, used as a cross-check;
- TL v2's BEM gain, reused as data; TL v2's `sica_trace.py`, forked to read any SICA coax sheet;
- the flat piston's directivity 2 J1(ka sin t) / (ka sin t) (Kinsler; Beranek), for moving the BEM's mid spread
  from the 6.5's cone to the 5.5's;
- VituixCAD, XSim and WinISD, installed and left for the owner's measurement-based tuning;
- Small 1974 (radiator box) and Thiele 1961 (vented limit), as the model;
- the VituixCAD-style optimiser, built with scipy `least_squares`;
- (2026-12-23) minimum phase by the cepstrum, as VituixCAD and REW compute it; VituixCAD's merger, for joining the
  woofer's T/S model to SB's measurement; impedance compensation (a series R-L-C across the woofer), as in Dickason's
  *Loudspeaker Design Cookbook*; openpyxl, to read SICA's workbooks; schemdraw, the usual library for drawing a
  circuit, is not installed, so chart 18 draws it with matplotlib.

Nothing installed: bempp-cl, PySpice, lcapy and scikit-rf are not on this machine. The ladder solver is about
60 lines of numpy, checked against closed forms.
