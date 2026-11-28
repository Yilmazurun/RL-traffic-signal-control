# Istatistik ciktisi

Bu dosya `analiz/istatistik.py` ile uretilir; elle duzenlemeyin.

## A. Rapordaki 5 tohumlu olcum (egitim talebi, tohum 1-5) – yeniden hesap

Kaynak: `koridor_olcumleri/sonuclar/*_s1..5_travel_times.csv`. Medyan: 500 aracin birlesik medyani (rapordaki ana tablolar). `Tohum medyanlari ort.`: her tohumun medyaninin ortalamasi (rapordaki ablasyon tablosu bu tanimi kullanmisti).

| Yontem | Arac | Ort. koridor (s) | Tohumlar arasi sd | Medyan (birlesik) | Tohum medyanlari ort. | Giris gecikmesi (s) | Toplam (s) | Kalkan mudahalesi / kosu |
|---|---|---|---|---|---|---|---|---|
| Sabit sureli | 500 | 1253.8 | 99.0 | 1203.0 | 1198.8 | 2198.9 | 3452.7 |  |
| Yesil dalga (ofset duzeltilmis) | 500 | 1099.0 | 43.3 | 1069.5 | 1084.5 | 2198.2 | 3297.2 |  |
| DQL | 500 | 1039.6 | 272.2 | 693.0 | 693.8 | 2198.0 | 3237.7 |  |
| DQL + guvenlik katmani | 500 | 677.3 | 14.8 | 671.0 | 673.3 | 2197.7 | 2875.0 | 885 |
| Kalkanli Koridor DQN | 500 | 665.3 | 9.5 | 658.0 | 655.7 | 2200.5 | 2865.8 | 23 |
| Max-Pressure | 500 | 5841.7 | 241.7 | 5507.5 | 5581.4 | 2209.4 | 8051.1 |  |
| Max-Pressure + kalkan | 500 | 1966.6 | 812.3 | 1737.5 | 1860.1 | 2198.6 | 4165.2 | 1683 |
| Sade durum | 500 | 665.6 | 7.4 | 655.5 | 657.7 | 2197.6 | 2863.2 | 260 |
| Kalkansiz | 500 | 717.9 | 17.0 | 683.0 | 685.9 | 2197.7 | 2915.5 | 0 |
| Yalniz bekleme odulu | 500 | 722.5 | 55.8 | 665.0 | 666.4 | 2202.3 | 2924.8 | 1065 |
| Komsusuz | 500 | 878.9 | 290.6 | 777.5 | 836.6 | 2196.9 | 3075.8 | 50 |

Toplam sure, arac bazinda (varis - planlanan kalkis) ortalamasidir; giris gecikmesi ve koridor suresinin ortalamalari tam sayiya yuvarlanmadan toplanirsa ayni degeri verir (ornek: Kalkanli Koridor DQN 2200,45 + 665,34 = 2865,8 ≈ 2866 s).

### A.1 Eslestirilmis farklar (yontem - Kalkanli Koridor DQN, n = 5 tohum)

| Karsilastirma | Ort. fark (s) | %95 GA (s) | p (t) | p (Holm, 4 ablasyon) | p (Wilcoxon) |
|---|---|---|---|---|---|
| Sade durum | +0.3 | [-11.9, +12.5] | 0.953 | 0.953 | 1.000 |
| Kalkansiz | +52.5 | [+29.4, +75.6] | 0.003 | 0.013 | 0.062 |
| Yalniz bekleme odulu | +57.1 | [-5.0, +119.3] | 0.063 | 0.189 | 0.125 |
| Komsusuz | +213.5 | [-149.8, +576.9] | 0.178 | 0.356 | 0.062 |
| DQL + guvenlik katmani | +11.9 | [-6.6, +30.5] | 0.148 | – | 0.312 |

n = 5 ile Wilcoxon testinin ulasabilecegi en kucuk iki yonlu p degeri 0,0625'tir; bu nedenle 5 tohumla Wilcoxon hicbir farki anlamli bulamaz.

