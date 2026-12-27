# Measuring before the crossover is bought

The crossover in this repository is fitted to the makers' published curves. Two things in it are guesses: what the
printed head does to the coax's sound (simulated, and in the fit since 2026-12-25, but not measured), and the tweeter's
timing against the mid (SICA's files carry no phase). With the parts as listed, a tweeter 50-100 µs earlier than modelled,
which the driver's construction suggests, opens a 2-8 dB dip between 5 and 7 kHz; one 40-65 µs later, a 5-14 dB dip near
4 kHz (`docs/sound-design.md`, section 6). This page says how to measure the built
speaker, without its crossover, so that the crossover can be refitted to the real thing. Buy the crossover parts and
print the board only after that refit.

What you send back: one folder of files (named below) and a short notes file. The refit is done in this project's own
model, as before (no VituixCAD). It keeps the mid-to-tweeter crossing at 3 kHz or above (the owner's decision of 2026-12-24),
the woofer's single series resistor (2026-12-27), and the load above 3.2 Ω, the least a 4 Ω speaker may show.

## 1. What has to be built first

Everything except the crossover board (build guide, the order at its start, steps 1 to 6): the box glued up round
its dry right side, sealed and lined, its corners cut; the radiators with their 35 g weights; the woofer; the head on the box with the coax in it;
the coax's two cords through the cable guides into the top compartment; the feet on and the 4° tilt set. The board
goes in after the refit, through the open right side.

**The right side is not glued yet.** It is screwed on with the 16 of its screws that the feet and the head leave
reachable, M4 machine screws turned by hand into threaded inserts set after the dry fit, and its four seams are
taped on the outside (build guide, 10.4, which says why the top's and the bottom's three stay out). It goes on once
and stays on for the whole session. Before measuring, check that it is tight (build guide, section 8, which also says
what to do if it is not): an impedance sweep, the side taken off and screwed and taped on again, a second sweep; the
two must agree within 0.5 Hz at both peaks (near 21.5 and 41 Hz) and within 5 % in their height. A loose or leaking side
shifts the radiators' tuning, and the files would not show the speaker that will be glued.

**The temporary pair.** A pair of wires, red and black, runs from the binding posts up through both braces' wire holes
into the top compartment (build guide, 10.2). Join it to one driver at a time with lever connectors (WAGO 221 or
similar), through the woofer's cut-out: the woofer's short leads, the coax pair marked W (the mid), or the pair marked
T (the tweeter). Always the driver's + to the red wire, the red post: the refit reads each driver's polarity from these
files. Twist the leads of the drivers not being measured together, so that they do not sing along. Swapping means
taking the woofer out (eight M4 screws into T-nuts), so measure in this order: mid, tweeter, woofer last, and the
woofer then stays in.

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
back 4°, the axis rises: the microphone's tip is 975 mm above the floor (the dome is at 905) and 998 mm in front of the
dome. Point the microphone at the dome.

At 1 m the floor's reflection arrives 3.3 ms after the direct sound, so a far-field measurement is clean above about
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
of the build guide's section 13: with no crossover connected, it shows the woofer-alone shape, two peaks near 21.5 and
41 Hz (34 to 37 Ω) with the dip between them at 29.4 Hz, the box's tuning.

For the second speaker, measure `Z_woofer`, `Z_mid`, `Z_tweeter` and the three `FF_..._0` only, to show that the pair
matches.

## 6. The off-axis positions

Move the microphone, not the speaker. Keep the string taut from the dome's centre to the microphone's tip, 1.00 m.

**Horizontal**, to the right seen from the front, the microphone at 975 mm (the same as M0). Measured on the floor
from the point under the dome:

| Angle | `h10` | `h20` | `h30` | `h45` | `h60` | `h90` |
|-------|-------|-------|-------|-------|-------|-------|
| sideways from the axis line | 173 | 341 | 499 | 705 | 864 | 998 |
| forward along the axis line | 982 | 937 | 864 | 705 | 499 | 0 |

Then one check of the other side: `h-45`, 705 to the left. If it matches `h45` within about 1 dB, the head is
symmetric and one side is enough.

**Vertical**, straight in front, the microphone raised or lowered on the arc. The angles count from the tilted axis,
upward positive:

| Angle | `v30` | `v20` | `v10` | `v-10` | `v-20` | `v-30` |
|-------|-------|-------|-------|--------|--------|--------|
| microphone height above the floor | 1465 | 1312 | 1147 | 801 | 630 | 467 |
| forward from the dome | 829 | 914 | 970 | 995 | 961 | 899 |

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

The refit gives the final parts list and the board. Then (build guide, sections 10.1 to 10.6):

1. Buy the parts (build guide, section 2), and print and wire the board.
2. Take the right side off, put the board in through the open side on its six feet, with Rw's plate and the wiring.
3. Screw the side on dry again, its seams taped, and check the finished speaker before anything is glued: the battery
   check, the impedance at the posts (`Z_speaker`) and a sweep at M0 (`FF_speaker_0`) with the crossover in place, the
   polarity, and a short listen. The refit's prediction for these comes with it, so the two can be laid over each
   other. A wiring fault can still be reached now, and never after the glue.
4. Only when they match, glue the side for good with slow epoxy, and check the box for leaks again.

Keep test tones short, and never above the ceiling for test tones and sweeps: **15.5 V rms on the binding posts, a
60 W sine into 4 ohm**, for any sweep or tone (the multimeter, AC volts, tells). The speaker's 120 W rating is for pink
noise, whose power the crossover spreads over the three drivers; a steady sine puts all of it into one frequency. Up
to 15.5 V every crossover part stays inside its rating, even under a steady sine; above it the tweeter's 20 W series
resistor is overloaded first (100 W, 20 V, puts 22 W into it near 13 kHz), and then the woofer's 50 W series resistor Rw, which
heats most near 73 Hz (30 W at the ceiling; README, open points). The sweeps above, at about 2 V, are far below it.

## Sources

- REW's help, "Making Measurements": the loopback and acoustic timing references and how each treats the time of
  flight. <https://www.roomeqwizard.com/help/help_en-GB/html/makingmeasurements.html>
- D. B. Keele Jr., "Low-Frequency Loudspeaker Assessment by Nearfield Sound-Pressure Measurement", JAES 22(3), 1974:
  the near-field measurement and its upper limit.
- The practice of DIY crossover designers on diyAudio: near field 5-10 mm from the cone, far field at about 1 m on the
  tweeter's axis at one fixed amplifier gain, loopback for time-aligned files.
  <https://www.diyaudio.com/community/threads/vituixcad.307910/>
