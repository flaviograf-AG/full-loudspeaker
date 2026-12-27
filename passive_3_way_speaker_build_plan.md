# Passive 3-Way Speaker Build Plan
**3D-Printed Flower Coaxial Head + 50L MDF Dual-Passive-Radiator Woofer Cabinet**

> **The first plan, kept as history. Do not build from it:** woofer, radiators, crossover and sizes have changed since. Build from the
> [easy guide](docs/easy-guide.md) and the [full guide](docs/box-build.md).

---

## 1. System Overview & Workshop Constraints
* **Top Section (3D-Printed):** Modified bulbous flower head (`11_part_head`) housing a **5.5" Sica coaxial** (tweeter crossed at ~2.8–3 kHz; mid crossed to woofer at ~220 Hz).
* **Bottom Section (MDF):** **50L airtight cabinet** housing an **8" SB Acoustics SB23NRXS45-4** woofer on the front baffle and **two flush-mounted oval passive radiators** on the rear panel.
* **Crossover:** Passive.
* **Tools Used:** Table saw, handheld router (straight bit, top-bearing pattern/flush-trim bit, 45° chamfer bit, circle-cutting jig), hand saw, and 3D printer (no CNC).

---

## 2. CAD Modifications to the 3D-Printed Flower Head
Adapt `11_part_head` from the original transmission-line design into a self-contained, bolt-on midrange/tweeter pod:

1. **Solid Flat Mounting Pad:**
   * Flatten the underside of the bulb and thicken the contact zone to a solid **8–10 mm flat pad** (do not just slice the thin shell flat).
   * Add **4× M6 clearance holes** arranged in two parallel front-to-back pairs to match the cabinet's slider slots.
