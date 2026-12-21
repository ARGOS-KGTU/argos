"""Zaman alanı öznitelikleri.

Bütün fonksiyonlar son eksen boyunca çalışır: girdi ``(n_pencere, n_örnek)``
ise çıktı ``(n_pencere,)`` olur. Paydası sıfır olan oranlar (ör. sabit sinyal)
NaN yerine 0 döner, böylece modele NaN girmez.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def _safe_div(num: NDArray, den: NDArray) -> NDArray:
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    out = np.zeros(np.broadcast(num, den).shape)
    np.divide(num, den, out=out, where=den > np.finfo(float).tiny)
    return out


def time_features(windows: ArrayLike) -> dict[str, NDArray]:
    """11 zaman alanı özniteliği.

    - mean, std, rms, peak (en büyük mutlak değer), peak_to_peak
    - kurtosis: Pearson tanımı (Gauss gürültü ≈ 3, darbeli sinyalde büyür)
    - skewness
    - crest   = peak / rms
    - shape   = rms / ortalama |x|
    - impulse = peak / ortalama |x|
    - clearance = peak / (ortalama sqrt|x|)^2
    """
    x = np.asarray(windows, dtype=float)
    abs_x = np.abs(x)

    mean = x.mean(axis=-1)
    centered = x - mean[..., None]
    m2 = np.mean(centered**2, axis=-1)
    m3 = np.mean(centered**3, axis=-1)
    m4 = np.mean(centered**4, axis=-1)
    std = np.sqrt(m2)

    rms = np.sqrt(np.mean(x**2, axis=-1))
    peak = abs_x.max(axis=-1)
    mean_abs = abs_x.mean(axis=-1)
    sqrt_mean_sq = np.mean(np.sqrt(abs_x), axis=-1) ** 2

    return {
        "mean": mean,
        "std": std,
        "rms": rms,
        "peak": peak,
        "peak_to_peak": x.max(axis=-1) - x.min(axis=-1),
        "kurtosis": _safe_div(m4, m2**2),
        "skewness": _safe_div(m3, m2**1.5),
        "crest_factor": _safe_div(peak, rms),
        "shape_factor": _safe_div(rms, mean_abs),
        "impulse_factor": _safe_div(peak, mean_abs),
        "clearance_factor": _safe_div(peak, sqrt_mean_sq),
    }
