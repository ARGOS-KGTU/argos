# Motor, sürücü ve güç kaynağı: parça listesi taslağı

Hazırlayan: Yasin (gözden geçirecek: Ali) · Taslak, 21 Aralık 2026

Bu belge 2. haftanın "motor, sürücü, güç kaynağı seçimi; tam parça listesi" görevinin taslağıdır. Fiyatlar 21 Aralık 2026'da web aramasında görülen ilan fiyatlarıdır. KDV durumu satıcıya göre değişiyor, ilan tarihleri de belli değil. **Sipariş öncesinde her satıcıdan güncel fiyat ve stok teyit edilmelidir.** Fren ve mekanik parçalar tasarım toplantısında kesinleşecek; burada yalnızca elektrik tarafını etkiledikleri kadarıyla geçiyorlar.

## 1. Gereksinimler

| Gereksinim | Kaynak | Sonuç |
| --- | --- | --- |
| Mil 1.500 dev/dk'da (fr = 25 Hz) sabit dönmeli | Deney tasarımı, Paderborn ile aynı devir | Devir ayarlanabilir olmalı (asenkron motor 50 Hz'de ~1.400 dev/dk döner) |
| İleride farklı devirlerde de deney yapılabilmeli | Genelleme deneyleri | Sürücü ile 0–1.500+ dev/dk ayarı |
| Test yatağında 6205 rulman, 25 mm mil | Rulman kararı | Motor mili ile test mili arasında kaplin (makine) |
| Frenle 3 yük kademesi | Deney tasarımı | Motor gücü fren torkuna göre seçilir (bkz. 2.1) |
| Ölçüm temiz olmalı | H2 (MEMS ve referans karşılaştırması) | Sürücü elektriksel gürültüsü sensör hattından uzak tutulmalı (bkz. 4) |
| Laboratuvarda yalnızca 220 V monofaz priz var (varsayım, teyit edilecek) | Atölye | Monofaz girişli, trifaz çıkışlı sürücü |

## 2. Önerilen yapı

**4 kutuplu, 3 fazlı asenkron motor + 220 V monofaz girişli hız kontrol cihazı (VFD).**

- Asenkron motor ucuzdur, sağlamdır ve titreşim literatüründeki düzeneklerin (CWRU, Paderborn) çoğunda kullanılır.
- 4 kutuplu motor 50 Hz'de yaklaşık 1.390–1.420 dev/dk döner. Sürücü frekansı ~52–54 Hz'e ayarlanarak tam 1.500 dev/dk elde edilir. Gerçek devir, takometre ya da titreşimdeki 1× tepesinden doğrulanır.
- 220 V monofaz girişli sürücü, trifaz çıkışını **220 V** olarak verir. Bu yüzden 220/380 V etiketli motor **üçgen (Δ)** bağlanmalıdır. Montajda kontrol edilecek en önemli bağlantı ayrıntısı budur.

### 2.1 Motor gücü: fren torkuna bağlı

Motorun sürekli verebileceği tork: T ≈ P / ω, 1.500 dev/dk'da ω ≈ 157 rad/s.

| Motor | Sürekli tork (yaklaşık) | Ne zaman |
| --- | --- | --- |
| 0,37 kW (gövde 71, mil 14 mm) | ~2,4 Nm | Yük kademeleri ≤ 2 Nm ise (Paderborn 0,1 ve 0,7 Nm kullanıyor) |
| 0,75 kW (gövde 80, mil 19 mm) | ~4,8 Nm | Daha yüksek fren yükü isteniyorsa |

**Öneri:** 0,37 kW motor ve **0,75 kW sürücü**. Sürücüyü bir boy büyük almak, tasarım toplantısında 0,75 kW motora geçilirse sürücünün değişmemesini sağlar; fiyat farkı küçük.

## 3. Parça listesi

