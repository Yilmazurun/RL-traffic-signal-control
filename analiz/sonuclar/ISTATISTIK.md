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

### Profil: dusuk

**Koridor test araclari** (ort. ± tohumlar arasi sd; sureler yalniz varan araclar)

| Yontem | Tohum | Varan | Giris gecikmesi (s) | Agda gecen sure (s) | Toplam sure (s) | Agda sure p95 (s) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | 1000/1000 | 0.5 ± 0.0 | 1229.6 ± 93.1 | 1230.1 ± 93.1 | 1769.4 ± 95.2 |
| Yesil dalga (ofset duzeltilmis) | 10 | 1000/1000 | 0.5 ± 0.0 | 1422.2 ± 68.5 | 1422.7 ± 68.5 | 2029.3 ± 86.6 |
| Max-Pressure | 10 | 1000/1000 | 0.5 ± 0.0 | 1754.3 ± 49.0 | 1754.8 ± 49.0 | 2517.8 ± 192.3 |
| Max-Pressure + kalkan | 10 | 940/1000 | 0.5 ± 0.0 | 3106.8 ± 637.3 | 3107.3 ± 637.3 | 6172.7 ± 2326.6 |
| Yalniz kural | 10 | 994/1000 | 0.5 ± 0.0 | 3067.2 ± 726.8 | 3067.7 ± 726.8 | 4802.5 ± 1863.0 |
| DQL (egitildigi haliyle) | 10 | 1000/1000 | 0.5 ± 0.0 | 879.7 ± 27.7 | 880.2 ± 27.7 | 1124.3 ± 31.6 |
| DQL + guvenlik katmani | 10 | 1000/1000 | 0.5 ± 0.0 | 1644.9 ± 81.2 | 1645.4 ± 81.2 | 2602.8 ± 147.3 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | 1000/1000 | 0.5 ± 0.0 | 956.7 ± 121.1 | 957.2 ± 121.1 | 1423.5 ± 261.8 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | 700/700 | 0.5 ± 0.0 | 1043.0 ± 128.4 | 1043.5 ± 128.4 | 1481.8 ± 164.6 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | 700/700 | 0.5 ± 0.0 | 961.1 ± 98.5 | 961.6 ± 98.5 | 1445.2 ± 145.8 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | 700/700 | 0.5 ± 0.0 | 1413.7 ± 78.3 | 1414.2 ± 78.3 | 2247.3 ± 129.2 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | 700/700 | 0.5 ± 0.0 | 925.6 ± 150.3 | 926.1 ± 150.3 | 1325.5 ± 304.4 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | 700/700 | 0.5 ± 0.0 | 1222.2 ± 73.9 | 1222.7 ± 73.9 | 1925.6 ± 113.0 |

**Ag geneli** (tohum ortalamasi)

| Yontem | Tamamlanan arac orani | Ort. gecikme, tum araclar (s) | p95 gecikme, tum araclar (s) | Ort. gecikme, ana yol (s) | Ort. gecikme, yan yol (s) | Ort. bekleme, yan yol (s) | p95 bekleme, yan yol (s) | Ort. duran arac (kuyruk) | En cok duran arac |
|---|---|---|---|---|---|---|---|---|---|
| Sabit sureli | 1.000 | 132.9 | 639.9 | 92.3 | 213.0 | 150.7 | 739.1 | 315.0 | 701.9 |
| Yesil dalga (ofset duzeltilmis) | 1.000 | 140.8 | 712.9 | 104.3 | 211.8 | 151.2 | 705.5 | 367.3 | 735.4 |
| Max-Pressure | 1.000 | 220.5 | 849.0 | 81.5 | 500.6 | 416.1 | 2230.4 | 456.5 | 875.2 |
| Max-Pressure + kalkan | 0.980 | 440.2 | 1972.7 | 246.0 | 827.1 | 735.6 | 5022.8 | 948.2 | 1438.5 |
| Yalniz kural | 0.996 | 259.4 | 1197.4 | 210.1 | 349.7 | 281.4 | 1477.0 | 540.9 | 1289.9 |
| DQL (egitildigi haliyle) | 1.000 | 42.8 | 112.4 | 29.6 | 68.9 | 54.4 | 95.5 | 74.3 | 221.1 |
| DQL + guvenlik katmani | 1.000 | 85.1 | 308.1 | 72.4 | 106.2 | 76.1 | 128.2 | 211.3 | 515.5 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 1.000 | 47.8 | 135.4 | 38.7 | 64.2 | 42.2 | 151.7 | 146.5 | 361.1 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 1.000 | 51.8 | 199.7 | 42.6 | 68.3 | 44.5 | 197.1 | 155.2 | 375.9 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 1.000 | 41.7 | 140.8 | 38.6 | 46.0 | 29.7 | 91.1 | 121.9 | 328.6 |
| Duzeltilmis talepte egitim (tohum 11) | 1.000 | 60.3 | 199.4 | 57.0 | 63.0 | 36.7 | 111.7 | 165.1 | 355.4 |
| Duzeltilmis talepte egitim (tohum 12) | 1.000 | 46.9 | 155.6 | 37.4 | 64.5 | 42.9 | 168.6 | 143.5 | 352.9 |
| Duzeltilmis talepte egitim (tohum 13) | 1.000 | 55.0 | 231.1 | 50.9 | 60.2 | 37.6 | 133.2 | 157.6 | 367.6 |

**Guvenlik ve kalkan** (kosu basina ortalama; mudahale orani = mudahale / karar)

