"""Sinyali örtüşmeli pencerelere bölme."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def window(signal: ArrayLike, length: int, overlap: float = 0.5) -> NDArray:
    """1B sinyali sabit uzunlukta, örtüşmeli pencerelere böler.

    Sona sığmayan eksik pencere atılır. Dönen dizi kopya değil, sinyale bakan
    salt okunur bir görünümdür. Üzerinde değişiklik yapacaksanız ``.copy()`` alın.

    Args:
        signal: 1B sinyal.
        length: Pencere uzunluğu (örnek sayısı).
        overlap: Örtüşme oranı, [0, 1). 0.5 ise her pencere bir öncekinin
            ikinci yarısıyla başlar.

    Returns:
        ``(n_pencere, length)`` boyutlu dizi.
    """
    x = np.asarray(signal)
    if x.ndim != 1:
        raise ValueError(f"signal 1B olmalı, gelen boyut: {x.shape}")
    if length <= 0:
        raise ValueError("length pozitif olmalı")
    if not 0.0 <= overlap < 1.0:
        raise ValueError("overlap [0, 1) aralığında olmalı")

    step = max(1, int(round(length * (1.0 - overlap))))
    if x.size < length:
        return np.empty((0, length), dtype=x.dtype)
    return np.lib.stride_tricks.sliding_window_view(x, length)[::step]


def window_seconds(signal: ArrayLike, fs: float, seconds: float, overlap: float = 0.5) -> NDArray:
    """Pencere uzunluğunu saniye cinsinden alan :func:`window` sarmalayıcısı."""
    length = int(round(fs * seconds))
    return window(signal, length, overlap)
