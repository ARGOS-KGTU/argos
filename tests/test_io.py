"""Okuyucu testleri: gerçek veri indirmeden, aynı biçimde küçük .mat dosyaları üretilir."""

import numpy as np
import pytest
from scipy.io import savemat

from argos.io import load_cwru, load_paderborn, paderborn_class, parse_name

# --- CWRU ---


def _write_cwru(path, records):
    """records: {kayıt_no: rpm ya da None}"""
    content = {}
    for i, (rec, rpm) in enumerate(records.items()):
        for j, ch in enumerate(("DE", "FE", "BA")):
            content[f"X{rec}_{ch}_time"] = np.full((100, 1), 10 * i + j, dtype=float)
        if rpm is not None:
            content[f"X{rec}RPM"] = np.array([[rpm]])
    savemat(path, content)


def test_cwru_tek_satirla_yuklenir(tmp_path):
    path = tmp_path / "105.mat"
    _write_cwru(path, {"105": 1797})
    rec = load_cwru(path)
    assert rec.signal.shape == (100,)
    assert rec.fs == 12_000
    assert rec.rpm == 1797
    assert rec.fr == pytest.approx(1797 / 60)
    assert rec.meta["record"] == "105"


def test_cwru_kanal_secimi(tmp_path):
    path = tmp_path / "105.mat"
    _write_cwru(path, {"105": 1797})
    assert load_cwru(path, channel="FE").signal[0] == 1
    assert load_cwru(path, channel="ba").signal[0] == 2


def test_cwru_birden_fazla_kayitta_dosya_adi_secilir(tmp_path):
    path = tmp_path / "99.mat"
    _write_cwru(path, {"098": 1750, "099": 1772})
    rec = load_cwru(path)
    assert rec.meta["record"] == "099"
    assert rec.rpm == 1772
    assert rec.signal[0] == 10


def test_cwru_rpm_yoksa_none_ve_ezilebilir(tmp_path):
    path = tmp_path / "200.mat"
    _write_cwru(path, {"200": None})
    assert load_cwru(path).rpm is None
    assert load_cwru(path, rpm=1730).rpm == 1730


def test_cwru_gecersiz_kanal(tmp_path):
    path = tmp_path / "105.mat"
    _write_cwru(path, {"105": 1797})
    with pytest.raises(ValueError):
        load_cwru(path, channel="XX")


# --- Paderborn ---


def _write_paderborn(path, n=640):
    dtype = [("Name", "O"), ("Type", "O"), ("Unit", "O"), ("Raster", "O"), ("Data", "O")]
    y = np.zeros((1, 3), dtype=dtype)
    channels = [
        ("force", np.ones((1, 10))),
        ("phase_current_1", np.ones((1, n))),
        ("vibration_1", np.arange(n, dtype=float)[None, :]),
    ]
    for i, (name, data) in enumerate(channels):
        y[0, i] = (name, "", "", "", data)
    savemat(path, {path.stem: {"Y": y, "Info": "test"}})


def test_parse_name():
    info = parse_name("N09_M01_F04_KA04_17.mat")
    assert info == {
        "rpm": 900,
        "torque_nm": 0.1,
        "radial_force_n": 400,
        "condition": "N09_M01_F04",
        "bearing": "KA04",
        "measurement": 17,
    }


@pytest.mark.parametrize(
    ("code", "label"),
    [("K001", "healthy"), ("KI14", "inner"), ("KA22", "outer"), ("KB23", "combined")],
)
def test_paderborn_sinif(code, label):
    assert paderborn_class(code) == label


def test_paderborn_yukleme(tmp_path):
    path = tmp_path / "N15_M07_F10_KI04_3.mat"
    _write_paderborn(path)
    rec = load_paderborn(path)
    np.testing.assert_array_equal(rec.signal, np.arange(640, dtype=float))
    assert rec.fs == 64_000
    assert rec.rpm == 1500
    assert rec.meta["label"] == "inner"
    assert rec.meta["torque_nm"] == 0.7
    assert rec.meta["radial_force_n"] == 1000
    assert rec.duration == pytest.approx(0.01)


def test_paderborn_olmayan_kanal(tmp_path):
    path = tmp_path / "N15_M07_F10_K001_1.mat"
    _write_paderborn(path)
    with pytest.raises(ValueError, match="vibration_2"):
        load_paderborn(path, channel="vibration_2")


def test_paderborn_gecersiz_ad():
    with pytest.raises(ValueError):
        parse_name("rastgele_dosya.mat")
