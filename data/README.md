# Veri

Ham veri git'e **girmez**. Ortak sürücüden indirip aşağıdaki yapıda `data/raw/` altına koyun
(`.gitignore` bu klasörü dışarıda tutar):

```
data/raw/
├─ cwru/          # ör. 97.mat (sağlam), 105.mat (iç bilezik 0,007")
└─ paderborn/
   ├─ K001/       # her rulman kendi klasöründe, içinde N15_M07_F10_K001_1.mat ...
   ├─ KA04/
   └─ KI04/
```

## CWRU

- Kaynak: Case Western Reserve University Bearing Data Center.
- 12k tahrik tarafı grubu `load_cwru(path, fs=12000)`, 48k grubu `fs=48000` ile okunur.
- Tahrik tarafı rulmanı 6205-2RS (`CWRU_DE_6205`).

## Paderborn

- Kaynak: Paderborn Üniversitesi KAt-DataCenter.
- Titreşim kanalı `vibration_1`, 64 kHz.
- Rulman tipi 6203 (`PADERBORN_6203`).

### Rulman – sınıf – yük tablosu (Ali dolduracak)

1.500 dev/dk'daki 3 yük koşulu:

| Koşul | Tork (Nm) | Radyal kuvvet (N) |
| --- | --- | --- |
| N15_M07_F10 | 0,7 | 1000 |
| N15_M01_F10 | 0,1 | 1000 |
| N15_M07_F04 | 0,7 | 400 |

| Rulman kodu | Sınıf | Hasar türü (yapay / gerçek) | Not |
| --- | --- | --- | --- |
| K001 | sağlam | – | |
| ... | | | |