## B. Final test protokolu (duzeltilmis talep, test tohumlari 101-110)

### Profil: orta

**Koridor test araclari** (ort. ± tohumlar arasi sd; sureler yalniz varan araclar)

| Yontem | Tohum | Varan | Giris gecikmesi (s) | Agda gecen sure (s) | Toplam sure (s) | Agda sure p95 (s) |
|---|---|---|---|---|---|---|
| Sabit sureli | 6 | 600/600 | 95.4 ± 42.9 | 2570.5 ± 117.0 | 2665.9 ± 139.2 | 3656.3 ± 304.7 |
| Yesil dalga (ofset duzeltilmis) | 6 | 600/600 | 48.9 ± 30.3 | 2492.6 ± 122.6 | 2541.4 ± 146.1 | 3478.6 ± 259.5 |
| Max-Pressure | 5 | 496/500 | 422.9 ± 374.8 | 2450.3 ± 130.0 | 2873.2 ± 384.9 | 4339.8 ± 1410.5 |
| Max-Pressure + kalkan | 4 | 370/400 | 0.5 ± 0.0 | 3235.6 ± 236.1 | 3236.1 ± 236.0 | 6368.1 ± 1248.8 |
| Yalniz kural | 5 | 498/500 | 0.5 ± 0.0 | 4135.2 ± 776.1 | 4135.7 ± 776.1 | 6390.2 ± 1896.7 |
| DQL (egitildigi haliyle) | 5 | 500/500 | 0.5 ± 0.0 | 1756.7 ± 111.6 | 1757.2 ± 111.6 | 2884.6 ± 218.1 |
| DQL + guvenlik katmani | 5 | 499/500 | 0.5 ± 0.0 | 2625.7 ± 498.1 | 2626.2 ± 498.1 | 5073.7 ± 1868.5 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 5 | 492/500 | 0.5 ± 0.0 | 2137.9 ± 613.0 | 2138.4 ± 613.0 | 3995.6 ± 2122.1 |

**Ag geneli** (tohum ortalamasi)

| Yontem | Tamamlanan arac orani | Ort. gecikme, tum araclar (s) | p95 gecikme, tum araclar (s) | Ort. gecikme, ana yol (s) | Ort. gecikme, yan yol (s) | Ort. bekleme, yan yol (s) | p95 bekleme, yan yol (s) | Ort. duran arac (kuyruk) | En cok duran arac |
|---|---|---|---|---|---|---|---|---|---|
| Sabit sureli | 1.000 | 228.7 | 861.8 | 189.1 | 312.3 | 208.9 | 844.1 | 517.1 | 1190.0 |
| Yesil dalga (ofset duzeltilmis) | 1.000 | 222.7 | 918.7 | 181.4 | 310.2 | 214.1 | 831.8 | 537.8 | 1193.8 |
| Max-Pressure | 0.996 | 282.0 | 1091.1 | 141.6 | 604.7 | 503.1 | 3123.7 | 722.3 | 1366.6 |
| Max-Pressure + kalkan | 0.982 | 406.5 | 1482.1 | 229.8 | 803.2 | 713.1 | 4340.4 | 1097.5 | 1529.5 |
| Yalniz kural | 0.994 | 310.5 | 1340.0 | 270.7 | 391.0 | 313.5 | 1218.3 | 794.4 | 1808.0 |
| DQL (egitildigi haliyle) | 0.998 | 118.1 | 486.9 | 86.9 | 185.0 | 139.2 | 485.7 | 272.3 | 694.2 |
| DQL + guvenlik katmani | 0.993 | 240.4 | 913.8 | 183.0 | 363.6 | 289.3 | 1062.5 | 611.6 | 1171.2 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 0.994 | 216.0 | 701.6 | 160.3 | 335.5 | 264.9 | 795.1 | 570.2 | 1012.0 |

**Guvenlik ve kalkan** (kosu basina ortalama; mudahale orani = mudahale / karar)

