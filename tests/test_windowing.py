import numpy as np
import pytest

from argos.preprocessing import window, window_seconds


def test_belgedeki_ornek_239_pencere():
    # 2 dakika x 3 kHz, 1 sn pencere, %50 örtüşme -> 239 pencere
    x = np.zeros(3000 * 120)
    w = window_seconds(x, fs=3000, seconds=1.0, overlap=0.5)
    assert w.shape == (239, 3000)


def test_pencereler_dogru_yerden_baslar():
    x = np.arange(10)
    w = window(x, length=4, overlap=0.5)
    np.testing.assert_array_equal(w, [[0, 1, 2, 3], [2, 3, 4, 5], [4, 5, 6, 7], [6, 7, 8, 9]])


def test_ortusmesiz():
    w = window(np.arange(10), length=3, overlap=0.0)
    np.testing.assert_array_equal(w, [[0, 1, 2], [3, 4, 5], [6, 7, 8]])


def test_kisa_sinyal_bos_doner():
    w = window(np.arange(3), length=5)
    assert w.shape == (0, 5)


@pytest.mark.parametrize(
    ("signal", "length", "overlap"),
    [(np.zeros((2, 10)), 4, 0.5), (np.zeros(10), 0, 0.5), (np.zeros(10), 4, 1.0)],
)
def test_gecersiz_girdi(signal, length, overlap):
    with pytest.raises(ValueError):
        window(signal, length, overlap)
