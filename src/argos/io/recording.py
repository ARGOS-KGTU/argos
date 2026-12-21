from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from numpy.typing import NDArray


@dataclass
class Recording:
    """Tek kanallı bir titreşim kaydı.

    Attributes:
        signal: 1B sinyal (float64).
        fs: Örnekleme hızı (Hz).
        rpm: Mil devri (dev/dk); bilinmiyorsa None.
        meta: Kaynağa özgü ek bilgiler (dosya, kanal, yük, rulman kodu, sınıf...).
    """

    signal: NDArray
    fs: float
    rpm: float | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def fr(self) -> float | None:
        """Mil dönüş frekansı (Hz)."""
        return None if self.rpm is None else self.rpm / 60.0

    @property
    def duration(self) -> float:
        """Kayıt süresi (sn)."""
        return self.signal.size / self.fs
