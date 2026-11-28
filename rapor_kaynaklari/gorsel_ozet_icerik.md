# Görsel Özet İçeriği – Samsun Koridoru Trafik Işığı Kontrolü

Bu dosya, 1–2 sayfalık görsel bir özet (infografik / poster tarzı) hazırlamak için
içerik metnidir. Tüm sayılar gerçek ölçüm sonuçlarıdır; değiştirilmemelidir.
Okuyucu: proje jürisi ve hocalar (trafik ve yapay zekâ bilgisi orta düzey).

---

## Başlık

**Samsun Batıpark–Engiz Koridorunda Pekiştirmeli Öğrenme ile Trafik Işığı Kontrolü**

Alt başlık: Kalkanlı, çok metrikli, koridor farkındalıklı Derin Q-Ağı (DQN)

## Tek cümlelik ana mesaj (en üstte, büyük)

> Yeni yöntem, koridordan geçiş süresini sabit süreli ışıklara göre **%47 kısalttı**
> (20,9 dk → 11,1 dk) ve bunu kurallara yaslanmadan, ajanın kendi öğrendiği
> davranışla başardı.

---

## BÖLÜM 1 – Çalışma alanı (küçük kutu, sol üst)

- Batıpark → Engiz koridoru, ~10,3 km
- 10 sinyalize kavşak (her birinde bir yapay zekâ ajanı)
  Sırasıyla: Atakum Lisesi, Yeşilyurt AVM, Mimar Sinan, Türkiş, Ömürevleri,
  Atakent, Yenimahalle, Pelitköy, Körfez, Turgut Özal
- Kavşak tipleri: üç yollu ve göbek (dönel kavşak) tipli
- Simülasyon: SUMO 1.26, ~110.000 araç / senaryo
- Ölçüm: koridoru baştan sona geçen 100 test aracı, 5 farklı rastgele trafik senaryosu

Görsel önerisi: koridoru temsil eden yatay bir çizgi, üzerinde 10 nokta (kavşak),
soldan sağa "Batıpark → Engiz" oku.

---

## BÖLÜM 2 – Problem: Eski yapay zekâ modelinde ne vardı? (3 ikonlu kutu)

Eski DQL modeli ortalamada iyi görünüyordu ama ölçümlerde üç sorun bulundu:

1. **Kilitlenme** – Ajanlar 12000 s'lik senaryolarla eğitilmişti; trafik ise ~17000 s
   sürüyor. Eğitimde görmediği bu dönemde son kavşak (Turgut Özal) koridoru kırmızıda
   tutuyor; bazı araçlar orada **52 dakika** bekliyor.
   (ikon: kilit / durmuş araç)
2. **Güvensiz geçiş** – Işık sarı yanmadan yeşilden kırmızıya geçiyordu:
   senaryo başına ~2700 geçiş, **82 acil duruş**.
   (ikon: uyarı üçgeni)
3. **Yan yol açlığı** – Bazı yan yollar hiç yeşil almıyor, araçlar takılıp kalıyor
   (**187 "ışınlanma"** = simülasyonun takılan aracı zorla taşıması).
   (ikon: kum saati)

---

## BÖLÜM 3 – Yöntem şeması (sayfanın ortası, en büyük görsel)

Akış diyagramı (soldan sağa, döngü şeklinde):

```
 [Trafik (SUMO)] ──durum──▶ [Yapay zekâ ajanı (DQN)] ──karar──▶ [KALKAN] ──▶ [Trafik ışığı]
        ▲                                                                          │
        └──────────────────────── ödül / ceza ◀────────────────────────────────────┘
```

Kutuların içeriği:

**Durum – ajanın gördükleri**
- Her yönde **duran** araç sayısı
- Her yönde **hareket eden** araç sayısı
- Her yön **kaç saniyedir kırmızı** ("kırmızı yaşı")
- Şu anki faz ve kaç saniyedir yandığı
- **Komşu kavşakların** kuyruğu (önceki ve sonraki kavşak)

**Ajan**
- Derin Q-Ağı (Double DQN), her kavşakta ayrı ağ
- 10 ajan aynı simülasyonda **birlikte** eğitiliyor

**Kalkan (güvenlik kuralı)**
- Bir yön 90 s'dir kırmızı ve orada bekleyen araç varsa → o yöne yeşil zorunlu
- Her geçişte 5 s doğru sarı ışık
- Eğitim sırasında da açık: ajan kuralla birlikte öğreniyor

**Ödül / ceza (birleşik ödül)**
- Bekleme cezası: araçlar ne kadar süredir duruyor
- **Basınç** cezası: kavşağa giren ile çıkan araç dengesizliği
  ("aracı dolu bir yola gönderme")
- **Açlık** cezası: bir yön 60 s'den fazla kırmızıda kalırsa artan ceza
- Faz değiştirme cezası: gereksiz sık geçiş yapma

Not (şemanın altına küçük): Eski modelde yalnızca "bekleme" ve "faz değiştirme"
vardı; durumda duran/hareketli ayrımı, kırmızı yaşı ve komşu bilgisi yoktu; kalkan yoktu.

---

## BÖLÜM 4 – Sonuçlar: Koridor geçiş süresi (yatay çubuk grafik)

