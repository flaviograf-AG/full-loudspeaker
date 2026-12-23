# SICA 5.5 C 1.5 CP (Z002810): sources

- `rz002810frdandzma.zip`: SICA's measured curves, sent by the owner on 2026-12-23 (kept as delivered; sha256
  `a11d1079783dd30e8105003acbae9a30c019a5afe8873e85bc8418ceb29a02dc`). Four Audio Precision workbooks: woofer and
  tweeter response (dB, 1 W, 1 m, SICA's 8 L vented test box) and both impedances; magnitude only.
  `sica_measured.py` writes `Z002810_{woofer,tweeter}.{frd,zma}` from it, with calculated (minimum) phase.
- `curves.json` and `Z002810_*_traced.*`: read from the data sheet's vector curves by `sica_trace.py`
  (`datasheets/Sica_Z002810_2023.pdf`). The measured files agree with them within 0.3 dB in response; `system.py`
  uses the measured ones since 2026-12-23. `xover.sica_check` (SICA's own crossover) still compares the traced files
  with the traced measurement of that crossover, both from the same sheet.
