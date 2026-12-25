# Measuring before the crossover is bought

The crossover in this repository is fitted to the makers' published curves. Two things in it are guesses: what the
printed head does to the coax's sound (simulated, and in the fit since 2026-12-25, but not measured), and the tweeter's
timing against the mid (SICA's files carry no phase). With the refit's parts, a tweeter 50-100 µs earlier than modelled,
which the driver's construction suggests, opens a 1.4-7.5 dB dip near 5 kHz; one 40-65 µs later, a 6-16 dB dip near
4 kHz (`docs/sound-design.md`, section 6). This page says how to measure the built
speaker, without its crossover, so that the crossover can be refitted to the real thing. Buy the crossover parts and
print the boards only after that refit.

What you send back: one folder of files (named below) and a short notes file. The refit is done in this project's own
model, as before (no VituixCAD). It keeps the mid-to-tweeter crossing at 3 kHz or above and the bass network's load at
about 4 Ω (the owner's decisions of 2026-12-24).

## 1. What has to be built first

Everything except the crossover boards: the box glued, sealed and lined; the radiators with their 35 g weights; the
woofer; the head on the box with the coax in it; the coax's two cable pairs through the cable guides into the box; the
feet on and the 2° tilt set (build guide, sections 4 to 12, leaving out 10.1). The boards go in later through the
woofer's cut-out.

Inside the box, join the binding posts to one driver at a time with lever connectors (WAGO 221 or similar), through the
woofer's cut-out: the woofer's own leads, the coax pair marked W (the mid), or the pair marked T (the tweeter). Always
the driver's + to the red post: the refit reads each driver's polarity from these files. Twist the leads of the drivers
not being measured together, so that they do not sing along. Swapping means taking the woofer out (eight M4 screws into
T-nuts), so measure in this order: mid, tweeter, woofer last, and the woofer then stays in.

## 2. Equipment

- A measurement microphone with an XLR plug and its calibration file (an omni electret such as the Behringer ECM8000
  or the Dayton EMM-6), not a USB microphone: a USB microphone cannot use the loopback below.
- An audio interface with two inputs and phantom power.
- REW (Room EQ Wizard), free.
- A power amplifier, a multimeter, a tape measure, a string 1.00 m long, and a microphone stand.
- For the tweeter: a film capacitor of 22 µF (anything from 15 to 33 µF, 100 V or more) in series with its + lead, to
  keep the low end of the sweep out of it. Write its printed value in the notes; the refit takes it back out.
- For the impedance: REW's impedance setup (the same interface, a reference resistor and a few leads, as REW's help
  describes under impedance measurement), or a ready-made impedance meter.

## 3. Setting up REW

1. Load the microphone's calibration file. Calibrate the interface with REW's soundcard calibration (a cable from
   output to input).
2. **Timing reference: loopback.** Run a cable from the interface's second output back into its second input, and in
   REW's preferences choose "Use loopback as timing reference". Every measurement then starts its clock at the same
   instant, so the arrival times of woofer, mid and tweeter at the microphone stay in the files. That is the whole
   point: an acoustic timing reference would zero each one's time of flight and lose exactly what the refit needs.
3. Sweeps: 10 Hz to 20 kHz for the woofer and mid, 1 kHz to 20 kHz for the tweeter, REW's default length. One sweep
   per measurement is enough.
4. **Level.** With the mid connected, play REW's generator at 400 Hz for a few seconds and set the amplifier so that
   the multimeter (AC volts) reads about 2 V on the binding posts. Then do not touch the amplifier's volume, the
   interface's output level or its microphone gain for all the far-field sweeps, tweeter included. The near-field
   sweeps may need the microphone gain turned down once to avoid clipping (REW warns); keep that lower setting for all
   four of them.

## 4. Where the speaker and microphone go

Stand the speaker on its feet, tilted as built, at least 1.5 m from every wall, in the middle of the room. A rug on the
floor in front of it helps.

**The main position (M0):** on the coax's axis, 1.00 m from the centre of the tweeter's dome. Because the speaker leans
back 2°, the axis rises: the microphone's tip is 941 mm above the floor (the dome is at 906) and 999 mm in front of the
dome. Point the microphone at the dome.

At 1 m the floor's reflection arrives 3.2 ms after the direct sound, so a far-field measurement is clean above about
300 Hz. The woofer-to-mid crossing is at 219 Hz, below that: hence the near-field measurements, which cover the bass.
The two overlap between about 300 and 600 Hz and are joined there in the refit (Keele's near-field method, 1974; the
same merge that REW and the crossover programs do).

## 5. The measurements

Name each measurement in REW as below. For the near field, hold the microphone 5 to 10 mm from the cone, pointing at
it, without touching.

| # | Connected | Microphone | Name |
|---|-----------|------------|------|
| 1 | mid | impedance, at the posts | `Z_mid` |
| 2 | mid | M0 | `FF_mid_0` |
| 3 | mid | near field: halfway between the tweeter's dome and the cone's surround | `NF_mid` |
| 4 | mid | off axis, the 13 positions of section 6 | `FF_mid_h10` ... `FF_mid_v-30` |
| 5 | tweeter, without the capacitor | impedance, at the posts | `Z_tweeter` |
| 6 | tweeter, with the capacitor | M0 | `FF_tweeter_0` |
| 7 | tweeter, with the capacitor | off axis, the 13 positions of section 6 | `FF_tweeter_h10` ... `FF_tweeter_v-30` |
| 8 | woofer (now mounted for good) | impedance, at the posts | `Z_woofer` |
| 9 | woofer | M0 | `FF_woofer_0` |
| 10 | woofer | near field: the centre of the woofer's dust cap | `NF_woofer` |
| 11 | woofer | near field: the centre of each radiator's cone | `NF_radiator_left`, `NF_radiator_right` |

Measure the impedance at a low level, as REW's help sets it up. `Z_woofer` doubles as the tuning check
of the build guide's section 13: with no crossover connected, it shows the woofer-alone shape, two peaks near 19 and
45 Hz with the dip between them at 29.4 Hz.

For the second speaker, measure `Z_woofer`, `Z_mid`, `Z_tweeter` and the three `FF_..._0` only, to show that the pair
matches.

## 6. The off-axis positions

Move the microphone, not the speaker. Keep the string taut from the dome's centre to the microphone's tip, 1.00 m.

**Horizontal**, to the right seen from the front, the microphone at 941 mm (the same as M0). Measured on the floor
from the point under the dome:

| Angle | `h10` | `h20` | `h30` | `h45` | `h60` | `h90` |
|-------|-------|-------|-------|-------|-------|-------|
| sideways from the axis line | 174 | 342 | 500 | 707 | 866 | 1000 |
| forward along the axis line | 985 | 940 | 866 | 707 | 500 | 0 |

Then one check of the other side: `h-45`, 707 to the left. If it matches `h45` within about 1 dB, the head is
symmetric and one side is enough.

**Vertical**, straight in front, the microphone raised or lowered on the arc. The angles count from the tilted axis,
upward positive:

| Angle | `v30` | `v20` | `v10` | `v-10` | `v-20` | `v-30` |
|-------|-------|-------|-------|--------|--------|--------|
| microphone height above the floor | 1436 | 1281 | 1114 | 767 | 597 | 437 |
| forward from the dome | 848 | 927 | 978 | 990 | 951 | 883 |

## 7. What to send

1. The REW session, saved as one `.mdat` file.
2. Every measurement's impulse response as a WAV file (REW: File, Export, impulse response as WAV), 32-bit, with
   normalising turned off so that the levels between measurements are kept. The file name is the measurement's name.
3. The impedances as text (REW: File, Export, measurement as text), named `Z_mid.txt` and so on.
4. A notes file: the date; the microphone, interface and amplifier; the volts read in section 3; the tweeter
   capacitor's printed value; the room's size and the speaker's distance to the nearest walls; the radiators' weights
   as fitted; the box's built height and the angle it leans at on the baffle; anything that went wrong.

Put them in one folder and give me its path, as with the SICA files. The gating, the near-field merge and the refit are
done on this side, from the impulse responses.

## 8. After the refit

The refit gives the final parts list and the boards. Then: buy the parts (build guide, section 2), print and wire the
boards (10.1), and measure once more at M0 and at the posts with the crossover in place. The refit's prediction for that
measurement comes with it, so the two can be laid over each other. Keep test tones short: a long loud sine overloads the
tweeter's 20 W series resistor near 10 kHz and heats the compensation resistor near 51 Hz (README, open points).

## Sources

- REW's help, "Making Measurements": the loopback and acoustic timing references and how each treats the time of
  flight. <https://www.roomeqwizard.com/help/help_en-GB/html/makingmeasurements.html>
- D. B. Keele Jr., "Low-Frequency Loudspeaker Assessment by Nearfield Sound-Pressure Measurement", JAES 22(3), 1974:
  the near-field measurement and its upper limit.
- The practice of DIY crossover designers on diyAudio: near field 5-10 mm from the cone, far field at about 1 m on the
  tweeter's axis at one fixed amplifier gain, loopback for time-aligned files.
  <https://www.diyaudio.com/community/threads/vituixcad.307910/>