2. **Close the Rear Flange (choose one):**
   * **Option A (Easiest Servicing — Recommended):** Keep the existing 8-hole rear flange and captive nut slots, and print a flat **bolt-on rear cover plate** sealed with a 2–3 mm EPDM foam gasket. This gives easy access for damping wool, wiring, and tightening the slider nuts.
   * **Option B (Cleanest Look):** Close the rear of the bulb into a continuous smooth dome in CAD (all internal access happens through the front 5.5" driver opening).
3. **Wiring Exit:**
   * Route the coaxial leads out the rear of the head to dedicated binding posts (or through a single small, silicone/epoxy-potted grommet) so the 50L woofer chamber below remains completely unpierced.
4. **Decoupling Pad:**
   * Cut a **2–3 mm closed-cell EPDM or neoprene foam pad** to match the flat bottom of the head (punched for the 4× M6 bolts) to prevent plastic-on-MDF rattle.

---

## 3. 50L MDF Cabinet Construction & Bracing
Dual passive radiators generate high internal air pressure at low frequencies; the 50L chamber must be **100% airtight**.

1. **Panel Cutting (Table Saw):**
   * Rip matching panel pairs on the same fence setting for flush, gap-free edges.
   * Use **rabbeted butt joints** (router + straight bit, or table saw) or **45° miter joints** (table saw) for strong, self-aligning, airtight seams.
2. **Internal 45° Backing Cleat (for the Deep Front Chamfer):**
   * Rip a solid triangular MDF cleat at 45° on the table saw and glue it along the **inside** of the front-top corner (where the inner top panel meets the front baffle). This guarantees the deep exterior chamfer will never thin out or breach the 50L air seal.
3. **Internal Bracing:**
   * Cut **2–3 window braces** on the table saw and open their centers with the router circle jig.
   * Verify clearance behind the 8" woofer magnet and the full inward excursion of both rear oval passive radiators.
4. **Internal Sealing:**
   * Assemble with generous PVA wood glue (continuous squeeze-out on every joint).
   * Before closing the final panel, run a continuous fillet of **acrylic caulk or MS polymer** along every internal corner seam.

---

## 4. Doubled-Up Top Mount, Captive Sliders & Deep Front Chamfer
Machine **Layer 2** completely *before* gluing it onto the sealed 50L box.

### A. Captive Slider Plate (Layer 2)
1. **Layer 1 (Inner Top Panel):** Solid MDF glued into the 50L box with **zero holes**.
2. **Through-Slots (Layer 2):** Using a straight router bit against a clamped straight-edge, rout **two parallel front-to-back through-slots**:
   * Width: **6.5 mm** (for M6 carriage bolts).
   * Length: **50–60 mm** (provides ±25–30 mm of alignment travel).
   * *Clearance check:* Stop the front end of the slots at least **15–20 mm behind** the top edge of the front chamfer.
3. **Underside Bolt Channels (Layer 2):** Flip Layer 2 over and rout a wider, shallower dado centered on each slot (**18 mm wide × 6–7 mm deep**) so carriage bolt heads sit completely recessed below the glue line.
4. **Drop In Hardware:** Insert **4× M6 carriage bolts** (two per slot, threads pointing upward). The square neck under each head locks into the 6.5 mm slot so it cannot spin when tightening.
5. **Glue Up:** Glue and clamp Layer 2 onto Layer 1, keeping PVA glue strictly out of the underside bolt channels. Slide the bolts back and forth to verify free movement before the glue sets.

### B. Deep 45° Front-Top Chamfer
* **Purpose:** Clears the lower flower petals as the head slides back, minimizes vertical center-to-center distance between the 5.5" coaxial and 8" woofer (better phase & vertical lobing), and breaks up early reflections.
* **Execution (Table Saw):** Tilt the table saw blade to **45°** and bevel the front edge of Layer 2 *before* gluing it down. If the chamfer extends below Layer 2 into Layer 1 and the front baffle, pre-bevel those edges on the table saw to form a continuous 45° plane (or flush-plane/sand them using Layer 2's bevel as a guide).
* **Clearance Checks:**
  * Stop the lower edge of the chamfer at least **10–15 mm above** the 8" woofer's flush-mount rabbet.
  * Verify lower petal clearance at the **rearmost** slider position.
* **Acoustic Damping:** After finishing the cabinet, apply a strip of **3–5 mm wool felt** to the angled chamfer face directly beneath the lower petals.

---

## 5. Driver & Flush-Mount Oval Passive Radiator Cutouts
Complete all recesses, cutouts, and threaded inserts **while the front and rear panels are still flat on the bench**.

### A. 8" Woofer (Front Baffle)
1. Use the router with a **circle-cutting jig** to rout the shallow flush-mount rabbet first (matching flange + gasket thickness).
2. Cut the circular through-hole with the circle jig.
3. Flip the baffle and run a **45° chamfer bit** around the inside rear edge of the cutout for unobstructed airflow.
4. Install **M4/M5 threaded inserts (Rampa)** or **epoxied T-nuts**.

### B. Dual Oval Passive Radiators (Rear Panel — Flush-Mounted)
1. **3D-Print Two Rigid Router Templates (6–8 mm thick)** from the SB Acoustics oval PR datasheet:
   * **Template A (Outer Flange):** Exact outer perimeter + **0.3–0.5 mm radial clearance** for paint/veneer.
   * **Template B (Inner Cutout):** Exact inner cutout opening.
   * Include **X/Y centerline notches** on both templates so they align to the exact same center.
2. **Rout Flush Recesses First:** Clamp Template A to the rear panel (or screw it into the waste area). Use a **top-bearing pattern (flush-trim) bit** set to the PR flange thickness to rout the perimeter, then clear the center freehand.
3. **Cut Inner Through-Holes:**
   * Trace Template B inside the recess, drill a starter hole in the waste, and rough-cut **2–3 mm inside the line** with your hand saw.
   * Clamp Template B aligned to the centerlines and finish the exact oval opening with the top-bearing pattern bit.
4. **Rear Relief & Fasteners:**
   * Run a **45° chamfer bit** around the inside rear edge of both oval cutouts.
   * Install **M4/M5 threaded inserts (Rampa)** or **epoxied T-nuts** around both recesses—passive radiators require repeated removal to add/remove tuning mass weights without stripping MDF or breaking the seal.

---

## 6. Phase & Time Alignment Procedure (Passive Crossover)
1. **Set Up Fixed Timing Reference:**
   * Place the measurement mic at listening height (~1 m on-axis).
   * Measure the 8" SB23 woofer and 5.5" Sica mid separately in REW using a **fixed timing reference** (dual-channel loopback, or acoustic timing reference locked to the Sica tweeter for *both* sweeps).
2. **Slide & Align:**
   * Set the flower head onto the 4× M6 carriage bolts **without nuts** (the bolts act as straight guide rails) with the EPDM pad underneath.
   * Slide the head forward/back to dial in the physical acoustic offset for the cleanest phase tracking through the ~220 Hz crossover region.
3. **Polarity-Flip Verification:**
   * With the passive crossover temporarily breadboarded, invert the polarity of one driver (woofer or mid).
   * Fine-tune the slider position until you measure the **deepest, sharpest null** right at the crossover frequency.
4. **Lock Down:**
   * Mark the exact position on the top panel with a pencil.
   * Open the head once (via the rear cover plate or 5.5" driver cutout), install **fender washers and M6 nyloc nuts**, and torque down evenly onto the EPDM pad.
   * Revert the driver polarity to normal.

---

## 7. Hardware & Materials Checklist
* **Fasteners (Sliders):** 4× M6 carriage bolts (length = Layer 2 thickness + 8–10 mm head pad + washer/nut), 4× M6 fender washers, 4× M6 nyloc nuts.
* **Fasteners (Drivers & PRs):** M4/M5 Rampa threaded inserts (or epoxied T-nuts) + matching machine screws.
* **Sealing & Damping:**
  * 2–3 mm closed-cell EPDM or neoprene foam sheet (head pad + rear cover plate gasket).
  * 3–5 mm wool felt strip (front-top chamfer).
  * PVA wood glue (D3 / Titebond II or III).
  * Acrylic caulk or MS polymer sealant (internal cabinet seams).
  * Silicone or epoxy (potting wire pass-through if used).