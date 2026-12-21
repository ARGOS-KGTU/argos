"""Açık veri setleri için okuyucular.

Örnek::

    from argos.io import load_cwru
    rec = load_cwru("data/raw/cwru/105.mat")
"""

from argos.io.cwru import load_cwru
from argos.io.paderborn import load_paderborn, paderborn_class, parse_name
from argos.io.recording import Recording

__all__ = ["Recording", "load_cwru", "load_paderborn", "paderborn_class", "parse_name"]