| Yontem | Isinlanma | Acil durus | Carpisma | Sarisiz gecis | Karar | Kalkan mudahalesi | Mudahale orani |
|---|---|---|---|---|---|---|---|
| Sabit sureli | 0.0 | 0.1 | 0.0 | 0.0 | – | – |  |
| Yesil dalga (ofset duzeltilmis) | 0.1 | 0.1 | 0.1 | 0.0 | – | – |  |
| Max-Pressure | 754.0 | 0.0 | 0.0 | 0.4 | 18774.0 | 0.0 | %0.0 |
| Max-Pressure + kalkan | 1420.1 | 0.0 | 0.0 | 0.0 | 15248.3 | 1499.3 | %9.8 |
| Yalniz kural | 372.9 | 0.0 | 0.0 | 0.0 | 17502.4 | 2457.4 | %14.1 |
| DQL (egitildigi haliyle) | 219.7 | 35.3 | 0.1 | 2086.9 | 18280.6 | 0.0 | %0.0 |
| DQL + guvenlik katmani | 78.2 | 0.0 | 0.0 | 2.3 | 9845.6 | 630.9 | %6.6 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 1.4 | 0.0 | 0.0 | 0.0 | 5978.5 | 73.8 | %1.2 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 6.0 | 0.0 | 0.0 | 0.0 | 6129.0 | 79.0 | %1.3 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 0.0 | 0.0 | 0.0 | 0.0 | 5858.0 | 74.4 | %1.3 |
| Duzeltilmis talepte egitim (tohum 11) | 0.0 | 0.0 | 0.0 | 0.0 | 6088.1 | 125.4 | %2.1 |
| Duzeltilmis talepte egitim (tohum 12) | 5.0 | 0.0 | 0.0 | 0.0 | 6068.4 | 172.7 | %2.8 |
| Duzeltilmis talepte egitim (tohum 13) | 7.0 | 0.0 | 0.0 | 0.0 | 6021.6 | 166.1 | %2.8 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (agda gecen sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +272.8 | [+173.0, +372.7] | <0.001 | <0.001 | 0.004 |
| Yesil dalga (ofset duzeltilmis) | 10 | +465.5 | [+367.0, +564.0] | <0.001 | <0.001 | 0.002 |
| Max-Pressure | 10 | +797.5 | [+706.8, +888.2] | <0.001 | <0.001 | 0.002 |
| Max-Pressure + kalkan | 10 | +2150.1 | [+1733.2, +2566.9] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +2110.5 | [+1568.7, +2652.3] | <0.001 | <0.001 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -77.0 | [-151.4, -2.7] | 0.044 | 0.131 | 0.027 |
| DQL + guvenlik katmani | 10 | +688.2 | [+599.5, +776.8] | <0.001 | <0.001 | 0.002 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +101.6 | [+50.0, +153.2] | 0.003 | 0.012 | 0.016 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +19.7 | [-77.4, +116.9] | 0.637 | 1.000 | 0.812 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | +472.4 | [+371.4, +573.3] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -15.8 | [-90.4, +58.9] | 0.624 | 1.000 | 0.688 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +280.9 | [+236.8, +324.9] | <0.001 | <0.001 | 0.016 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (toplam sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +272.8 | [+173.0, +372.7] | <0.001 | <0.001 | 0.004 |
| Yesil dalga (ofset duzeltilmis) | 10 | +465.5 | [+367.0, +564.0] | <0.001 | <0.001 | 0.002 |
| Max-Pressure | 10 | +797.5 | [+706.8, +888.2] | <0.001 | <0.001 | 0.002 |
| Max-Pressure + kalkan | 10 | +2150.0 | [+1733.2, +2566.9] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +2110.5 | [+1568.7, +2652.3] | <0.001 | <0.001 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -77.0 | [-151.4, -2.7] | 0.044 | 0.131 | 0.027 |
| DQL + guvenlik katmani | 10 | +688.2 | [+599.5, +776.8] | <0.001 | <0.001 | 0.002 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +101.6 | [+50.0, +153.2] | 0.003 | 0.012 | 0.016 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +19.7 | [-77.4, +116.9] | 0.637 | 1.000 | 0.812 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | +472.4 | [+371.4, +573.3] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -15.8 | [-90.4, +58.9] | 0.624 | 1.000 | 0.688 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +280.9 | [+236.8, +324.9] | <0.001 | <0.001 | 0.016 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (tum araclarin ort. gecikmesi)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +85.2 | [+79.7, +90.7] | <0.001 | <0.001 | 0.002 |
| Yesil dalga (ofset duzeltilmis) | 10 | +93.1 | [+87.6, +98.6] | <0.001 | <0.001 | 0.002 |
| Max-Pressure | 10 | +172.7 | [+152.3, +193.1] | <0.001 | <0.001 | 0.002 |
| Max-Pressure + kalkan | 10 | +392.4 | [+348.9, +435.9] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +211.7 | [+136.6, +286.7] | <0.001 | <0.001 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -5.0 | [-9.2, -0.8] | 0.024 | 0.063 | 0.014 |
| DQL + guvenlik katmani | 10 | +37.4 | [+24.8, +49.9] | <0.001 | <0.001 | 0.002 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +5.3 | [+1.8, +8.9] | 0.010 | 0.040 | 0.016 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | -4.8 | [-8.6, -1.0] | 0.021 | 0.063 | 0.031 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | +13.8 | [+9.9, +17.7] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | +0.5 | [-3.4, +4.3] | 0.777 | 0.777 | 1.000 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +8.5 | [+5.3, +11.8] | <0.001 | 0.003 | 0.016 |

**Eslestirilmis fark: yontem − Sabit sureli (agda gecen sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Yesil dalga (ofset duzeltilmis) | 10 | +192.6 | [+146.4, +238.9] | <0.001 | <0.001 | 0.002 |
| Max-Pressure | 10 | +524.7 | [+467.7, +581.7] | <0.001 | <0.001 | 0.002 |
| Max-Pressure + kalkan | 10 | +1877.2 | [+1388.5, +2365.9] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +1837.7 | [+1318.7, +2356.7] | <0.001 | <0.001 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -349.9 | [-420.0, -279.8] | <0.001 | <0.001 | 0.002 |
| DQL + guvenlik katmani | 10 | +415.3 | [+318.8, +511.8] | <0.001 | <0.001 | 0.002 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | -272.8 | [-372.7, -173.0] | <0.001 | 0.001 | 0.004 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | -227.9 | [-327.0, -128.9] | 0.001 | 0.005 | 0.016 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | -309.8 | [-402.7, -216.9] | <0.001 | 0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | +142.8 | [+59.9, +225.8] | 0.006 | 0.017 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -345.3 | [-483.1, -207.5] | <0.001 | 0.004 | 0.016 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | -48.7 | [-126.3, +29.0] | 0.176 | 0.176 | 0.297 |
| Kalkanli Koridor DQN, 3 egitimin ortalamasi | 7 | -289.1 | [-359.7, -218.5] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim, 3 egitimin ortalamasi | 7 | -83.7 | [-159.1, -8.3] | 0.035 | 0.070 | 0.047 |

**Eslestirilmis fark: yontem − Sabit sureli (tum araclarin ort. gecikmesi)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Yesil dalga (ofset duzeltilmis) | 10 | +7.9 | [+6.1, +9.7] | <0.001 | <0.001 | 0.002 |
| Max-Pressure | 10 | +87.6 | [+67.0, +108.1] | <0.001 | <0.001 | 0.002 |
| Max-Pressure + kalkan | 10 | +307.3 | [+260.8, +353.7] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +126.5 | [+54.2, +198.8] | 0.003 | 0.003 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -90.2 | [-94.5, -85.8] | <0.001 | <0.001 | 0.002 |
| DQL + guvenlik katmani | 10 | -47.8 | [-61.1, -34.4] | <0.001 | <0.001 | 0.002 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | -85.2 | [-90.7, -79.7] | <0.001 | <0.001 | 0.002 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | -82.8 | [-90.6, -75.1] | <0.001 | <0.001 | 0.016 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | -93.0 | [-96.6, -89.4] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -74.4 | [-79.8, -68.9] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -87.7 | [-96.7, -78.8] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | -79.7 | [-85.2, -74.2] | <0.001 | <0.001 | 0.016 |
| Kalkanli Koridor DQN, 3 egitimin ortalamasi | 7 | -88.0 | [-93.2, -82.8] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim, 3 egitimin ortalamasi | 7 | -80.6 | [-86.5, -74.7] | <0.001 | <0.001 | 0.016 |

**Egitim tohumlari (eski egitim talebi)** (3 bagimsiz egitim, ortak 7 test tohumu): agda gecen sure dqlk_ana: 941.4 s, dqlk_ana_t2: 1043.0 s, dqlk_ana_t3: 961.1 s; egitimler arasi ort. 981.8 ± 53.9 s.

**Duzeltilmis talepte egitim tohumlari** (3 bagimsiz egitim, ortak 7 test tohumu): agda gecen sure dqlk_duz_t1: 1413.7 s, dqlk_duz_t2: 925.6 s, dqlk_duz_t3: 1222.2 s; egitimler arasi ort. 1187.2 ± 245.9 s.

### Profil: orta

**Koridor test araclari** (ort. ± tohumlar arasi sd; sureler yalniz varan araclar)

| Yontem | Tohum | Varan | Giris gecikmesi (s) | Agda gecen sure (s) | Toplam sure (s) | Agda sure p95 (s) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | 1000/1000 | 96.3 ± 34.6 | 2570.0 ± 96.4 | 2666.2 ± 110.4 | 3640.1 ± 243.1 |
| Yesil dalga (ofset duzeltilmis) | 10 | 999/1000 | 44.6 ± 26.7 | 2643.5 ± 384.5 | 2688.1 ± 387.2 | 3833.8 ± 820.3 |
| Max-Pressure | 10 | 989/1000 | 640.8 ± 502.6 | 2606.7 ± 346.3 | 3247.6 ± 771.8 | 4776.3 ± 1948.2 |
| Max-Pressure + kalkan | 10 | 939/1000 | 0.5 ± 0.0 | 3189.7 ± 345.4 | 3190.2 ± 345.4 | 5776.8 ± 1549.5 |
| Yalniz kural | 10 | 998/1000 | 0.5 ± 0.0 | 4048.5 ± 695.5 | 4049.0 ± 695.5 | 6049.5 ± 1736.8 |
| DQL (egitildigi haliyle) | 10 | 1000/1000 | 0.5 ± 0.0 | 1766.8 ± 95.2 | 1767.3 ± 95.2 | 2826.4 ± 175.9 |
| DQL + guvenlik katmani | 10 | 994/1000 | 0.5 ± 0.0 | 3321.7 ± 1576.0 | 3322.2 ± 1576.0 | 6190.2 ± 3166.2 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | 973/1000 | 0.5 ± 0.0 | 2323.5 ± 763.9 | 2324.0 ± 763.9 | 4490.5 ± 2508.4 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | 700/700 | 0.5 ± 0.0 | 2925.3 ± 812.8 | 2925.8 ± 812.8 | 5985.0 ± 2201.9 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | 685/700 | 0.5 ± 0.0 | 2442.7 ± 547.8 | 2443.2 ± 547.8 | 3945.2 ± 1441.4 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | 700/700 | 0.5 ± 0.0 | 1827.3 ± 603.3 | 1827.8 ± 603.3 | 2954.3 ± 1518.6 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | 700/700 | 0.5 ± 0.0 | 1592.0 ± 207.7 | 1592.5 ± 207.7 | 2246.9 ± 274.9 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | 700/700 | 0.5 ± 0.0 | 1814.9 ± 388.2 | 1815.4 ± 388.2 | 2753.9 ± 807.4 |
| Ablasyon: sade durum | 7 | 673/700 | 0.5 ± 0.0 | 3726.9 ± 730.0 | 3727.4 ± 730.0 | 6890.7 ± 3230.7 |
| Ablasyon: yalniz bekleme odulu | 7 | 696/700 | 0.5 ± 0.0 | 4561.7 ± 870.1 | 4562.2 ± 870.1 | 8206.0 ± 1843.0 |
| Ablasyon: komsusuz | 7 | 683/700 | 0.5 ± 0.0 | 2562.3 ± 405.0 | 2562.8 ± 405.0 | 4209.0 ± 1148.4 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 7 | 668/700 | 5.3 ± 12.6 | 3109.2 ± 798.4 | 3114.4 ± 798.0 | 5616.3 ± 1842.1 |
| Kalkansiz egitim + ortak test kalkani | 7 | 680/700 | 10.2 ± 25.0 | 2808.6 ± 606.5 | 2818.8 ± 608.6 | 4835.1 ± 1645.4 |
| Kalkanli egitim, test kalkani kapali | 7 | 679/700 | 0.5 ± 0.0 | 2928.2 ± 1154.5 | 2928.7 ± 1154.5 | 5113.5 ± 2475.3 |

**Ag geneli** (tohum ortalamasi)

| Yontem | Tamamlanan arac orani | Ort. gecikme, tum araclar (s) | p95 gecikme, tum araclar (s) | Ort. gecikme, ana yol (s) | Ort. gecikme, yan yol (s) | Ort. bekleme, yan yol (s) | p95 bekleme, yan yol (s) | Ort. duran arac (kuyruk) | En cok duran arac |
|---|---|---|---|---|---|---|---|---|---|
| Sabit sureli | 1.000 | 229.8 | 862.2 | 190.1 | 313.6 | 210.0 | 841.6 | 518.5 | 1198.4 |
| Yesil dalga (ofset duzeltilmis) | 0.999 | 240.2 | 979.4 | 192.7 | 341.5 | 243.0 | 961.1 | 587.6 | 1239.2 |
| Max-Pressure | 0.996 | 287.8 | 1104.4 | 143.1 | 620.7 | 516.9 | 3269.0 | 734.6 | 1369.8 |
| Max-Pressure + kalkan | 0.982 | 411.1 | 1476.0 | 232.3 | 816.7 | 725.2 | 4500.8 | 1103.3 | 1554.0 |
| Yalniz kural | 0.994 | 311.9 | 1338.5 | 270.2 | 396.4 | 316.5 | 1284.9 | 793.1 | 1831.8 |
| DQL (egitildigi haliyle) | 0.999 | 119.4 | 495.8 | 87.8 | 187.5 | 141.4 | 517.2 | 274.5 | 710.1 |
| DQL + guvenlik katmani | 0.992 | 255.7 | 959.9 | 193.1 | 389.0 | 314.4 | 1342.2 | 658.1 | 1228.3 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 0.994 | 223.5 | 738.7 | 164.4 | 349.4 | 278.5 | 988.7 | 591.4 | 1059.6 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 0.997 | 195.7 | 788.7 | 174.0 | 236.1 | 171.4 | 484.9 | 494.2 | 1077.0 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 0.990 | 293.4 | 901.6 | 199.2 | 500.2 | 415.9 | 1703.0 | 774.9 | 1325.7 |
| Duzeltilmis talepte egitim (tohum 11) | 0.998 | 138.2 | 675.4 | 123.7 | 166.7 | 108.0 | 585.5 | 375.7 | 722.9 |
| Duzeltilmis talepte egitim (tohum 12) | 1.000 | 122.3 | 547.4 | 108.9 | 149.2 | 92.3 | 352.7 | 334.1 | 708.1 |
| Duzeltilmis talepte egitim (tohum 13) | 0.998 | 141.0 | 575.2 | 120.8 | 182.4 | 122.7 | 343.7 | 370.8 | 792.9 |
| Ablasyon: sade durum | 0.988 | 304.6 | 1049.3 | 197.1 | 533.4 | 454.2 | 1592.0 | 816.2 | 1355.3 |
| Ablasyon: yalniz bekleme odulu | 0.989 | 325.4 | 1357.7 | 250.2 | 479.2 | 398.3 | 1892.9 | 855.9 | 1436.0 |
| Ablasyon: komsusuz | 0.991 | 287.8 | 864.5 | 209.3 | 456.6 | 376.7 | 1053.8 | 730.2 | 1250.3 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 0.989 | 316.3 | 978.2 | 200.7 | 569.7 | 492.3 | 2603.5 | 842.3 | 1434.7 |
| Kalkansiz egitim + ortak test kalkani | 0.990 | 272.7 | 888.2 | 186.7 | 458.0 | 381.2 | 1356.1 | 718.1 | 1249.3 |
| Kalkanli egitim, test kalkani kapali | 0.992 | 267.0 | 831.5 | 183.0 | 446.7 | 370.1 | 1070.9 | 678.9 | 1228.9 |

**Guvenlik ve kalkan** (kosu basina ortalama; mudahale orani = mudahale / karar)

| Yontem | Isinlanma | Acil durus | Carpisma | Sarisiz gecis | Karar | Kalkan mudahalesi | Mudahale orani |
|---|---|---|---|---|---|---|---|
| Sabit sureli | 0.1 | 0.0 | 0.1 | 0.0 | – | – |  |
| Yesil dalga (ofset duzeltilmis) | 77.2 | 0.0 | 0.0 | 0.0 | – | – |  |
| Max-Pressure | 1187.4 | 0.0 | 0.1 | 2.0 | 20131.8 | 0.0 | %0.0 |
| Max-Pressure + kalkan | 1606.0 | 0.0 | 0.1 | 0.0 | 15384.2 | 1611.6 | %10.5 |
| Yalniz kural | 480.2 | 0.0 | 0.1 | 0.0 | 18732.2 | 2624.0 | %14.0 |
| DQL (egitildigi haliyle) | 398.6 | 57.7 | 0.5 | 2655.7 | 17126.4 | 0.0 | %0.0 |
| DQL + guvenlik katmani | 714.2 | 0.0 | 0.2 | 14.2 | 15839.4 | 811.3 | %5.1 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 624.1 | 0.0 | 0.0 | 0.0 | 11640.0 | 329.4 | %2.7 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 377.9 | 0.0 | 0.1 | 0.0 | 12757.4 | 315.9 | %2.4 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 981.0 | 0.0 | 0.0 | 0.0 | 14156.6 | 424.1 | %3.0 |
| Duzeltilmis talepte egitim (tohum 11) | 127.0 | 0.0 | 0.1 | 0.0 | 9158.4 | 169.3 | %1.8 |
| Duzeltilmis talepte egitim (tohum 12) | 72.0 | 0.0 | 0.0 | 0.0 | 8903.1 | 155.1 | %1.8 |
| Duzeltilmis talepte egitim (tohum 13) | 175.1 | 0.0 | 0.0 | 0.4 | 10425.9 | 165.1 | %1.6 |
| Ablasyon: sade durum | 1086.3 | 0.0 | 0.0 | 0.3 | 14933.4 | 808.7 | %5.4 |
| Ablasyon: yalniz bekleme odulu | 1015.1 | 0.0 | 0.1 | 0.3 | 15824.3 | 1193.4 | %7.6 |
| Ablasyon: komsusuz | 873.4 | 0.1 | 0.0 | 0.0 | 13595.1 | 339.9 | %2.5 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 1097.3 | 0.0 | 0.0 | 0.0 | 15264.1 | 0.0 | %0.0 |
| Kalkansiz egitim + ortak test kalkani | 909.0 | 0.0 | 0.0 | 0.0 | 13313.7 | 430.0 | %3.1 |
| Kalkanli egitim, test kalkani kapali | 781.4 | 0.0 | 0.0 | 0.0 | 15333.9 | 0.0 | %0.0 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (agda gecen sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +246.5 | [-294.3, +787.3] | 0.329 | 1.000 | 0.375 |
| Yesil dalga (ofset duzeltilmis) | 10 | +320.0 | [-195.5, +835.5] | 0.194 | 1.000 | 0.232 |
| Max-Pressure | 10 | +283.2 | [-246.8, +813.3] | 0.258 | 1.000 | 0.232 |
| Max-Pressure + kalkan | 10 | +866.3 | [+369.4, +1363.1] | 0.003 | 0.054 | 0.010 |
| Yalniz kural | 10 | +1725.0 | [+788.0, +2662.1] | 0.002 | 0.041 | 0.004 |
| DQL (egitildigi haliyle) | 10 | -556.7 | [-1108.5, -4.9] | 0.048 | 0.629 | 0.064 |
| DQL + guvenlik katmani | 10 | +998.2 | [-312.5, +2308.9] | 0.119 | 1.000 | 0.049 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +733.2 | [-108.3, +1574.7] | 0.077 | 0.847 | 0.109 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +250.6 | [-686.1, +1187.2] | 0.537 | 1.000 | 0.578 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -364.8 | [-1085.4, +355.8] | 0.262 | 1.000 | 0.219 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -600.2 | [-1229.0, +28.6] | 0.058 | 0.698 | 0.031 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | -377.2 | [-1012.0, +257.6] | 0.196 | 1.000 | 0.219 |
| Ablasyon: sade durum | 7 | +1534.7 | [+483.4, +2586.1] | 0.012 | 0.165 | 0.016 |
| Ablasyon: yalniz bekleme odulu | 7 | +2369.5 | [+1301.8, +3437.2] | 0.002 | 0.029 | 0.016 |
| Ablasyon: komsusuz | 7 | +370.2 | [-420.6, +1161.0] | 0.296 | 1.000 | 0.375 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 7 | +917.1 | [+394.5, +1439.6] | 0.005 | 0.077 | 0.016 |
| Kalkansiz egitim + ortak test kalkani | 7 | +616.5 | [-119.1, +1352.1] | 0.086 | 0.862 | 0.156 |
| Kalkanli egitim, test kalkani kapali | 7 | +736.0 | [-372.1, +1844.2] | 0.155 | 1.000 | 0.297 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (toplam sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +342.3 | [-210.3, +894.8] | 0.195 | 1.000 | 0.232 |
| Yesil dalga (ofset duzeltilmis) | 10 | +364.1 | [-157.7, +886.0] | 0.149 | 1.000 | 0.131 |
| Max-Pressure | 10 | +923.6 | [+383.1, +1464.1] | 0.004 | 0.057 | 0.006 |
| Max-Pressure + kalkan | 10 | +866.3 | [+369.4, +1363.1] | 0.003 | 0.054 | 0.010 |
| Yalniz kural | 10 | +1725.0 | [+788.0, +2662.1] | 0.002 | 0.041 | 0.004 |
| DQL (egitildigi haliyle) | 10 | -556.7 | [-1108.5, -4.9] | 0.048 | 0.581 | 0.064 |
| DQL + guvenlik katmani | 10 | +998.2 | [-312.5, +2308.9] | 0.119 | 0.952 | 0.049 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +733.2 | [-108.3, +1574.7] | 0.077 | 0.770 | 0.109 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +250.6 | [-686.1, +1187.2] | 0.537 | 1.000 | 0.578 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -364.8 | [-1085.4, +355.8] | 0.262 | 1.000 | 0.219 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -600.2 | [-1229.0, +28.6] | 0.058 | 0.640 | 0.031 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | -377.2 | [-1012.0, +257.6] | 0.196 | 1.000 | 0.219 |
| Ablasyon: sade durum | 7 | +1534.7 | [+483.4, +2586.1] | 0.012 | 0.153 | 0.016 |
| Ablasyon: yalniz bekleme odulu | 7 | +2369.5 | [+1301.9, +3437.2] | 0.002 | 0.029 | 0.016 |
| Ablasyon: komsusuz | 7 | +370.2 | [-420.6, +1161.0] | 0.296 | 1.000 | 0.375 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 7 | +921.8 | [+393.4, +1450.2] | 0.005 | 0.074 | 0.016 |
| Kalkansiz egitim + ortak test kalkani | 7 | +626.2 | [-118.1, +1370.4] | 0.085 | 0.770 | 0.156 |
| Kalkanli egitim, test kalkani kapali | 7 | +736.0 | [-372.1, +1844.2] | 0.155 | 1.000 | 0.297 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (tum araclarin ort. gecikmesi)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +6.2 | [-67.3, +79.8] | 0.852 | 1.000 | 0.557 |
| Yesil dalga (ofset duzeltilmis) | 10 | +16.6 | [-55.5, +88.8] | 0.614 | 1.000 | 0.275 |
| Max-Pressure | 10 | +64.3 | [-9.3, +137.8] | 0.080 | 0.826 | 0.105 |
| Max-Pressure + kalkan | 10 | +187.6 | [+112.8, +262.3] | <0.001 | 0.005 | 0.002 |
| Yalniz kural | 10 | +88.4 | [-0.9, +177.7] | 0.052 | 0.726 | 0.105 |
| DQL (egitildigi haliyle) | 10 | -104.1 | [-177.6, -30.7] | 0.011 | 0.182 | 0.084 |
| DQL + guvenlik katmani | 10 | +32.2 | [-34.7, +99.1] | 0.305 | 1.000 | 0.322 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | -17.9 | [-113.8, +78.0] | 0.664 | 1.000 | 0.812 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +79.8 | [-28.2, +187.9] | 0.121 | 0.903 | 0.219 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -75.4 | [-171.1, +20.4] | 0.102 | 0.903 | 0.469 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -91.3 | [-174.2, -8.4] | 0.036 | 0.563 | 0.047 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | -72.6 | [-151.0, +5.9] | 0.064 | 0.771 | 0.016 |
| Ablasyon: sade durum | 7 | +91.0 | [-12.6, +194.6] | 0.075 | 0.826 | 0.109 |
| Ablasyon: yalniz bekleme odulu | 7 | +111.8 | [-1.2, +224.8] | 0.052 | 0.726 | 0.047 |
| Ablasyon: komsusuz | 7 | +74.2 | [-19.3, +167.8] | 0.100 | 0.903 | 0.156 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 7 | +102.7 | [+9.9, +195.5] | 0.035 | 0.563 | 0.016 |
| Kalkansiz egitim + ortak test kalkani | 7 | +59.1 | [-19.1, +137.4] | 0.114 | 0.903 | 0.156 |
| Kalkanli egitim, test kalkani kapali | 7 | +53.4 | [-59.7, +166.5] | 0.292 | 1.000 | 0.469 |

**Eslestirilmis fark: yontem − Sabit sureli (agda gecen sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Yesil dalga (ofset duzeltilmis) | 10 | +73.5 | [-178.2, +325.3] | 0.525 | 1.000 | 0.770 |
| Max-Pressure | 10 | +36.8 | [-209.1, +282.7] | 0.743 | 1.000 | 0.922 |
| Max-Pressure + kalkan | 10 | +619.8 | [+369.9, +869.7] | <0.001 | 0.005 | 0.004 |
| Yalniz kural | 10 | +1478.6 | [+971.4, +1985.7] | <0.001 | 0.002 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -803.2 | [-903.1, -703.2] | <0.001 | <0.001 | 0.002 |
| DQL + guvenlik katmani | 10 | +751.7 | [-394.3, +1897.8] | 0.172 | 1.000 | 0.084 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | -246.5 | [-787.3, +294.3] | 0.329 | 1.000 | 0.375 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +343.5 | [-404.4, +1091.3] | 0.304 | 1.000 | 0.469 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | -139.2 | [-640.7, +362.3] | 0.522 | 1.000 | 0.297 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -754.6 | [-1258.7, -250.5] | 0.011 | 0.127 | 0.031 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -989.9 | [-1144.4, -835.5] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | -767.0 | [-1049.3, -484.7] | <0.001 | 0.008 | 0.016 |
| Ablasyon: sade durum | 7 | +1145.0 | [+442.3, +1847.6] | 0.007 | 0.094 | 0.016 |
| Ablasyon: yalniz bekleme odulu | 7 | +1979.8 | [+1219.4, +2740.1] | <0.001 | 0.010 | 0.016 |
| Ablasyon: komsusuz | 7 | -19.6 | [-418.9, +379.7] | 0.908 | 1.000 | 0.938 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 7 | +527.3 | [-203.2, +1257.8] | 0.128 | 1.000 | 0.156 |
| Kalkansiz egitim + ortak test kalkani | 7 | +226.7 | [-316.0, +769.5] | 0.346 | 1.000 | 0.297 |
| Kalkanli egitim, test kalkani kapali | 7 | +346.3 | [-729.6, +1422.2] | 0.461 | 1.000 | 0.812 |
| Kalkanli Koridor DQN, 3 egitimin ortalamasi | 7 | -61.8 | [-428.6, +304.9] | 0.694 | 1.000 | 0.938 |
| Duzeltilmis talepte egitim, 3 egitimin ortalamasi | 7 | -837.2 | [-1072.8, -601.5] | <0.001 | 0.002 | 0.016 |

**Eslestirilmis fark: yontem − Sabit sureli (tum araclarin ort. gecikmesi)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Yesil dalga (ofset duzeltilmis) | 10 | +10.4 | [-26.0, +46.8] | 0.534 | 1.000 | 0.105 |
| Max-Pressure | 10 | +58.0 | [+26.7, +89.4] | 0.002 | 0.033 | 0.002 |
| Max-Pressure + kalkan | 10 | +181.3 | [+171.9, +190.8] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +82.2 | [+48.2, +116.1] | <0.001 | 0.007 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -110.4 | [-116.8, -103.9] | <0.001 | <0.001 | 0.002 |
| DQL + guvenlik katmani | 10 | +25.9 | [-9.3, +61.2] | 0.131 | 0.784 | 0.275 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | -6.2 | [-79.8, +67.3] | 0.852 | 1.000 | 0.557 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | -33.7 | [-70.7, +3.3] | 0.068 | 0.473 | 0.078 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +64.0 | [+21.1, +106.9] | 0.011 | 0.107 | 0.016 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -91.2 | [-156.7, -25.7] | 0.014 | 0.130 | 0.031 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -107.1 | [-147.4, -66.8] | <0.001 | 0.011 | 0.016 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | -88.4 | [-144.4, -32.3] | 0.008 | 0.092 | 0.047 |
| Ablasyon: sade durum | 7 | +75.2 | [+41.6, +108.9] | 0.002 | 0.025 | 0.016 |
| Ablasyon: yalniz bekleme odulu | 7 | +96.0 | [+41.3, +150.6] | 0.005 | 0.063 | 0.016 |
| Ablasyon: komsusuz | 7 | +58.4 | [+25.5, +91.3] | 0.005 | 0.063 | 0.016 |
| Ablasyon: kalkansiz egitim, test kalkani kapali | 7 | +86.9 | [-3.8, +177.6] | 0.057 | 0.460 | 0.109 |
| Kalkansiz egitim + ortak test kalkani | 7 | +43.4 | [-36.0, +122.7] | 0.230 | 0.997 | 0.297 |
| Kalkanli egitim, test kalkani kapali | 7 | +37.6 | [-26.2, +101.4] | 0.199 | 0.997 | 0.219 |
| Kalkanli Koridor DQN, 3 egitimin ortalamasi | 7 | +4.9 | [-34.5, +44.2] | 0.773 | 1.000 | 0.859 |
| Duzeltilmis talepte egitim, 3 egitimin ortalamasi | 7 | -95.5 | [-139.4, -51.6] | 0.002 | 0.027 | 0.016 |

**Egitim tohumlari (eski egitim talebi)** (3 bagimsiz egitim, ortak 7 test tohumu): agda gecen sure dqlk_ana: 2192.1 s, dqlk_ana_t2: 2925.3 s, dqlk_ana_t3: 2442.7 s; egitimler arasi ort. 2520.1 ± 372.7 s.

**Duzeltilmis talepte egitim tohumlari** (3 bagimsiz egitim, ortak 7 test tohumu): agda gecen sure dqlk_duz_t1: 1827.3 s, dqlk_duz_t2: 1592.0 s, dqlk_duz_t3: 1814.9 s; egitimler arasi ort. 1744.7 ± 132.4 s.

### Profil: yuksek

**Koridor test araclari** (ort. ± tohumlar arasi sd; sureler yalniz varan araclar)

| Yontem | Tohum | Varan | Giris gecikmesi (s) | Agda gecen sure (s) | Toplam sure (s) | Agda sure p95 (s) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | 1000/1000 | 1803.4 ± 79.8 | 3091.2 ± 131.0 | 4894.6 ± 130.7 | 4101.5 ± 331.2 |
| Yesil dalga (ofset duzeltilmis) | 10 | 1000/1000 | 1691.6 ± 92.3 | 3099.2 ± 294.2 | 4790.8 ± 330.7 | 4179.0 ± 695.1 |
| Max-Pressure | 10 | 845/1000 | 3401.5 ± 706.6 | 3788.4 ± 750.2 | 7189.9 ± 1090.9 | 7021.7 ± 2631.5 |
| Max-Pressure + kalkan | 10 | 959/1000 | 0.5 ± 0.0 | 3554.0 ± 638.1 | 3554.5 ± 638.1 | 6417.3 ± 2621.4 |
| Yalniz kural | 10 | 927/1000 | 1818.3 ± 1556.5 | 4687.2 ± 301.2 | 6505.6 ± 1543.4 | 6331.3 ± 776.2 |
| DQL (egitildigi haliyle) | 10 | 1000/1000 | 0.5 ± 0.0 | 2660.3 ± 277.9 | 2660.8 ± 277.9 | 4563.7 ± 1065.6 |
| DQL + guvenlik katmani | 10 | 997/1000 | 14.7 ± 35.3 | 3125.2 ± 392.2 | 3140.0 ± 397.2 | 4719.5 ± 1261.3 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | 982/1000 | 0.5 ± 0.0 | 2758.7 ± 348.4 | 2759.2 ± 348.4 | 4362.3 ± 1458.5 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | 683/700 | 243.2 ± 642.1 | 4121.2 ± 944.7 | 4364.4 ± 1429.4 | 7769.3 ± 2108.3 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | 686/700 | 35.8 ± 91.1 | 3571.2 ± 610.0 | 3607.0 ± 634.8 | 5676.8 ± 1701.1 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | 700/700 | 8.6 ± 21.5 | 2237.4 ± 95.7 | 2246.0 ± 104.5 | 3139.9 ± 203.5 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | 697/700 | 117.6 ± 309.9 | 2820.2 ± 348.1 | 2937.8 ± 573.8 | 4632.6 ± 1111.4 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | 697/700 | 21.1 ± 54.4 | 3279.5 ± 259.8 | 3300.6 ± 280.3 | 5727.4 ± 1864.7 |

**Ag geneli** (tohum ortalamasi)

| Yontem | Tamamlanan arac orani | Ort. gecikme, tum araclar (s) | p95 gecikme, tum araclar (s) | Ort. gecikme, ana yol (s) | Ort. gecikme, yan yol (s) | Ort. bekleme, yan yol (s) | p95 bekleme, yan yol (s) | Ort. duran arac (kuyruk) | En cok duran arac |
|---|---|---|---|---|---|---|---|---|---|
| Sabit sureli | 0.996 | 309.1 | 1070.9 | 278.1 | 380.1 | 252.4 | 897.6 | 881.1 | 1698.1 |
| Yesil dalga (ofset duzeltilmis) | 0.996 | 307.0 | 1034.5 | 270.5 | 391.9 | 271.3 | 955.6 | 910.1 | 1631.2 |
| Max-Pressure | 0.990 | 307.6 | 1048.9 | 168.9 | 670.8 | 568.9 | 3390.7 | 1049.3 | 1619.9 |
| Max-Pressure + kalkan | 0.984 | 447.1 | 1383.7 | 267.3 | 901.2 | 773.6 | 4245.3 | 1424.1 | 2168.6 |
| Yalniz kural | 0.989 | 413.8 | 1467.6 | 351.4 | 562.0 | 464.1 | 1837.3 | 1353.0 | 2638.2 |
| DQL (egitildigi haliyle) | 0.991 | 259.5 | 709.3 | 182.3 | 449.6 | 367.7 | 1751.0 | 863.8 | 1359.8 |
| DQL + guvenlik katmani | 0.989 | 347.9 | 1053.1 | 246.9 | 597.0 | 484.7 | 1994.2 | 1109.7 | 1850.9 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 0.992 | 315.3 | 903.4 | 243.1 | 486.0 | 383.8 | 746.0 | 998.8 | 1675.1 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 0.994 | 318.3 | 1127.1 | 287.4 | 382.5 | 278.2 | 889.5 | 1009.5 | 1858.0 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 0.989 | 368.1 | 1143.3 | 288.2 | 554.4 | 446.3 | 1496.7 | 1174.0 | 1940.4 |
| Duzeltilmis talepte egitim (tohum 11) | 0.999 | 226.8 | 839.4 | 222.7 | 232.3 | 145.7 | 411.3 | 670.5 | 1434.4 |
| Duzeltilmis talepte egitim (tohum 12) | 0.992 | 306.4 | 1021.9 | 262.1 | 410.0 | 313.1 | 1028.7 | 994.2 | 1748.1 |
| Duzeltilmis talepte egitim (tohum 13) | 0.991 | 330.9 | 1071.8 | 270.2 | 473.0 | 365.8 | 1183.2 | 1087.1 | 1846.4 |

**Guvenlik ve kalkan** (kosu basina ortalama; mudahale orani = mudahale / karar)

| Yontem | Isinlanma | Acil durus | Carpisma | Sarisiz gecis | Karar | Kalkan mudahalesi | Mudahale orani |
|---|---|---|---|---|---|---|---|
| Sabit sureli | 53.1 | 0.0 | 0.1 | 0.0 | – | – |  |
| Yesil dalga (ofset duzeltilmis) | 71.7 | 0.1 | 0.3 | 0.0 | – | – |  |
| Max-Pressure | 1544.5 | 0.0 | 0.0 | 0.0 | 19882.0 | 0.0 | %0.0 |
| Max-Pressure + kalkan | 1858.1 | 0.0 | 0.0 | 0.0 | 15097.8 | 1811.5 | %12.0 |
| Yalniz kural | 989.7 | 0.0 | 0.0 | 0.0 | 18332.1 | 2824.2 | %15.4 |
| DQL (egitildigi haliyle) | 1302.0 | 64.6 | 0.5 | 3829.5 | 15130.3 | 0.0 | %0.0 |
| DQL + guvenlik katmani | 1245.9 | 0.0 | 0.2 | 5.5 | 14685.8 | 1139.2 | %7.8 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 991.8 | 0.0 | 0.1 | 0.0 | 14274.5 | 687.2 | %4.8 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 697.0 | 0.0 | 0.1 | 0.0 | 14139.9 | 921.0 | %6.5 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 1208.7 | 0.0 | 0.0 | 0.0 | 13894.9 | 831.6 | %6.0 |
| Duzeltilmis talepte egitim (tohum 11) | 163.4 | 0.0 | 0.0 | 0.0 | 13961.1 | 300.9 | %2.1 |
| Duzeltilmis talepte egitim (tohum 12) | 892.7 | 0.0 | 0.1 | 0.0 | 14529.3 | 492.0 | %3.4 |
| Duzeltilmis talepte egitim (tohum 13) | 972.9 | 0.0 | 0.0 | 0.0 | 14687.4 | 533.3 | %3.6 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (agda gecen sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +332.6 | [+93.7, +571.4] | 0.012 | 0.070 | 0.027 |
| Yesil dalga (ofset duzeltilmis) | 10 | +340.6 | [-26.6, +707.8] | 0.065 | 0.196 | 0.049 |
| Max-Pressure | 10 | +1029.7 | [+368.5, +1690.9] | 0.006 | 0.052 | 0.014 |
| Max-Pressure + kalkan | 10 | +795.3 | [+183.6, +1407.1] | 0.016 | 0.082 | 0.037 |
| Yalniz kural | 10 | +1928.6 | [+1480.2, +2377.0] | <0.001 | <0.001 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -98.3 | [-358.0, +161.3] | 0.414 | 0.414 | 1.000 |
| DQL + guvenlik katmani | 10 | +366.6 | [+10.2, +722.9] | 0.045 | 0.180 | 0.037 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +1548.0 | [+719.0, +2376.9] | 0.004 | 0.035 | 0.016 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +998.0 | [+368.5, +1627.4] | 0.008 | 0.057 | 0.031 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -335.8 | [-512.2, -159.4] | 0.003 | 0.035 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | +246.9 | [-138.9, +632.8] | 0.168 | 0.337 | 0.219 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +706.3 | [+519.8, +892.8] | <0.001 | <0.001 | 0.016 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (toplam sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | +2135.4 | [+1872.9, +2398.0] | <0.001 | <0.001 | 0.002 |
| Yesil dalga (ofset duzeltilmis) | 10 | +2031.6 | [+1641.7, +2421.6] | <0.001 | <0.001 | 0.002 |
| Max-Pressure | 10 | +4430.7 | [+3528.9, +5332.5] | <0.001 | <0.001 | 0.002 |
| Max-Pressure + kalkan | 10 | +795.3 | [+183.6, +1407.1] | 0.016 | 0.066 | 0.037 |
| Yalniz kural | 10 | +3746.4 | [+2538.7, +4954.1] | <0.001 | <0.001 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -98.3 | [-358.0, +161.3] | 0.414 | 0.414 | 1.000 |
| DQL + guvenlik katmani | 10 | +380.8 | [+24.4, +737.2] | 0.039 | 0.116 | 0.027 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +1790.6 | [+553.5, +3027.8] | 0.012 | 0.061 | 0.016 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +1033.3 | [+391.6, +1675.0] | 0.008 | 0.046 | 0.031 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -327.7 | [-516.6, -138.8] | 0.005 | 0.038 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | +364.1 | [-230.5, +958.6] | 0.185 | 0.369 | 0.219 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +726.8 | [+532.4, +921.3] | <0.001 | <0.001 | 0.016 |

**Eslestirilmis fark: yontem − Kalkanli Koridor DQN (tum araclarin ort. gecikmesi)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Sabit sureli | 10 | -6.2 | [-32.8, +20.5] | 0.614 | 1.000 | 0.322 |
| Yesil dalga (ofset duzeltilmis) | 10 | -8.3 | [-37.1, +20.6] | 0.533 | 1.000 | 0.322 |
| Max-Pressure | 10 | -7.6 | [-41.6, +26.3] | 0.623 | 1.000 | 0.922 |
| Max-Pressure + kalkan | 10 | +131.8 | [+99.5, +164.1] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +98.5 | [+44.5, +152.5] | 0.003 | 0.026 | 0.006 |
| DQL (egitildigi haliyle) | 10 | -55.8 | [-81.4, -30.2] | <0.001 | 0.009 | 0.004 |
| DQL + guvenlik katmani | 10 | +32.6 | [+11.7, +53.5] | 0.006 | 0.051 | 0.010 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +9.4 | [-61.4, +80.1] | 0.757 | 1.000 | 0.938 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +59.2 | [+21.4, +97.1] | 0.009 | 0.061 | 0.016 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -82.1 | [-126.6, -37.6] | 0.004 | 0.036 | 0.031 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -2.5 | [-31.2, +26.2] | 0.841 | 1.000 | 1.000 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +22.0 | [-5.5, +49.6] | 0.098 | 0.590 | 0.109 |

**Eslestirilmis fark: yontem − Sabit sureli (agda gecen sure)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Yesil dalga (ofset duzeltilmis) | 10 | +8.0 | [-215.6, +231.6] | 0.937 | 1.000 | 0.375 |
| Max-Pressure | 10 | +697.1 | [+134.2, +1260.0] | 0.021 | 0.186 | 0.084 |
| Max-Pressure + kalkan | 10 | +462.8 | [+8.9, +916.6] | 0.046 | 0.279 | 0.049 |
| Yalniz kural | 10 | +1596.0 | [+1330.4, +1861.6] | <0.001 | <0.001 | 0.002 |
| DQL (egitildigi haliyle) | 10 | -430.9 | [-579.6, -282.2] | <0.001 | 0.001 | 0.002 |
| DQL + guvenlik katmani | 10 | +34.0 | [-283.7, +351.7] | 0.814 | 1.000 | 0.922 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | -332.6 | [-571.4, -93.7] | 0.012 | 0.117 | 0.027 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +1062.7 | [+210.8, +1914.6] | 0.022 | 0.186 | 0.031 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +512.8 | [-81.9, +1107.4] | 0.079 | 0.381 | 0.078 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -821.0 | [-928.4, -713.7] | <0.001 | <0.001 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | -238.3 | [-554.5, +77.9] | 0.115 | 0.381 | 0.156 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +221.0 | [-31.7, +473.8] | 0.076 | 0.381 | 0.156 |
| Kalkanli Koridor DQN, 3 egitimin ortalamasi | 7 | +363.4 | [+39.1, +687.8] | 0.034 | 0.236 | 0.031 |
| Duzeltilmis talepte egitim, 3 egitimin ortalamasi | 7 | -279.4 | [-419.4, -139.5] | 0.003 | 0.030 | 0.016 |

**Eslestirilmis fark: yontem − Sabit sureli (tum araclarin ort. gecikmesi)**, Holm ailesi = bu tablo

| Yontem | n | Ort. fark | %95 GA | p (t) | p (Holm) | p (Wilcoxon) |
|---|---|---|---|---|---|---|
| Yesil dalga (ofset duzeltilmis) | 10 | -2.1 | [-28.0, +23.8] | 0.859 | 1.000 | 0.084 |
| Max-Pressure | 10 | -1.5 | [-18.8, +15.9] | 0.852 | 1.000 | 0.695 |
| Max-Pressure + kalkan | 10 | +138.0 | [+116.6, +159.4] | <0.001 | <0.001 | 0.002 |
| Yalniz kural | 10 | +104.6 | [+52.3, +157.0] | 0.001 | 0.016 | 0.004 |
| DQL (egitildigi haliyle) | 10 | -49.7 | [-63.3, -36.0] | <0.001 | <0.001 | 0.002 |
| DQL + guvenlik katmani | 10 | +38.8 | [+17.7, +59.8] | 0.002 | 0.024 | 0.010 |
| Kalkanli Koridor DQN (egitim tohumu 1) | 10 | +6.2 | [-20.5, +32.8] | 0.614 | 1.000 | 0.322 |
| Kalkanli Koridor DQN (egitim tohumu 2) | 7 | +15.1 | [-51.3, +81.6] | 0.598 | 1.000 | 1.000 |
| Kalkanli Koridor DQN (egitim tohumu 3) | 7 | +65.0 | [+27.1, +102.9] | 0.006 | 0.052 | 0.016 |
| Duzeltilmis talepte egitim (tohum 11) | 7 | -76.4 | [-102.9, -49.8] | <0.001 | 0.005 | 0.016 |
| Duzeltilmis talepte egitim (tohum 12) | 7 | +3.3 | [-30.7, +37.3] | 0.821 | 1.000 | 1.000 |
| Duzeltilmis talepte egitim (tohum 13) | 7 | +27.8 | [+0.1, +55.4] | 0.049 | 0.295 | 0.047 |
| Kalkanli Koridor DQN, 3 egitimin ortalamasi | 7 | +28.6 | [+6.4, +50.9] | 0.020 | 0.139 | 0.031 |
| Duzeltilmis talepte egitim, 3 egitimin ortalamasi | 7 | -15.1 | [-25.4, -4.8] | 0.012 | 0.092 | 0.016 |

**Egitim tohumlari (eski egitim talebi)** (3 bagimsiz egitim, ortak 7 test tohumu): agda gecen sure dqlk_ana: 2573.2 s, dqlk_ana_t2: 4121.2 s, dqlk_ana_t3: 3571.2 s; egitimler arasi ort. 3421.9 ± 784.7 s.

**Duzeltilmis talepte egitim tohumlari** (3 bagimsiz egitim, ortak 7 test tohumu): agda gecen sure dqlk_duz_t1: 2237.4 s, dqlk_duz_t2: 2820.2 s, dqlk_duz_t3: 3279.5 s; egitimler arasi ort. 2779.0 ± 522.3 s.