| # | Kalem | Önerilen model | Alternatif | Temel özellik | Fiyat (ilan) | Satıcı | Not |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Motor | Wat (Arçelik) 0,37 kW 1.500 d/d trifaze, B3 ayaklı | Volt 0,37 kW 1.500 d/d B3, 380 V | IP55, alüminyum gövde, 220/380 V | 2.513,60 TL + KDV (3.016,32 TL KDV dahil) | [empodepo](https://www.empodepo.com/urun/0-37-kw-1500-d-d-trifaze-elektrik-motoru) | Sayfada nominal devir 1.390 d/d yazıyor (4 kutup için normal). Etiketin 220/380 V olduğu teyit edilmeli. Alternatif: 5.652,21 TL, [esanayim](https://www.esanayim.com/urun/volt-0-37kw-1500-dv-b3-3faz-motor-380v) |
| 2 | Sürücü (VFD) | Delta VFD007EL21A (0,75 kW, 220 V monofaz giriş) | Delta VFD007EL21W-1 (aynı güç, EMC filtresiz sürüm) | 1 faz 200–240 V giriş, 3 faz çıkış, V/f kontrol, ön panelden frekans ayarı | 4.865,48 TL + KDV ile 6.914,37 TL arası | [otomasyoncu.net](https://www.otomasyoncu.net/urun/0-75-kw-vfd-el-ac-surucu-inverter), [meonotomasyon](https://www.meonotomasyon.com/urun/delta-inverter-surucu-0-75-kw-vfd007el21a-monofaze), [sayhanelektrik](https://www.sayhanelektrik.com/urun/delta-vfd007el21a-hiz-kontrol-cihazi-0-75-kw), [ivedikotomasyon](https://ivedikotomasyon.com/urun/vfd007el21a-075kw-delta-inverter-hiz-kontrol-cihazi-fanli-model) | **Dahili EMC filtreli model tercih edilmeli** (bkz. 4). Satıcılar arasında ~2.000 TL fark var. Schneider ATV12 ve ABB ACS150 için TL fiyatı bulunamadı, distribütörden teklif alınabilir |
| 3 | ESP32 / sensör beslemesi (Wi-Fi ile bağımsız çalışırken) | Raspberry Pi 4 lisanslı adaptör 5 V 3 A USB-C | Okdo 5,1 V 3 A USB-C (592,39 TL KDV dahil) | Fazlasıyla yeterli: ESP32-S3 + 2 MEMS < 0,5 A | 419,87 TL + KDV (503,84 TL KDV dahil) | [robotistan](https://robotistan.com/raspberry-pi-4-uyumlu-guc-adaptoru-5) | USB ile kayıt yapılırken kart bilgisayardan beslenir; bu adaptör yalnızca MQTT/Wi-Fi ile çalışırken gerekir. 3. hafta veri hızı testinde ESP32-S3 dışında kart seçilirse yeniden bakılır |
| 4 | Pano içi 5 V besleme (isteğe bağlı) | Mean Well IRM-15-5 (5 V 3 A, kapalı modül) | – | 85–264 V AC giriş, düşük gürültü, vidalı montaj | ~£9–11 / ~€12–15 (TL fiyatı bulunamadı) | [ozdisan](https://www.ozdisan.com/en/p/ac-dc-converters-606/meanwell-irm-15-05-957209), [RS](https://uk.rs-online.com/web/p/switching-power-supplies/1358935) | Düzenek kalıcı bir panoya alınırsa adaptörün yerine geçer |
| 5 | Acil stop butonu + motor koruma | Mantar acil stop (sürücü STOP/EF girişine) + monofaz sigorta | – | Güvenlik: dönen mil, kaplin | Teklif alınacak (birkaç yüz TL) | Yerel elektrik malzemecisi | Atölye kuralları sorulmalı. Kaplinin üstüne koruyucu kapak makine tarafında |
| 6 | Fren (koşullu) | Tasarım toplantısında karar verilecek | Manyetik toz fren (akımla ayarlı tork) / sürtünmeli fren / vidalı radyal yük | Bkz. açık sorular | Toz fren: yurt dışında ~70–115 USD, 50 Nm sınıfı Türkiye'de ~8.000 TL. Sürtünmeli manyetik fren 5 Nm: 3.648 TL | [eliacik](https://eliacik.com.tr/urun/amf-63-71-5-nm-elk-kapakli-manyetik-fren/), [alibaba](https://turkish.alibaba.com/g/24v-magnetic-powder-brake.html) | 5 Nm sınıfı toz fren Türkiye'de ilan olarak bulunamadı, teklif gerekir. Toz fren seçilirse ayarlı 24 V DC kaynak (0–1 A) da eklenir |
| 7 | Motor kablosu | Ekranlı (blendajlı) 4 × 1,5 mm² motor kablosu, 2–3 m | – | Ekran iki uçtan topraklanır | Teklif alınacak | Yerel elektrik malzemecisi | Sensör kablolarından ayrı güzergâh |

**Tahmini toplam (fren hariç, en ucuz ilanlarla, KDV dahil yaklaşık):** motor ~3.000 TL + sürücü ~5.800–6.900 TL + adaptör ~500 TL + acil stop/kablo ~500–1.000 TL ≈ **10.000–11.500 TL**.

## 4. Ölçüm kalitesi açısından dikkat

- **Sürücü gürültüsü:** VFD, motoru birkaç kHz ile 15 kHz arası anahtarlama (taşıyıcı) frekansıyla sürer. Bu gürültü sensör kablolarına karışırsa, özellikle 25 kHz örnekleyen referans sensörün spektrumunda sahte tepeler oluşur. Önlemler: EMC filtreli sürücü, ekranlı motor kablosu, ortak topraklama, sensör kablolarını motor kablosundan uzak tutmak. Taşıyıcı frekans ilgilenilen bantların dışına ayarlanabilir; ayarlanan değer oturum formuna yazılır.
- **Kontrol kaydı:** Montajdan sonra motor çalışıyorken ama sensör gövdeye yapışık değilken (ya da sürücü açık, motor duruyorken) kısa bir kayıt alınıp spektruma bakılmalı. Böylece elektriksel gürültü mekanik titreşimden ayrılır.
- **Devir doğruluğu:** Arıza frekansları devirle orantılıdır. Devir her oturumda ölçülüp `metadata.csv`'ye yazılmalı. Model öznitelikleri `fr` değerini buradan alır.

## 5. Açık sorular (tasarım toplantısı ve makine desteği için)

1. **Kaplin:** Motor mili 14 mm (gövde 71), test mili 25 mm. Esnek kaplin tipi (çeneli/elastomer ya da körüklü) ve hizalama toleransı ne olacak?
2. **Fren / yük:** Tork mu uygulanacak (toz fren), radyal kuvvet mi (vidalı yükleme), ikisi birden mi? Kademeler kaç Nm ve kaç N? Bu cevap motor gücünü (0,37 ya da 0,75 kW) belirler.
3. **Motor montajı:** Ayaklı (B3) motor plakaya cıvatayla mı bağlanacak, flanşlı (B5) mı gerekir?
4. **Elektrik altyapısı:** Atölyede monofaz 220 V priz ve topraklama var mı? Trifaz varsa 380 V girişli sürücü de seçenek olur.
5. **Referans sensör hattı:** IEPE tipi referans sensör 2–20 mA sabit akımla beslenir ve ≥ 25 kHz örnekleyen bir kayıt kartı ister. Koşullandırıcı ve kayıt kartı bu listeye mi girecek, sensör siparişine mi? (Sorumlu netleştirilmeli.)
