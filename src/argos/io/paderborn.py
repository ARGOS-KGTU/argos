"""Paderborn Üniversitesi (KAt) rulman verisi okuyucusu.

Dosya adı çalışma koşulunu ve rulmanı kodlar: ``N15_M07_F10_K001_1.mat``

- N15: 1500 dev/dk (N09: 900)
- M07: yük torku 0,7 Nm (M01: 0,1)
- F10: radyal kuvvet 1000 N (F04: 400)
- K001: rulman kodu (K0xx sağlam, KAxx dış bilezik, KIxx iç bilezik, KBxx karma)
- 1: aynı koşuldaki ölçüm numarası (1–20)

.mat içindeki değişken dosya adıyla aynıdır. ``Y`` alanı kanal dizisidir;
titreşim kanalı ``vibration_1`` adındadır ve 64 kHz örneklenmiştir.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import loadmat

from argos.io.recording import Recording

FS_VIBRATION = 64_000

_NAME = re.compile(r"^N(\d{2})_M(\d{2})_F(\d{2})_(K[A-Z0-9]\d+)_(\d+)$")

# Rulman kodu öneki -> sınıf. Ali'nin data/README tablosuyla tutarlı tutulmalı.
DEFAULT_CLASS_PREFIXES = {
    "K0": "healthy",
    "KI": "inner",
    "KA": "outer",
    "KB": "combined",
}


def parse_name(name: str) -> dict[str, Any]:
    """Paderborn dosya adını çalışma koşullarına ayırır.

    >>> parse_name("N15_M07_F10_K001_1")["rpm"]
    1500
    """
    stem = Path(name).stem
    m = _NAME.match(stem)
    if not m:
        raise ValueError(f"Paderborn dosya adı biçimi tanınmadı: {name}")
    n, mm, f, bearing, meas = m.groups()
    return {
        "rpm": int(n) * 100,
        "torque_nm": int(mm) / 10.0,
        "radial_force_n": int(f) * 100,
        "condition": f"N{n}_M{mm}_F{f}",
        "bearing": bearing,
        "measurement": int(meas),
    }


def paderborn_class(bearing: str, prefixes: dict[str, str] | None = None) -> str:
    """Rulman kodundan (ör. "KI04") sınıf etiketi üretir."""
    prefixes = DEFAULT_CLASS_PREFIXES if prefixes is None else prefixes
    for prefix, label in prefixes.items():
        if bearing.upper().startswith(prefix):
            return label
    raise ValueError(f"Rulman kodu için sınıf bulunamadı: {bearing}")


def load_paderborn(
    path: str | Path,
    channel: str = "vibration_1",
    fs: float = FS_VIBRATION,
    class_prefixes: dict[str, str] | None = None,
) -> Recording:
    """Bir Paderborn .mat dosyasından tek kanalı okur."""
    path = Path(path)
    info = parse_name(path.stem)

    mat = loadmat(path, squeeze_me=True, struct_as_record=False)
    var = mat.get(path.stem)
    if var is None:  # değişken adı dosya adından farklıysa ilk veri değişkenini al
        data_keys = [k for k in mat if not k.startswith("__")]
        if not data_keys:
            raise ValueError(f"{path.name}: veri değişkeni yok")
        var = mat[data_keys[0]]

    channels = np.atleast_1d(var.Y)
    names = [str(ch.Name) for ch in channels]
    if channel not in names:
        raise ValueError(f"{path.name}: {channel} kanalı yok, mevcut: {names}")
    signal = np.asarray(channels[names.index(channel)].Data, dtype=float).ravel()

    return Recording(
        signal=signal,
        fs=float(fs),
        rpm=float(info["rpm"]),
        meta={
            "source": "Paderborn",
            "file": path.name,
            "channel": channel,
            "label": paderborn_class(info["bearing"], class_prefixes),
            **info,
        },
    )