Başlık: "Bir araç 10,3 km'lik koridoru ortalama kaç dakikada geçiyor?"
(5 senaryo × 100 araç ortalaması; hata çubuğu = senaryolar arası standart sapma)

| Yöntem | Süre (dk) | Süre (s) | ± (s) | Sabit süreliye göre |
|---|---|---|---|---|
| Sabit süreli ışıklar (mevcut) | 20,9 | 1254 | 99 | – |
| Yeşil dalga | 18,3 | 1099 | 43 | %12 daha hızlı |
| Eski yapay zekâ (DQL) | 17,3 | 1040 | 272 | %17 daha hızlı |
| Eski yapay zekâ + sonradan kural | 11,3 | 677 | 15 | %46 daha hızlı |
| **Yeni yöntem** | **11,1** | **665** | **10** | **%47 daha hızlı** |

Grafik notları:
- Yeni yöntem çubuğu vurgulu renkte, diğerleri gri tonlarında.
- "Eski yapay zekâ" çubuğunda geniş hata çubuğu (± 272 s) görünmeli: tutarsızlığı anlatıyor.
- İsteğe bağlı dipnot: Öğrenmesiz uyarlamalı yöntem "Max-Pressure" bu koridorda
  başarısız oldu (97 dk; kalkanlı sürümü 33 dk). Grafiği bozmaması için çubuk olarak
  değil, dipnot olarak verilebilir.

---

## BÖLÜM 5 – Güvenlik ve "kim karar veriyor?" (küçük tablo veya 3 sayaç)

Senaryo başına ortalama:

| | Eski yapay zekâ | Eski + sonradan kural | **Yeni yöntem** |
|---|---|---|---|
| Acil duruş | 82 | 0 | **0** |
| Takılan araç (ışınlanma) | 187 | 0 | **0** |
| Kuralın ajanı düzeltmesi | – | **885** | **23** |

Vurgulanacak cümle:
> "Eski model + kural" ile yeni yöntem aynı hızda. Ama eskisinde iyi sonucu çoğunlukla
> kural sağlıyor (885 düzeltme); yeni yöntemde ajanın kendisi (yalnızca 23 düzeltme).

Görsel önerisi: 885 ve 23'ü iki büyük sayı olarak yan yana göstermek
(ör. 885 adet küçük nokta vs 23 adet).

---

## BÖLÜM 6 – Hangi parça ne kattı? (ablasyon, küçük yatay çubuk grafik)

Her satırda yeni yöntemden tek bir parça çıkarılıp yeniden eğitildi:

| Çıkarılan parça | Koridor süresi | Fark |
|---|---|---|
| Hiçbiri (tam yöntem) | 665 s | – |
| Duran/hareketli ayrımı + kırmızı yaşı | 666 s | süre aynı, ama kural müdahalesi 23 → 260 |
| Kalkanlı eğitim | 718 s | +53 s (istatistiksel olarak anlamlı) |
| Basınç + açlık cezası | 723 s | +57 s, kural müdahalesi 23 → 1065 |
| Komşu kavşak bilgisi | 879 s | +214 s, bir senaryoda kilitlenme |

Kısa yorum: Her parça ya süreyi ya da ajanın kurala bağımlılığını iyileştiriyor.
En kritik olanlar komşu bilgisi, birleşik ödül ve kalkanlı eğitim.

---

## BÖLÜM 7 – Üç ana bulgu (en altta, 3 kutu)

1. **%47 daha hızlı geçiş** – Koridor süresi 20,9 dk'dan 11,1 dk'ya indi;
   senaryolar arası fark çok küçük (± 10 s).
2. **Güvenli** – Acil duruş ve takılan araç sıfır; eski modeldeki kilitlenme yok.
3. **Öğrenen ajan** – Güvenlik kuralına ihtiyaç 885'ten 23'e indi: başarı kuraldan
   değil, ajanın öğrendiği davranıştan geliyor.

---

## Tasarımcı için notlar

- Renk önerisi: yeni yöntem tek bir vurgu rengi (ör. yeşil veya mavi), diğer yöntemler gri;
  sorunlar için turuncu/kırmızı.
- Sayıları yuvarlamayın; dakika değerleri bir ondalıkla verilebilir.
- Abartılı ifade kullanmayın: yeni yöntem "eski model + kural" ile **aynı hızda**
  (fark 12 s, istatistiksel olarak anlamlı değil). "Daha hızlı" değil, "aynı hızda ama
  kurala bağımlı değil" denmeli.
- Tüm sonuçlar simülasyondur (SUMO); gerçek sahada test değildir.
- Kaynak gösterimi (sayfanın en altına küçük): DQN (Mnih ve ark., 2015),
  Double DQN (van Hasselt ve ark., 2016), PressLight (Wei ve ark., 2019),
  CoLight (Wei ve ark., 2019), Advanced-XLight (Zhang ve ark., 2022),
  Kalkanlı öğrenme (Alshiekh ve ark., 2018).
- Önerilen yerleşim (A4 dikey, 2 sayfa):
  - Sayfa 1: Başlık + ana mesaj → Çalışma alanı + Problem (yan yana) → Yöntem şeması
  - Sayfa 2: Sonuç grafiği → Güvenlik sayaçları + Ablasyon (yan yana) → Üç ana bulgu
