"""Frekans alanı öznitelikleri (FFT tabanlı)."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.signal import get_window

from argos.features.time_domain import _safe_div


def amplitude_spectrum(
    windows: ArrayLike, fs: float, taper: str | None = "hann"
) -> tuple[NDArray, NDArray]:
    """Tek taraflı genlik spektrumu.

    Ortalama (DC) çıkarılır, isteğe bağlı pencere fonksiyonu uygulanır ve
    genlik, saf bir sinüsün tepe genliğini verecek şekilde ölçeklenir.

    Returns:
        ``(freqs, amp)``. ``freqs`` boyutu ``(n_bin,)``, ``amp`` boyutu
        ``(..., n_bin)``.
    """
    x = np.asarray(windows, dtype=float)
    n = x.shape[-1]
    x = x - x.mean(axis=-1, keepdims=True)
    w = get_window(taper, n, fftbins=True) if taper else np.ones(n)
    amp = np.abs(np.fft.rfft(x * w, axis=-1)) * 2.0 / w.sum()
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    return freqs, amp


def frequency_features(
    windows: ArrayLike, fs: float, n_bands: int = 8, fmax: float | None = None
) -> dict[str, NDArray]:
    """Spektral öznitelikler.

    - spectral_centroid: güç ağırlıklı ortalama frekans (Hz)
    - spectral_spread: centroid etrafındaki standart sapma (Hz)
    - dominant_freq: en güçlü bileşenin frekansı (Hz)
    - band_energy_0..n_bands-1: 0–fmax aralığı eşit bantlara bölünür; her bantta
      toplam gücün payı (0–1). Mutlak seviye bilgisi rms'te olduğu için burada
      oran kullanılır.

    Farklı örnekleme hızlarındaki sensörleri (ör. 3 kHz MEMS ile 25 kHz referans)
    aynı bantlarla karşılaştırmak için ``fmax`` ortak bir değere sabitlenebilir.
    """
    freqs, amp = amplitude_spectrum(windows, fs)
    power = amp**2
    total = power.sum(axis=-1)

    centroid = _safe_div((power * freqs).sum(axis=-1), total)
    spread = np.sqrt(_safe_div((power * (freqs - centroid[..., None]) ** 2).sum(axis=-1), total))
    dominant = freqs[np.argmax(power, axis=-1)]

    nyquist = fs / 2.0
    fmax = nyquist if fmax is None else fmax
    if not 0 < fmax <= nyquist:
        raise ValueError(f"fmax (0, {nyquist}] aralığında olmalı")
    edges = np.linspace(0.0, fmax, n_bands + 1)

    out: dict[str, NDArray] = {
        "spectral_centroid": centroid,
        "spectral_spread": spread,
        "dominant_freq": dominant,
    }
    for i in range(n_bands):
        lo, hi = edges[i], edges[i + 1]
        mask = (freqs >= lo) & ((freqs < hi) if i < n_bands - 1 else (freqs <= hi))
        out[f"band_energy_{i}"] = _safe_div(power[..., mask].sum(axis=-1), total)
    return out
