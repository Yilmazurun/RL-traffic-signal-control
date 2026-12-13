# Isinlanma analizi

Bu dosya `analiz/isinlanma_analizi.py` ile uretilir. SUMO 300 s hareketsiz kalan araci ileri
isinlar; isinlanan aracin olculen suresi kisalir. Asagida isinlanmalar koridor test araclari ve
diger araclar olarak ayrilmis, isinlanan test araclari cikarilarak koridor suresi yeniden hesaplanmistir.

## Profil: dusuk

| Yontem | Tohum | Isinlanma / kosu | Bunun test araci olan | Isinlanan test araci / kosu (100'de) | Neden: jam / yield / yanlis serit | Agda sure, tum test araclari (s) | Agda sure, isinlanmayanlar (s) |
|---|---|---|---|---|---|---|---|
| Sabit sureli | 10 | 0.0 | 0.0 | 0.0 | 0 / 0 / 0 | 1229.6 | 1229.6 |
| Yesil dalga | 10 | 0.0 | 0.0 | 0.0 | 0 / 0 / 0 | 1422.2 | 1422.2 |
| Max-Pressure | 10 | 754.0 | 0.0 | 0.0 | 60 / 632 / 62 | 1754.3 | 1754.3 |
| Max-Pressure + kalkan | 10 | 1420.1 | 0.7 | 0.6 | 782 / 467 / 171 | 3106.8 | 3080.5 |
| Yalniz kural | 10 | 372.9 | 0.0 | 0.0 | 216 / 116 / 41 | 3067.2 | 3067.2 |
| DQL | 10 | 219.6 | 6.4 | 2.9 | 0 / 218 / 1 | 879.7 | 858.2 |
| DQL + guvenlik katmani | 10 | 78.2 | 0.0 | 0.0 | 30 / 38 / 10 | 1644.9 | 1644.9 |
| Kalkanli Koridor DQN (t1) | 10 | 1.4 | 0.0 | 0.0 | 1 / 0 / 0 | 956.7 | 956.7 |
| Kalkanli Koridor DQN (t2) | 7 | 6.0 | 0.0 | 0.0 | 3 / 2 / 1 | 1043.0 | 1043.0 |
| Kalkanli Koridor DQN (t3) | 7 | 0.0 | 0.0 | 0.0 | 0 / 0 / 0 | 961.1 | 961.1 |
| Duzeltilmis egitim (t11) | 7 | 0.0 | 0.0 | 0.0 | 0 / 0 / 0 | 1413.7 | 1413.7 |
| Duzeltilmis egitim (t12) | 7 | 5.0 | 0.0 | 0.0 | 3 / 1 / 1 | 925.6 | 925.6 |
| Duzeltilmis egitim (t13) | 7 | 7.0 | 0.0 | 0.0 | 4 / 2 / 1 | 1222.2 | 1222.2 |

## Profil: orta

| Yontem | Tohum | Isinlanma / kosu | Bunun test araci olan | Isinlanan test araci / kosu (100'de) | Neden: jam / yield / yanlis serit | Agda sure, tum test araclari (s) | Agda sure, isinlanmayanlar (s) |
|---|---|---|---|---|---|---|---|
| Sabit sureli | 10 | 0.0 | 0.0 | 0.0 | 0 / 0 / 0 | 2570.0 | 2570.0 |
| Yesil dalga | 10 | 77.2 | 0.0 | 0.0 | 44 / 24 / 10 | 2643.5 | 2643.5 |
| Max-Pressure | 10 | 1187.3 | 0.0 | 0.0 | 176 / 927 / 85 | 2606.7 | 2606.7 |
| Max-Pressure + kalkan | 10 | 1605.9 | 1.1 | 1.0 | 876 / 544 / 186 | 3189.7 | 3158.9 |
| Yalniz kural | 10 | 480.1 | 0.2 | 0.2 | 285 / 127 / 68 | 4048.5 | 4036.3 |
| DQL | 10 | 398.1 | 13.2 | 8.0 | 49 / 309 / 41 | 1766.8 | 1685.3 |
| DQL + guvenlik katmani | 10 | 714.0 | 0.9 | 0.9 | 428 / 194 / 92 | 3321.7 | 3289.8 |
| Kalkanli Koridor DQN (t1) | 10 | 624.1 | 0.2 | 0.2 | 364 / 188 / 72 | 2323.5 | 2309.4 |
| Kalkanli Koridor DQN (t2) | 7 | 377.7 | 0.1 | 0.1 | 279 / 54 / 45 | 2925.3 | 2922.4 |
| Kalkanli Koridor DQN (t3) | 7 | 981.0 | 0.0 | 0.0 | 572 / 296 / 112 | 2442.7 | 2442.7 |
| Duzeltilmis egitim (t11) | 7 | 126.9 | 0.0 | 0.0 | 85 / 24 / 18 | 1827.3 | 1827.3 |
| Duzeltilmis egitim (t12) | 7 | 72.0 | 0.0 | 0.0 | 48 / 16 / 8 | 1592.0 | 1592.0 |
| Duzeltilmis egitim (t13) | 7 | 175.1 | 0.0 | 0.0 | 115 / 37 / 23 | 1814.9 | 1814.9 |

## Profil: yuksek

| Yontem | Tohum | Isinlanma / kosu | Bunun test araci olan | Isinlanan test araci / kosu (100'de) | Neden: jam / yield / yanlis serit | Agda sure, tum test araclari (s) | Agda sure, isinlanmayanlar (s) |
|---|---|---|---|---|---|---|---|
| Sabit sureli | 10 | 53.0 | 0.0 | 0.0 | 28 / 20 / 5 | 3091.2 | 3091.2 |
| Yesil dalga | 10 | 71.4 | 0.0 | 0.0 | 39 / 24 / 9 | 3099.2 | 3099.2 |
| Max-Pressure | 10 | 1544.5 | 0.4 | 0.4 | 384 / 1030 / 130 | 3788.4 | 3787.4 |
| Max-Pressure + kalkan | 10 | 1858.1 | 0.8 | 0.8 | 996 / 650 / 212 | 3554.0 | 3530.0 |
| Yalniz kural | 10 | 989.7 | 0.1 | 0.1 | 581 / 301 / 107 | 4687.2 | 4685.4 |
| DQL | 10 | 1301.5 | 5.7 | 4.7 | 543 / 619 / 140 | 2660.3 | 2556.6 |
| DQL + guvenlik katmani | 10 | 1245.7 | 0.3 | 0.3 | 757 / 338 / 151 | 3125.2 | 3105.5 |
| Kalkanli Koridor DQN (t1) | 10 | 991.7 | 0.4 | 0.4 | 580 / 293 / 119 | 2758.7 | 2744.1 |
| Kalkanli Koridor DQN (t2) | 7 | 696.9 | 0.3 | 0.3 | 485 / 136 / 76 | 4121.2 | 4116.4 |
| Kalkanli Koridor DQN (t3) | 7 | 1208.7 | 0.0 | 0.0 | 693 / 362 / 154 | 3571.2 | 3571.2 |
| Duzeltilmis egitim (t11) | 7 | 163.4 | 0.0 | 0.0 | 96 / 54 / 14 | 2237.4 | 2237.4 |
| Duzeltilmis egitim (t12) | 7 | 892.6 | 0.1 | 0.1 | 591 / 197 / 105 | 2820.2 | 2815.7 |
| Duzeltilmis egitim (t13) | 7 | 972.9 | 0.1 | 0.1 | 630 / 231 / 112 | 3279.5 | 3267.3 |

