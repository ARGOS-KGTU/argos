"""Case Western Reserve University (CWRU) rulman verisi okuyucusu.

CWRU .mat dosyalarında kanallar ``X097_DE_time``, ``X097_FE_time``,
``X097_BA_time`` ve devir ``X097RPM`` gibi anahtarlarla saklanır. Kayıt numarası
dosyadan dosyaya değişir, bazı dosyalarda birden fazla numara bulunur (ör. 99.mat
içinde X098 ve X099). Örnekleme hızı dosyada yazmaz: hangi gruptan indirildiğine
göre 12 kHz ya da 48 kHz'dir.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
from scipy.io import loadmat

from argos.io.recording import Recording

_CHANNEL_KEY = re.compile(r"^X(\d+)_(DE|FE|BA)_time$")
_RPM_KEY = re.compile(r"^X(\d+)RPM$")
CHANNELS = ("DE", "FE", "BA")


def load_cwru(
    path: str | Path,
    channel: str = "DE",
    fs: float = 12_000,
    rpm: float | None = None,
) -> Recording:
    """Bir CWRU .mat dosyasını okur.

    Args:
        path: .mat dosyası.
        channel: "DE" (tahrik tarafı), "FE" (fan tarafı) ya da "BA" (taban).
        fs: Örnekleme hızı. 12k grupları için 12000, 48k grupları için 48000.
        rpm: Dosyadaki devri ezmek için; verilmezse dosyadan okunur.
    """
    path = Path(path)
    channel = channel.upper()
    if channel not in CHANNELS:
        raise ValueError(f"channel {CHANNELS} içinden biri olmalı, gelen: {channel}")

    mat = loadmat(path)
    found: dict[str, dict[str, str]] = {}  # kayıt no -> kanal -> anahtar
    for key in mat:
        m = _CHANNEL_KEY.match(key)
        if m:
            found.setdefault(m.group(1), {})[m.group(2)] = key
    if not found:
        raise ValueError(f"{path.name}: CWRU kanal anahtarı bulunamadı ({sorted(mat)})")

    record = _pick_record(path, found, channel)
    if channel not in found[record]:
        raise ValueError(f"{path.name}: X{record} kaydında {channel} kanalı yok")

    signal = np.asarray(mat[found[record][channel]], dtype=float).ravel()

    if rpm is None:
        rpm = _read_rpm(mat, record)

    return Recording(
        signal=signal,
        fs=float(fs),
        rpm=rpm,
        meta={"source": "CWRU", "file": path.name, "record": record, "channel": channel},
    )


def _pick_record(path: Path, found: dict[str, dict[str, str]], channel: str) -> str:
    """Birden fazla kayıt numarası varsa dosya adıyla eşleşeni seçer."""
    if len(found) == 1:
        return next(iter(found))
    stem_digits = re.sub(r"\D", "", path.stem)
    for record in found:
        if stem_digits and int(record) == int(stem_digits):
            return record
    with_channel = sorted(r for r in found if channel in found[r])
    if with_channel:
        return with_channel[0]
    return sorted(found)[0]


def _read_rpm(mat: dict, record: str) -> float | None:
    rpm_keys = {m.group(1): k for k in mat if (m := _RPM_KEY.match(k))}
    key = rpm_keys.get(record) or (next(iter(rpm_keys.values())) if rpm_keys else None)
    if key is None:
        return None
    return float(np.asarray(mat[key]).ravel()[0])