| Yontem | Isinlanma | Acil durus | Carpisma | Sarisiz gecis | Karar | Kalkan mudahalesi | Mudahale orani |
|---|---|---|---|---|---|---|---|
| Sabit sureli | 0.0 | 0.0 | 0.0 | 0.0 | – | – |  |
| Yesil dalga (ofset duzeltilmis) | 0.0 | 0.0 | 0.0 | 0.0 | – | – |  |
| Max-Pressure | 1155.0 | 0.0 | 0.0 | 2.4 | 20130.0 | 0.0 | %0.0 |
| Max-Pressure + kalkan | 1592.2 | 0.0 | 0.2 | 0.0 | 15460.2 | 1615.0 | %10.4 |
| Yalniz kural | 481.8 | 0.0 | 0.0 | 0.0 | 18708.0 | 2636.2 | %14.1 |
| DQL (egitildigi haliyle) | 402.0 | 54.6 | 0.8 | 2618.0 | 17182.4 | 0.0 | %0.0 |
| DQL + guvenlik katmani | 645.0 | 0.0 | 0.2 | 14.8 | 15858.0 | 760.0 | %4.8 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 577.4 | 0.0 | 0.0 | 0.0 | 11598.6 | 298.4 | %2.4 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (agda gecen sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 5 | +433.7 | [-359.2, +1226.6] | 0.203 | 1.000 | 0.312 |
| Yesil dalga (ofset duzeltilmis) | 5 | +353.2 | [-513.1, +1219.4] | 0.321 | 1.000 | 0.312 |
| Max-Pressure | 5 | +312.3 | [-520.6, +1145.3] | 0.357 | 1.000 | 0.312 |
| Max-Pressure + kalkan | 4 | +1174.0 | [-252.7, +2600.8] | 0.079 | 0.475 | 0.250 |
| Yalniz kural | 5 | +1997.2 | [+615.2, +3379.2] | 0.016 | 0.112 | 0.062 |
| DQL (egitildigi haliyle) | 5 | -381.2 | [-1260.9, +498.5] | 0.295 | 1.000 | 0.312 |
| DQL + guvenlik katmani | 5 | +487.7 | [-579.4, +1554.9] | 0.273 | 1.000 | 0.438 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (toplam sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 5 | +529.2 | [-319.4, +1377.9] | 0.158 | 0.634 | 0.188 |
| Yesil dalga (ofset duzeltilmis) | 5 | +404.4 | [-502.2, +1311.0] | 0.283 | 0.820 | 0.312 |
| Max-Pressure | 5 | +734.8 | [-120.4, +1589.9] | 0.076 | 0.453 | 0.125 |
| Max-Pressure + kalkan | 4 | +1174.0 | [-252.7, +2600.7] | 0.079 | 0.453 | 0.250 |
| Yalniz kural | 5 | +1997.2 | [+615.2, +3379.2] | 0.016 | 0.112 | 0.062 |
| DQL (egitildigi haliyle) | 5 | -381.2 | [-1260.9, +498.5] | 0.295 | 0.820 | 0.312 |
| DQL + guvenlik katmani | 5 | +487.7 | [-579.4, +1554.9] | 0.273 | 0.820 | 0.438 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (tum araclarin ort. gecikmesi)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 5 | +11.1 | [-115.5, +137.6] | 0.820 | 1.000 | 0.812 |
| Yesil dalga (ofset duzeltilmis) | 5 | +6.0 | [-120.8, +132.8] | 0.902 | 1.000 | 0.812 |
| Max-Pressure | 5 | +66.0 | [-70.7, +202.7] | 0.251 | 1.000 | 0.312 |
| Max-Pressure + kalkan | 4 | +206.2 | [+36.3, +376.1] | 0.031 | 0.215 | 0.125 |
| Yalniz kural | 5 | +94.6 | [-18.5, +207.6] | 0.081 | 0.486 | 0.062 |
| DQL (egitildigi haliyle) | 5 | -97.9 | [-228.7, +33.0] | 0.106 | 0.532 | 0.312 |
| DQL + guvenlik katmani | 5 | +24.4 | [-86.8, +135.7] | 0.575 | 1.000 | 0.812 |

