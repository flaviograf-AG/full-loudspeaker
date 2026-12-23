"""phase_tools.py - phase for curves published as magnitude only.

min_phase: minimum phase by the real cepstrum of the log magnitude (the method VituixCAD and REW use for traced or
magnitude-only curves). Outside the published band the magnitude is continued at fixed dB per octave, or by a model
(tail), so that the transform sees no step.
zmodel / zfit: a lumped free-air impedance (Re + one resonance + K (j w)^n), fitted to a magnitude.

Moved out of sica_trace.py on 2026-12-23, so that sica_measured.py uses the same code (the traced files regenerate byte
for byte). Prior art checked: VituixCAD's and REW's minimum-phase tools (the same cepstrum method; neither scriptable),
scipy.signal.minimum_phase (works on FIR filter taps, not on a sampled magnitude)."""
import numpy as np
from scipy.optimize import least_squares

FSX, NX = 192000.0, 1 << 17
FL = np.arange(NX // 2 + 1) * FSX / NX          # the transform's frequency grid, 0 to 96 kHz, 1.46 Hz apart


def min_phase(fq, db, lo_slope, hi_slope, tail=None):
    """Complex response on FL: the magnitude db (dB) at fq, minimum phase. Below fq[0] and above fq[-1] the magnitude
    continues at lo_slope / hi_slope dB per octave (falling away from the band), or, given tail(f) -> dB, follows that
    model, shifted to meet the data at each end."""
    fq, v = np.asarray(fq, float), np.asarray(db, float)
    d = np.interp(np.log10(np.maximum(FL, 1e-3)), np.log10(fq), v)
    lo, hi = FL < fq[0], FL > fq[-1]
    if tail is None:
        d[lo] = v[0] + lo_slope * np.log2(np.maximum(FL[lo], 0.5) / fq[0]); d[hi] = v[-1] - hi_slope * np.log2(FL[hi] / fq[-1])
    else:
        f_lo = np.maximum(FL[lo], 0.5)
        d[lo] = tail(f_lo) - tail(np.array([fq[0]]))[0] + v[0]
        d[hi] = tail(FL[hi]) - tail(np.array([fq[-1]]))[0] + v[-1]
    ln = d / 20 * np.log(10)
    cep = np.fft.ifft(np.concatenate((ln, ln[-2:0:-1]))).real
    w = np.zeros(NX); w[0] = 1; w[1:NX // 2] = 2; w[NX // 2] = 1
    return np.exp(np.fft.fft(cep * w))[:NX // 2 + 1]


def on(f, H):
    """magnitude (dB) and phase (deg, unwrapped) of a min_phase result at the frequencies f"""
    return np.interp(f, FL, 20 * np.log10(np.abs(H))), np.degrees(np.interp(f, FL, np.unwrap(np.angle(H))))


def zmodel(p, fq):
    Re, Res, Q, fs, K, n = p
    return Re + Res / (1 + 1j * Q * (fq / fs - fs / fq)) + K * (2j * np.pi * fq) ** n


def zfit(fq, z, re0, fs0):
    r = least_squares(lambda p: np.log(np.abs(zmodel(p, fq))) - np.log(z), [re0, 10, 3, fs0, 0.01, 0.7],
                      bounds=([3, 0.1, 0.2, fs0 * 0.7, 1e-6, 0.3], [9, 100, 20, fs0 * 1.3, 1, 1.0]))
    return r.x, 100 * float(np.sqrt(np.mean(r.fun ** 2)))
