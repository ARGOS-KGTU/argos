import numpy as np
import pytest

from argos.features import CWRU_DE_6205, extract_features, fault_frequencies
from argos.features.envelope import envelope_spectrum
from argos.features.frequency import amplitude_spectrum, frequency_features
from argos.features.time_domain import time_features

FS = 12_000


def _sine(freq, amp=1.0, seconds=1.0, fs=FS):
    t = np.arange(int(fs * seconds)) / fs
    return amp * np.sin(2 * np.pi * freq * t)


def _impulse_train(rate, fs=FS, seconds=1.0, carrier=3000.0, decay=800.0, noise=0.05, seed=0):
    """Saniyede ``rate`` kez çarpıp ``carrier`` Hz'de çınlayan sönümlü darbe dizisi."""
    rng = np.random.default_rng(seed)
    n = int(fs * seconds)
    t = np.arange(n) / fs
    x = np.zeros(n)
    for t0 in np.arange(0, seconds, 1.0 / rate):
        mask = t >= t0
        dt = t[mask] - t0
        x[mask] += np.exp(-decay * dt) * np.sin(2 * np.pi * carrier * dt)
    return x + noise * rng.standard_normal(n)


# --- zaman alanı ---


def test_sinusun_rms_ve_tepe_faktoru():
    f = time_features(_sine(50, amp=2.0))
    assert f["rms"] == pytest.approx(2.0 / np.sqrt(2), rel=1e-3)
    assert f["peak"] == pytest.approx(2.0, rel=1e-3)
    assert f["crest_factor"] == pytest.approx(np.sqrt(2), rel=1e-3)
    assert f["mean"] == pytest.approx(0.0, abs=1e-9)


def test_gauss_gurultunun_basikligi_3():
    x = np.random.default_rng(1).standard_normal(200_000)
    f = time_features(x)
    assert f["kurtosis"] == pytest.approx(3.0, abs=0.05)
    assert f["skewness"] == pytest.approx(0.0, abs=0.05)


def test_darbeli_sinyalin_basikligi_yuksek():
    f = time_features(_impulse_train(135))
    assert f["kurtosis"] > 5


def test_sabit_sinyal_nan_uretmez():
    f = time_features(np.zeros((3, 100)))
    for name, value in f.items():
        assert np.all(np.isfinite(value)), name
    assert np.all(f["std"] == 0)


def test_vektorel_calisir():
    windows = np.stack([_sine(50), _sine(50, amp=3.0)])
    f = time_features(windows)
    assert f["rms"].shape == (2,)
    assert f["rms"][1] == pytest.approx(3 * f["rms"][0])


# --- frekans alanı ---


def test_genlik_spektrumu_sinus_tepesini_bulur():
    freqs, amp = amplitude_spectrum(_sine(250, amp=1.5), FS)
    assert freqs[np.argmax(amp)] == pytest.approx(250)
    assert amp.max() == pytest.approx(1.5, rel=0.02)


def test_frekans_oznitelikleri():
    f = frequency_features(_sine(1000), FS, n_bands=6)
    assert f["dominant_freq"] == pytest.approx(1000)
    assert f["spectral_centroid"] == pytest.approx(1000, rel=0.01)
    bands = np.array([f[f"band_energy_{i}"] for i in range(6)])
    assert bands.sum() == pytest.approx(1.0)
    assert np.argmax(bands) == 1  # 0-6 kHz / 6 -> 1000 Hz ikinci bantta


def test_fmax_nyquisti_asamaz():
    with pytest.raises(ValueError):
        frequency_features(_sine(100), FS, fmax=FS)


# --- rulman frekansları ---


def test_cwru_6205_ariza_carpanlari():
    # CWRU sitesindeki tablo (x fr): BPFI 5.4152, BPFO 3.5848, FTF 0.39828, BSF 4.7135
    ff = fault_frequencies(1.0, CWRU_DE_6205)
    assert ff["bpfi"] == pytest.approx(5.4152, abs=1e-3)
    assert ff["bpfo"] == pytest.approx(3.5848, abs=1e-3)
    assert ff["ftf"] == pytest.approx(0.39828, abs=1e-3)
    assert 2 * ff["bsf"] == pytest.approx(4.7135, abs=1e-3)


def test_1500_devirde_belgedeki_degerler():
    ff = fault_frequencies(25.0, CWRU_DE_6205)
    assert ff["bpfo"] == pytest.approx(90, abs=1)
    assert ff["bpfi"] == pytest.approx(135, abs=1)


# --- zarf ---


def test_zarf_spektrumu_ariza_frekansini_bulur():
    x = _impulse_train(135, carrier=3000)
    freqs, amp = envelope_spectrum(x, FS, band=(2000, 4000))
    search = (freqs > 20) & (freqs < 500)
    peak_freq = freqs[search][np.argmax(amp[search])]
    assert peak_freq == pytest.approx(135, abs=freqs[1] - freqs[0])


# --- extract_features ---


def test_extract_features_tablosu():
    windows = np.stack([_impulse_train(135, seed=s) for s in range(4)])
    df = extract_features(windows, FS, fr=25.0, bearing=CWRU_DE_6205, envelope_band=(2000, 4000))
    assert len(df) == 4
    assert df.shape[1] >= 15
    assert not df.isna().any().any()
    assert {"rms", "kurtosis", "env_bpfi", "env_bpfo", "env_bsf"} <= set(df.columns)


def test_ic_bilezik_darbesi_bpfi_genligini_yukseltir():
    fr = 25.0
    bpfi = fault_frequencies(fr, CWRU_DE_6205)["bpfi"]
    df = extract_features(
        _impulse_train(bpfi), FS, fr=fr, bearing=CWRU_DE_6205, envelope_band=(2000, 4000)
    )
    assert df.loc[0, "env_bpfi"] > 3 * df.loc[0, "env_bpfo"]


def test_tek_pencere_ve_zarfsiz():
    df = extract_features(_sine(100), FS)
    assert len(df) == 1
    assert df.shape[1] == 11 + 3 + 8
    assert not any(c.startswith("env_") for c in df.columns)


def test_fr_var_bearing_yok_hata():
    with pytest.raises(ValueError):
        extract_features(_sine(100), FS, fr=25.0)
