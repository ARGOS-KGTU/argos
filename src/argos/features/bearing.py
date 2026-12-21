"""Rulman geometrisi ve karakteristik arıza frekansları."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class BearingGeometry:
    """Rulman geometrisi. Çaplar aynı birimde olmalı (mm ya da inç fark etmez)."""

    name: str
    n_balls: int
    d_ball: float
    d_pitch: float
    contact_angle_deg: float = 0.0


# CWRU tahrik tarafı: SKF 6205-2RS JEM (CWRU sitesindeki ölçüler, inç)
CWRU_DE_6205 = BearingGeometry("6205-2RS (CWRU DE)", n_balls=9, d_ball=0.3126, d_pitch=1.537)

# CWRU fan tarafı: SKF 6203-2RS JEM (inç)
CWRU_FE_6203 = BearingGeometry("6203-2RS (CWRU FE)", n_balls=8, d_ball=0.2656, d_pitch=1.122)

# Paderborn: 6203 (Lessmeier ve ark. 2016, mm)
PADERBORN_6203 = BearingGeometry("6203 (Paderborn)", n_balls=8, d_ball=6.75, d_pitch=28.55)


def fault_frequencies(fr: float, bearing: BearingGeometry) -> dict[str, float]:
    """Mil dönüş frekansı ``fr`` (Hz) için arıza frekansları (Hz).

    - ftf:  kafes (fundamental train frequency)
    - bpfo: dış bilezik (ball pass frequency, outer)
    - bpfi: iç bilezik (ball pass frequency, inner)
    - bsf:  bilyenin kendi ekseni etrafında dönüş frekansı

    Not: Bilye hasarı her dönüşte iki bileziğe de çarptığı için titreşimde
    çoğunlukla ``2 × bsf`` görülür. CWRU sitesindeki tabloda "BSF" olarak
    verilen 4,7135 × fr değeri de bu 2 × bsf değeridir.
    """
    r = bearing.d_ball / bearing.d_pitch * math.cos(math.radians(bearing.contact_angle_deg))
    n = bearing.n_balls
    return {
        "ftf": fr / 2.0 * (1.0 - r),
        "bpfo": n * fr / 2.0 * (1.0 - r),
        "bpfi": n * fr / 2.0 * (1.0 + r),
        "bsf": bearing.d_pitch / (2.0 * bearing.d_ball) * fr * (1.0 - r**2),
    }
