# SB Acoustics SB23MFCL45-4: what the model takes, and from where

The owner's woofer since 2026-12-27 (SB23CACS45-4 until then).

| What | From |
|---|---|
| T/S values, Xmax, rated power | `datasheets/SB23MFCL45-4_sbacoustics.pdf`, REV.5 (04.05.2026), sha256 `2a0e1804c4e45da2cf20e45d0bf7f297fe49e6296f8c389d5269d7fae8912241`, from https://sbacoustics.com/uploads/productdatasheet/8%20inch%20SB23MFCL45-4-1.pdf (2026-12-27) |
| `SB23MFCL45-4_traced.frd`, `SB23MFCL45-4_traced.zma` | the chart in that sheet, read by `analysis/sb23mfcl45_trace.py`: on axis, IEC baffle, 2.83 V / 1 m; magnitudes only (the phase column is 0); the response to 6 kHz (above, it falls through the impedance line; the model holds its last value there, 40 dB and more below the speaker) |
| Motor depth, basket, magnet | SB's 3D model, https://sbacoustics.com/uploads/3dmodels/SB23MFCL45.step (sha256 `e80c3e54a26a3361b46620737d109044d6097f5ffcb13f5ce06e5da34e69997a`, not kept here), read as text: the circles of the surfaces of revolution |

SB's product page lists no measured `.frd` or `.zma` files for this woofer (looked at 2026-12-27).

- **Below 500 Hz the response ripples** by about +-2 dB where the impedance is smooth: the measurement's, as on the
  SB23CACS45-4. `system.py` uses the T/S model there.
- **The voice coil:** Re + one resonance + K (jw/6283)^n fitted to the traced impedance from 60 Hz to 5 kHz. Only K and n
  are used, with the sheet's Re.
- **How the level is set** (`system.merged_response`): the T/S model with the sheet's plain Le, moved to meet SB's
  response at 400-700 Hz. The measured coil is NOT used for the level: it costs this woofer 5 dB at 500 Hz in the model
  where SB's curve falls about 2, so matching there would have put the bass 2.5 to 4 dB too high. With the plain Le the
  model follows SB's curve within 0.5 dB on average from 100 to 700 Hz, and needs the same small correction for both
  woofers. The measured coil does set the load the crossover sees.
