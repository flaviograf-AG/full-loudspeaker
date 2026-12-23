# SB Acoustics SB23CACS45-4: measured driver files

Kept byte for byte as delivered (git keeps their CRLF line ends: `.gitattributes`).

| File | sha256 | From |
|---|---|---|
| `SB23CACS45-4.frd` | `3a7955f33214d68d76ec409dc391db8312677cee95394f3831aaa18297a314a1` | `8 inch SB23CACS45-4.frd` in the zip below |
| `SB23CACS45-4.zma` | `d338ccc3d9053bd79043c4f61a7511f2c39ceeb0032e0e6cf0c02ed4b0810685` | `8 inch SB23CACS45-4.zma` in the zip below |

The zip: https://sbacoustics.com/uploads/frdzmafiles/8%20inch%20SB23CACS45-4-1.zip (link from the owner, downloaded
2026-12-23; sha256 `22a5b5411da338a5ac2464a5758f62205028e2c0bdaf18f79789ed5a882d115a`). The zip itself is not kept.

What they are:
- `.frd`: on-axis response, 17.6 Hz to 20 kHz, 2.9 Hz apart, dB and measured phase. Per the data sheet
  (`datasheets/SB23CACS45-4_sbacoustics.pdf`, REV.1 04.05.2026): IEC baffle, microphone at 31.6 cm, scaled to
  2.83 V / 1 m. Its level, about 90 dB from 300 Hz to 1 kHz, is the sheet's 90 dB. Its phase is the minimum phase of its
  magnitude plus a 59 us delay, within 0.6 deg rms from 100 Hz to 5 kHz (`tests/test_measured.py`): the time reference
  is not the driver's, so `system.py` uses the minimum phase. The ceramic cone breaks up at about 4 kHz (97.8 dB) and
  8.7 kHz (100.1 dB).
- `.zma`: impedance in free air, 4.4 Hz to 3.3 kHz, ohm and measured phase. A lumped fit gives Re 3.65 ohm,
  Fs 33.6 Hz, Qms 8.1, Qes 0.60 (1 % rms). The sheet's values, "measured on drive units that are broken in", are Re 3.3,
  Fs 23 Hz, Qes 0.35; scaled to the measured unit's stiffer suspension and 0.35 ohm more resistance (test leads, most
  likely) they give Qes 0.57. So this unit was new. `system.py` takes the bass from the sheet and the voice coil's
  behaviour above 100 Hz from this file.
- How `system.py` joins them (`merged_response`): the sheet's T/S model, with this file's voice coil, below 400 Hz; this
  `.frd` above 700 Hz; crossfaded in between, the model raised 0.61 dB to meet the measurement there. Below 500 Hz the
  `.frd` ripples by +-1.5 dB (peaks at 180 and 350 Hz, dips at 238 and 400 Hz) where the `.zma` stays smooth: that is
  the measurement's, not the driver's, so the model is used there.

The 3D model (https://sbacoustics.com/uploads/3dmodels/SB23CACS45.step, from the owner) is for the box design, not
kept here yet.
