"""Öznitelik çıkarımı.

Eğitimde ve canlı akış servisinde **aynı** :func:`extract_features` çağrılır.
Ön işleme farkı, modelin canlıda sessizce yanlış tahmin yapmasının en sık
sebebidir.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike

from argos.features.bearing import (
    CWRU_DE_6205,
    CWRU_FE_6203,
    PADERBORN_6203,
    BearingGeometry,
    fault_frequencies,
)
from argos.features.envelope import envelope_spectrum, fault_amplitudes
from argos.features.frequency import frequency_features
from argos.features.time_domain import time_features

__all__ = [
    "CWRU_DE_6205",
    "CWRU_FE_6203",
    "PADERBORN_6203",
    "BearingGeometry",
    "extract_features",
    "fault_frequencies",
]

# Zarf özniteliklerinde kullanılan arıza frekansları (kafes frekansı genelde zayıf
# ve düşük frekanslı olduğu için dahil edilmez).
ENVELOPE_TARGETS = ("bpfo", "bpfi", "bsf")


def extract_features(
    windows: ArrayLike,
    fs: float,
    fr: float | None = None,
    bearing: BearingGeometry | None = None,
    n_bands: int = 8,
    fmax: float | None = None,
    envelope_band: tuple[float, float] | None = None,
) -> pd.DataFrame:
    """Pencerelerden öznitelik tablosu üretir.

    Args:
        windows: ``(n_pencere, n_örnek)`` ya da tek pencere için 1B dizi.
        fs: Örnekleme hızı (Hz).
        fr: Mil dönüş frekansı (Hz) = dev/dk / 60. Verilirse ``bearing`` de
            verilmeli ve zarf öznitelikleri (env_bpfo, env_bpfi, env_bsf) eklenir.
        bearing: Rulman geometrisi, ör. ``CWRU_DE_6205``.
        n_bands: Spektrumdaki eşit bant sayısı.
        fmax: Bant enerjilerinin üst sınırı (Hz). Varsayılan Nyquist.
        envelope_band: Zarf öncesi bant geçiren süzgeç aralığı (Hz). Verilmezse
            sinyalin tamamının zarfı alınır.

    Returns:
        Her satırı bir pencere olan DataFrame. Sütunlar: 11 zaman alanı +
        3 spektral + ``n_bands`` bant enerjisi (+ 3 zarf) özniteliği.
    """
    x = np.asarray(windows, dtype=float)
    if x.ndim == 1:
        x = x[None, :]
    if x.ndim != 2:
        raise ValueError(f"windows 1B ya da 2B olmalı, gelen boyut: {x.shape}")
    if fr is not None and bearing is None:
        raise ValueError("fr verildiğinde bearing de verilmeli")

    cols: dict[str, np.ndarray] = {}
    cols.update(time_features(x))
    cols.update(frequency_features(x, fs, n_bands=n_bands, fmax=fmax))

    if fr is not None:
        ff = fault_frequencies(fr, bearing)
        freqs, amp = envelope_spectrum(x, fs, band=envelope_band)
        cols.update(fault_amplitudes(freqs, amp, {k: ff[k] for k in ENVELOPE_TARGETS}))

    return pd.DataFrame(cols)
