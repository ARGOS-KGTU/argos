# ARGOS

Titreşim tabanlı rulman arıza teşhisi ve kestirimci bakım. Bitirme projesi.

## Kurulum

[uv](https://docs.astral.sh/uv/) kullanıyoruz. uv doğru Python sürümünü (3.12) kendisi indirir.

```bash
# uv kurulumu (bir kez)
# Windows:  winget install astral-sh.uv
# macOS/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh

uv sync                      # ortam + bağımlılıklar
uv sync --group notebook     # Jupyter ve matplotlib de gerekiyorsa
```

## Sık kullanılan komutlar

```bash
uv run pytest                # testler
uv run ruff check .          # lint
uv run ruff format .         # biçimlendirme
uv run jupyter lab           # not defterleri (notebook grubu gerekli)
uv add <paket>               # yeni bağımlılık
```

Aynı kontroller her push ve PR'da GitHub Actions'ta çalışır (`.github/workflows/ci.yml`).

## Kullanım

```python
from argos.io import load_cwru
from argos.preprocessing import window_seconds
from argos.features import CWRU_DE_6205, extract_features

rec = load_cwru("data/raw/cwru/105.mat")  # 12 kHz, tahrik tarafı
windows = window_seconds(rec.signal, rec.fs, seconds=1.0, overlap=0.5)
df = extract_features(windows, rec.fs, fr=rec.fr, bearing=CWRU_DE_6205, envelope_band=(2000, 5000))
```

Paderborn için `load_paderborn("data/raw/paderborn/K001/N15_M07_F10_K001_1.mat")` kullanılır. Kayıt
etiketi ve çalışma koşulu `rec.meta` içindedir.

Öznitelikler (bkz. `src/argos/features/`):

| Grup | Öznitelikler |
| --- | --- |
| Zaman (11) | mean, std, rms, peak, peak_to_peak, kurtosis, skewness, crest/shape/impulse/clearance faktörleri |
| Frekans (3 + n_bands) | spectral_centroid, spectral_spread, dominant_freq, band_energy_0..7 |
| Zarf (3, `fr` verilirse) | env_bpfo, env_bpfi, env_bsf (ilk 2 harmonik) |

**Kural:** Eğitimde ve canlı akış servisinde aynı `extract_features` fonksiyonu kullanılır. Ön işleme
kodu kopyalanmaz.

## Klasör yapısı

```
src/argos/        ortak paket (io, preprocessing, features)
tests/            birim testleri (gerçek veri gerektirmez)
data/             yalnızca README; ham veri ortak sürücüde, git'e girmez
notebooks/        keşif ve grafikler
scripts/          folds.json, sınıf atama, istatistik betikleri
docker/           Mosquitto + InfluxDB + Grafana
services/         akış işleme servisi
firmware/         ESP32
docs/             tasarım ve donanım belgeleri
```

## Katkı kuralları

- `main` dalına doğrudan push yapılmaz. Her görev için dal açın (ör. `yasin/paderborn-rf`) ve PR açın.
- PR birleşmeden önce CI yeşil olmalı ve alan sahibi onaylamalı.
- Ham veri, `.mat` dosyaları ve büyük çıktılar commit edilmez.
