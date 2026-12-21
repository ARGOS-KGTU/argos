"""Zarf analizi: bant geçiren süzgeç → Hilbert zarfı → zarf spektrumu."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.signal import butter, hilbert, sosfiltfilt

from argos.features.frequency import amplitude_spectrum


def bandpass(windows: ArrayLike, fs: float, low: float, high: float, order: int = 4) -> NDArray:
    """Sıfır fazlı Butterworth bant geçiren süzgeç (son eksen boyunca)."""
    nyquist = fs / 2.0
    if not 0 < low < high < nyquist:
        raise ValueError(f"Bant 0 < low < high < {nyquist} olmalı, gelen: ({low}, {high})")
    sos = butter(order, [low, high], btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, np.asarray(windows, dtype=float), axis=-1)


def envelope(windows: ArrayLike, fs: float, band: tuple[float, float] | None = None) -> NDArray:
    """Sinyalin zarfı. ``band`` verilirse önce o banda süzülür."""
    x = np.asarray(windows, dtype=float)
    if band is not None:
        x = bandpass(x, fs, *band)
    x = x - x.mean(axis=-1, keepdims=True)
    return np.abs(hilbert(x, axis=-1))


def envelope_spectrum(
    windows: ArrayLike, fs: float, band: tuple[float, float] | None = None
) -> tuple[NDArray, NDArray]:
    """Zarfın genlik spektrumu: ``(freqs, amp)``."""
    return amplitude_spectrum(envelope(windows, fs, band), fs)


def peak_near(freqs: NDArray, amp: NDArray, target: float, tol: float) -> NDArray:
    """``target ± tol`` aralığındaki en büyük genlik. Aralıkta bin yoksa 0 döner."""
    mask = np.abs(freqs - target) <= tol
    if not mask.any():
        return np.zeros(amp.shape[:-1])
    return amp[..., mask].max(axis=-1)


def fault_amplitudes(
    freqs: NDArray,
    amp: NDArray,
    targets: dict[str, float],
    harmonics: int = 2,
    rel_tol: float = 0.03,
) -> dict[str, NDArray]:
    """Her arıza frekansı ve ilk ``harmonics`` katındaki tepe genliklerinin toplamı.

    Kayma ve devir ölçüm hatası nedeniyle gerçek tepe hesaplanan frekanstan biraz
    sapar. Arama toleransı, frekansın ``rel_tol`` katı ile 2 frekans adımının
    büyüğüdür.
    """
    df = freqs[1] - freqs[0]
    out: dict[str, NDArray] = {}
    for name, f0 in targets.items():
        total = np.zeros(amp.shape[:-1])
        for k in range(1, harmonics + 1):
            fk = k * f0
            total = total + peak_near(freqs, amp, fk, max(rel_tol * fk, 2 * df))
        out[f"env_{name}"] = total
    return out
