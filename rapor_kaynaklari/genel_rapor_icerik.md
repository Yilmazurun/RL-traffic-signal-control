# Genel Rapor İçeriği – Samsun Koridoru Trafik Işığı Kontrolü

> **Bu dosyayı okuyan yapay zekâ için talimat**
>
> Bu dosya, aşağıdaki proje için **genel bir proje raporu** (PDF'e dönüştürülebilir,
> A4, yaklaşık 12–18 sayfa) hazırlaman için içerik ve yerleşim kılavuzudur.
> Daha önce aynı proje için 2 sayfalık bir "görsel özet" hazırlandı; bu rapor onun
> **ayrıntılı ve resmî** sürümüdür.
>
> - **Okuyucu:** proje jürisi ve hocalar (trafik mühendisliği ve yapay zekâ bilgisi orta düzey).
> - **Dil:** Türkçe, akademik ama sade. Kısa paragraflar, bol tablo ve şema.
> - **Sayılar gerçek ölçüm sonuçlarıdır; değiştirme, yuvarlama biçimini bozma, yeni sayı uydurma.**
>   Bir sayı bu dosyada yoksa rapora koyma.
> - Her bölümde "📊 Görsel" diye işaretlenen yerlere **şema veya grafik çiz**
>   (SVG/HTML grafik, akış şeması vb.). Grafiklerde Kalkanlı Koridor DQN tek bir vurgu renginde
>   (mavi), diğer yöntemler gri, sorunlar turuncu/kırmızı olsun.
> - "🖼️ Fotoğraf" diye işaretlenen yerlere kullanıcının eklediği kavşak görsellerini yerleştir.
> - Yöntemleri "eski / yeni" diye adlandırma. Her yöntemi kendi adıyla anlat: **DQL**,
>   **DQL + güvenlik katmanı**, **Kalkanlı Koridor DQN**. Anlatım bir gelişim sırası olsun: "DQL kullandık, sonuç bu,
>   şu sorunlar çıktı → güvenlik katmanı ekledik, sonuç bu → Kalkanlı Koridor DQN geliştirdik, sonuç bu".
> - **Ana sonuç final test protokolüdür (Bölüm 10.6).** Bölüm 10.1–10.5 ve 11, eğitim talebiyle
>   (yapay giriş kuyruğu içeren) 5 tohumluk **ön ölçümdür**; gelişim sürecini anlatmak için
>   tutulur, özet ve sonuç cümleleri Bölüm 10.6'ya dayanır.
> - Abartılı ifade kullanma. Anlamlı olmayan farkı "aynı" diye değil, "fark gösterilemedi"
>   diye yaz ve güven aralığını ver. Örnek: ön ölçümde Kalkanlı Koridor DQN ile
>   "DQL + güvenlik katmanı" arasındaki 12 s fark anlamlı bulunmadı (p = 0,15; %95 GA −6,6 … +30,5 s);
>   bu **eşitlik kanıtı değildir**.
> - İstatistik birimi **senaryodur (tohum)**. 5 tohum × 100 araç = 500 araç, bağımsız 500
>   senaryo değildir; p ve güven aralıkları tohum ortalamaları üzerinden hesaplanır (final testte
>   n = 10 veya 7 test tohumu).
> - Güncel istatistik ve düzeltilmiş tablolar: `analiz/sonuclar/ISTATISTIK.md`
>   (`python analiz\istatistik.py` ile üretilir). Kaynakça: `rapor_kaynaklari/kaynakca.md`.
> - Tüm sonuçlar **SUMO simülasyonudur**; gerçek sahada test edilmemiştir. Bunu özette ve
>   sonuçta açıkça yaz.

---

## Rapor iskeleti (önerilen sıra)

1. Kapak
2. Özet
3. Giriş ve amaç
4. Çalışma alanı: koridor ve kavşaklar (🖼️ kavşak görselleri burada)
5. Simülasyon ortamı ve ölçüm yöntemi
6. Karşılaştırılan kontrol yöntemleri (sabit süreli, yeşil dalga, Max-Pressure, DQL, DQL + güvenlik katmanı, Kalkanlı Koridor DQN)
7. DQL: sonuçlar ve tespit edilen sorunlar
8. Kalkanlı Koridor DQN: kalkanlı, çok metrikli, koridor farkındalıklı DQN
9. Eğitim süreci
10. Sonuçlar
11. Ablasyon çalışması: hangi parça ne kattı?
12. Tartışma ve sınırlamalar
13. Sonuç ve gelecek çalışmalar
14. Kaynaklar
15. Ek: hiperparametreler ve terimler sözlüğü

---

## 1. Kapak

- **Başlık:** Samsun Batıpark–Engiz Koridorunda Pekiştirmeli Öğrenme ile Trafik Işığı Kontrolü
- **Alt başlık:** Kalkanlı, çok metrikli, koridor farkındalıklı Derin Q-Ağı (DQN)
- Hazırlayan: Yılmaz Berat Ürün
- Tarih: Aralık 2026
- Kapakta küçük görsel: koridor şeması (Bölüm 4'teki şemanın sade hali).

---

## 2. Özet (yarım sayfa)

Samsun'daki Batıpark–Engiz koridoru (~10,3 km, 10 sinyalize kavşak) SUMO 1.26 ile
modellendi. Her kavşağa bir pekiştirmeli öğrenme ajanı yerleştirildi. İlk olarak bekleme
süresi ödüllü Derin Q-Öğrenme (DQL) kullanıldı. DQL ortalamada sabit süreli ışıklardan iyi görünse de ölçümlerde üç
ciddi sorun çıktı: eğitim süresinin dışında kalan dönemde **kilitlenme** (bir kavşakta
52 dk bekleme), sarı ışıksız **güvensiz faz geçişleri** (senaryo başına 82 acil duruş) ve
**yan yol açlığı** (senaryo başına 187 takılan araç).

Önce DQL modellerinin üstüne kural tabanlı bir güvenlik katmanı eklendi; süre kısaldı ama
kararların bir kısmını sürekli kural düzeltiyordu. Bu nedenle **Kalkanlı Koridor DQN** geliştirildi: zengin durum (duran/hareketli araç,
kırmızı yaşı, komşu kavşak kuyruğu), birleşik ödül (bekleme + basınç + açlık + faz
değiştirme), eğitim sırasında da açık bir güvenlik kalkanı ve 10 ajanın aynı simülasyonda
birlikte eğitilmesi.

İlk ölçümlerde araçların ağa girişte ~37 dk yapay bekleme yaptığı görüldü. Sebep talep
dosyasındaki araç ekleme ayarlarıydı. Bu düzeltildi ve **final test**, düzeltilmiş sentetik
talepten üretilen **üç trafik profiliyle (düşük / orta / yüksek)**, eğitimden ayrı **10 test
tohumuyla** ve tüm yöntemlere aynı faz, sarı ve asgari yeşil kurallarıyla yapıldı.

**Sonuç (final test):**

- **Düşük trafikte** Kalkanlı Koridor DQN koridor süresini sabit süreli programa göre
  **%22 kısalttı** (1230 s → 957 s; fark −273 s, %95 GA −373 … −173 s, Holm p = 0,001). Ağdaki
  tüm araçların ortalama gecikmesi de 133 s'den 48 s'ye indi.
- **Orta ve yüksek trafikte** eski (yapay kuyruklu) talepte eğitilen model sabit programdan
  anlamlı biçimde farklı **bulunmadı**. Aynı yöntem **düzeltilmiş talepte yeniden eğitilince**
  (3 bağımsız eğitim) orta trafikte koridor süresi sabite göre **ortalama 837 s (~%32) kısaldı**
  (%95 GA −1073 … −602 s, Holm p = 0,002) ve ağ geneli gecikme 96 s azaldı.
- **Güvenlik:** Kalkanlı Koridor DQN'de sarısız geçiş ve acil duruş **0**. Kalkanın müdahale
  oranı kararların %1,2–4,8'i (DQL + güvenlik katmanında %5,1–7,8). Yalnız kuralla (öğrenmesiz)
  kontrol en kötü sonucu verdi; başarı kuraldan değil öğrenmeden geliyor.
- **Sınırlar:** Üç eğitim tohumu arasında belirgin fark var. Yüksek trafikte öğrenen yöntemlerde
  yan yollarda araç ışınlanması (sıkışma) sık görülüyor. Talep sentetiktir ve tüm sonuçlar
  **SUMO simülasyonudur**, gerçek sahada denenmemiştir.

📊 Görsel: Özetin yanına 3 büyük sayı kartı: **%22** düşük trafikte daha hızlı · **0** acil duruş / sarısız geçiş · **%32** düzeltilmiş talepte eğitimle orta trafikte daha hızlı.

---

## 3. Giriş ve amaç

- Kentsel koridorlarda sabit süreli sinyal programları trafik talebindeki değişime uyum
  sağlayamaz; ardışık kavşaklar arasında koordinasyon zordur.
- Pekiştirmeli öğrenme (RL), ajanın trafikle etkileşerek "hangi durumda hangi faza geçmeli"
  politikasını kendi öğrenmesini sağlar.
- **Amaç:** Batıpark–Engiz koridorundaki 10 kavşak için, koridordan geçiş süresini kısaltan,
  güvenli (sarı geçişli, kilitlenmesiz, yan yolları aç bırakmayan) ve kurallara değil
  öğrenmeye dayanan bir sinyal kontrolü geliştirmek.
- **Araştırma soruları:**
  1. RL tabanlı kontrol, sabit süreli ve yeşil dalga programlarına göre koridor süresini ne kadar kısaltır?
  2. DQL'de görülen sorunlar (kilitlenme, güvensiz geçiş, açlık) nasıl giderilir?
  3. Kalkanlı Koridor DQN'in her bileşeni sonuca ne katıyor? (ablasyon)
  4. Sonuç farklı trafik yoğunluklarında ve ağın geneli için de geçerli mi? (final test, Bölüm 10.6)

---

## 4. Çalışma alanı: koridor ve kavşaklar

- Güzergâh: **Batıpark → Engiz**, yaklaşık **10,3 km**
- **10 sinyalize kavşak**, her birinde ayrı bir yapay zekâ ajanı
- Kavşak tipleri: **üç yollu** ve **göbek (dönel)** kavşaklar; hepsi 6 fazlı sinyal programına
  sahip (3 yeşil faz + her birinin sarı geçiş fazı). Ajan her kavşakta 3 eylemden
  (3 yeşil faz) birini seçer.
- **Ağ geometrisi kaynağı:** SUMO ağı **OpenStreetMap** verisinden türetildi (© OpenStreetMap
  katkıcıları, ODbL) ve SUMO netedit 1.26 ile düzenlendi (kavşak fazları, şeritler, detektörler).
  Ağ dosyasında UTM 37N projeksiyonu ve 35,98–36,27° D / 41,34–41,54° K sınırları kayıtlıdır;
  yol tipleri OSM etiketleridir (ör. `highway.trunk`). Düzenleme sırasında koridor gerçek konumuna
  göre yaklaşık 1 km kaymış ve yer yer biçimi bozulmuştur. Kavşak sırası ve aralarındaki mesafe
  oranları gerçek Atatürk Bulvarı ile tutarlıdır (Ek C).

| Sıra | Kavşak | Tip |
|---|---|---|
| 1 | Atakum Lisesi | Göbek (dönel) |
| 2 | Yeşilyurt AVM | Göbek (dönel) |
| 3 | Mimar Sinan | Üç yollu |
| 4 | Türkiş | Üç yollu |
| 5 | Ömürevleri | Üç yollu |
| 6 | Atakent | Üç yollu |
| 7 | Yenimahalle | Göbek (dönel) |
| 8 | Pelitköy | Göbek (dönel) |
| 9 | Körfez | Üç yollu |
| 10 | Turgut Özal | Göbek (dönel) |

📊 Görsel – Koridor şeması: soldan sağa yatay bir çizgi, üzerinde 10 nokta, isimler
dönüşümlü olarak çizginin altında/üstünde. Sol uç "Batıpark", sağ uç "Engiz" (ok ile).
Göbek kavşaklar daire, üç yollu kavşaklar üçgen/T simgesiyle gösterilebilir.
Turgut Özal turuncu renkte (DQL ölçümlerinde kilitlenmenin yaşandığı kavşak).

🖼️ Fotoğraf – Örnek kavşak (yan yana iki görsel, ortak başlık):

- **Şekil A (sol):** Kavşağın uydu görüntüsü (gerçek durum). Dosya: `2.png`
- **Şekil B (sağ):** Aynı kavşağın SUMO'daki modeli. Dosya: `1.png`.
  Görselde trafik ışıklarının durma çizgileri (yeşil/kırmızı çizgiler) ve göbek
  etrafındaki şeritler görülüyor; turkuaz şeritler detektör (algılayıcı) alanlarıdır.
- Başlık önerisi: "Şekil X. [KAVŞAK ADI] göbek kavşağı: uydu görüntüsü (solda) ve SUMO
  modeli (sağda). Turkuaz alanlar ajanın durumunu okuduğu E2 detektörleridir."
- Altına kısa açıklama: gerçek ağ geometrisi şerit sayısı, göbek ve yan yol bağlantılarıyla
  SUMO'ya aktarıldı; ajan bu detektörlerden araç sayılarını okur.

> Not (kullanıcıya): `[KAVŞAK ADI]` yerine görseldeki kavşağın adını yaz.

---

## 5. Simülasyon ortamı ve ölçüm yöntemi

**Ortam**

- Simülatör: Eclipse **SUMO 1.26.0**, Python ile **TraCI** üzerinden kontrol
- Ajanlar: PyTorch ile yazılmış Derin Q-Ağları
- Arka plan trafiği: senaryo başına **~110.000 araç**
- Durum bilgisi: kavşak yaklaşımlarına yerleştirilmiş **E2 (alan) detektörleri**

**Ön ölçüm düzeni (eğitim talebi, 5 tohum; Bölüm 10.1–10.5 ve 11).** Final test düzeni
farklıdır ve Bölüm 10.6'da verilir (3 talep profili, 10 test tohumu, ağ geneli metrikler).

| Koşul | Değer |
|---|---|
| Ağ | Aynı ağ dosyası; yeşil dalgada yalnızca faz süreleri/ofsetler farklı |
| Arka plan trafiği | Aynı talep dosyası |
| Test araçları | Koridoru baştan sona geçen **100 test aracı**, aynı kalkış planı |
| Rastgelelik | **5 farklı SUMO tohumu** (1–5) → yöntem başına 500 araç yolculuğu; istatistik birimi tohumdur (n = 5), araç değil |
| Tamamlanma | Tüm koşularda 500/500 araç vardı (eksik araç yok) |
| Eğitim/ölçüm ayrımı | Eğitim tohumları 1001, 1002, …; ölçüm tohumları (1–5) ile çakışmaz |

**Ana metrik – "Koridorda geçen süre":** test aracının ağa girdiği andan koridorun sonuna
vardığı ana kadar geçen süre.

**Güvenlik metrikleri (senaryo başına):**

- **Acil duruş:** aracın kırmızıya dönen ışıkta fiziksel sınırın ötesinde fren yapması
- **Işınlanma:** SUMO'nun çok uzun süre kilitli kalan aracı zorla ileri taşıması (sıkışma / açlık belirtisi)
- **Sarısız geçiş:** bir bağlantının sarı yanmadan yeşilden kırmızıya dönmesi
- **Kural müdahalesi:** güvenlik kalkanının ajanın kararını değiştirme sayısı

**Giriş kuyruğu notu:** Eğitim talebiyle yapılan bu ölçümde test araçları planlanan zamanda
ağa giremeyip girişte ortalama **~2200 s (36,6 dk)** bekliyor; bu değer yöntemler arasında
neredeyse aynıdır (2197–2209 s). İnceleme sonucunda nedenleri bulundu
(`arac_talepleri/talep_profilleri.py`):
(1) talep akışlarında `departLane`/`departSpeed` tanımsız olduğu için SUMO araçları en sağ
şeritten ve 0 hızla sokuyor; Batıpark girişinde zirvede 0,65 araç/s bu yolla sokulamıyor;
(2) beş akışta `end` yerine `number="12000"` yazılmış, bu akışlar 12000 s'de bitmiyor;
(3) eğitim talebi bazı sinyalli girişlerde (özellikle Turgut Özal yaklaşımları) kapasiteyi aşıyor.
Bu tablo yapay giriş gecikmesi içerdiği için **final değerlendirme düzeltilmiş talep
profilleriyle ayrıca yapıldı (Bölüm 10.6)**; giriş gecikmesi, ağda geçen süre ve toplam süre
orada ayrı verilir. Talep gerçek sayıma dayanmaz, **sentetiktir**.

📊 Görsel: Ölçüm düzeneği şeması – "Planlanan kalkış → [giriş kuyruğu ~37 dk, tüm
yöntemlerde aynı] → Ağa giriş → [KORİDORDA GEÇEN SÜRE = ana metrik] → Engiz'e varış"
şeklinde bir zaman çizgisi.

---

## 6. Karşılaştırılan kontrol yöntemleri

| Yöntem | Kısa açıklama | Öğrenme var mı? |
|---|---|---|
| **Sabit süreli (mevcut)** | Her kavşakta önceden belirlenmiş sabit faz süreleri | Hayır |
| **Yeşil dalga** | Ardışık kavşakların yeşil başlangıçları ofsetlerle kaydırılır, ana yönde araç dalgası art arda yeşile denk gelir (ofset işareti hatası düzeltilmiş sürüm kullanıldı) | Hayır |
| **Max-Pressure** | Her karar anında "giren – çıkan araç" basıncı en yüksek fazı seçen öğrenmesiz uyarlamalı yöntem | Hayır |
| **Max-Pressure + kalkan** | Aynı yöntem, Kalkanlı Koridor DQN ile aynı kurallarla: 20 s asgari yeşil, 5 s sarı, 90 s azami kırmızı (adil karşılaştırma) | Hayır + kural |
| **Yalnız kural** | Ajan yok: mevcut faz korunur, yalnız kalkan (90 s azami kırmızı) devreye girer. Başarının kuraldan mı öğrenmeden mi geldiğini ayırmak için | Hayır + kural |
| **DQL** | Her kavşakta ayrı DQN; durum = detektör kuyrukları + faz, ödül = bekleme süresi; her ajan tek başına eğitildi | Evet |
| **DQL + güvenlik katmanı** | Aynı DQL modelleri, ölçümde üstlerine güvenlik kuralı (doğru sarı + azami kırmızı) eklendi; yeniden eğitim yok | Evet + kural |
| **Kalkanlı Koridor DQN** | Kalkanlı, çok metrikli, koridor farkındalıklı DQN (Bölüm 8) | Evet |

📊 Görsel: Altı yöntemi "öğrenme yok → kural → öğrenme" ekseninde gösteren küçük bir yatay şema.

---

## 7. DQL: sonuçlar ve tespit edilen sorunlar

İlk olarak her kavşakta ayrı bir DQL ajanı eğitildi (durum: detektör kuyrukları + aktif faz;
ödül: kavşaktaki toplam bekleme süresi; her ajan, diğer kavşaklar sabit programdayken tek
başına ve 12.000 s'lik bölümlerle eğitildi). DQL koridor ölçümünde ortalama **1040 s
(17,3 dk)** ile sabit süreliden %17 hızlı çıktı. Ancak ayrıntılı ölçümde üç sorun görüldü.

### 7.1 Kilitlenme – 52 dk bekleme (Turgut Özal)

- Ajanlar **12.000 s**'lik bölümlerle eğitildi; giriş kuyruğu nedeniyle trafik ise
  **~17.000 s** sürüyor. "Talep bitti, kuyruk boşalıyor" dönemini ajanlar hiç görmedi.
- Bu dönemde son kavşak Turgut Özal, koridor yönüne yeşil veren fazı neredeyse hiç seçmiyor.

Araçları ağa giriş zamanına göre ayırınca (5 tohum, ortalama koridor süresi):

| Yöntem | 0–12.000 s arasında girenler (n≈354) | 12.000 s sonrası girenler (n≈146) |
|---|---|---|
| Sabit süreli | 1150 s | 1507 s |
| Yeşil dalga (düzeltilmiş) | 1071 s | 1168 s |
| DQL | 789 s | **1653 s** (en kötü 96 dk) |
| DQL + güvenlik katmanı | 693 s | 640 s |

Tohum 4'te ayrıntı:

| Giriş zamanı | DQL koridor süresi | Bunun Turgut Özal'da beklenen kısmı |
|---|---|---|
| 0–12.000 s | ~600 s | ~13 s |
| 12.000–15.000 s | 4102 s | **3143 s (52 dk)** |

📊 Görsel: İki grup (0–12.000 s / 12.000 s sonrası) için gruplanmış çubuk grafik; DQL'in
ikinci çubuğu turuncu ve belirgin şekilde uzun.

### 7.2 Güvensiz geçiş – 82 acil duruş / senaryo

- Ağdaki sarı fazlar yalnızca döngüdeki **bir sonraki** faza göre tasarlanmıştı. Ajan fazları
  serbest sırayla seçince (ör. 0→4) bazı bağlantılar sarı yanmadan kırmızıya geçti.
- Ayrıca DQL eğitiminde sarı süresi 3 s idi; mevcut programda 5 s.
- Sonuç: senaryo başına **~2686 sarısız geçiş**, **82 acil duruş**.

### 7.3 Yan yol açlığı – 187 ışınlanma / senaryo

- Ödül yalnızca yerel bekleme olduğundan ve azami kırmızı süresi tanımlı olmadığından bazı
  yan yollar (ör. Yeşilyurt AVM ve Pelitköy yan yolları) uzun süre yeşil almadı.
- Takılan araçlar simülasyon tarafından zorla taşındı: senaryo başına **187 ışınlanma**.

### 7.4 DQL'in ortalaması yanıltıcı

Medyan araç DQL'de 693 s, güvenlik katmanlı sürümde 671 s ile neredeyse aynı sürede geçiyor.
Ortalamayı yükselten, kilitlenme dönemindeki çok uzun bekleyen araçlar. Tohumlar arası
sapma ±272 s (diğer yöntemlerin 3–25 katı).

### 7.5 DQL + güvenlik katmanı

Bu sorunlar için DQL modellerinin üstüne, yeniden eğitim yapmadan kural tabanlı bir
güvenlik katmanı eklendi ve aynı koşullarda ölçüldü:

| | Ort. koridor süresi | Acil duruş / koşu | Işınlanma / koşu |
|---|---|---|---|
| DQL | 1040 s | 82 | 187 |
| Sadece sarı düzeltmesi | ort. 1229 s (907–1679 s) | ~0 | ~200 |
| Sarı + azami kırmızı (DQL + güvenlik katmanı) | 677 s | 0 | 0 |

- Sarı düzeltmesi acil duruşları sıfırlıyor ama süreyi iyileştirmiyor.
- Azami kırmızı kuralı kilitlenmeyi ve açlığı kırıyor; kazancın neredeyse tamamı buradan.
- **Ama** kural senaryo başına **~885 kez** ajanın kararını değiştiriyor (kararların kabaca %5'i).
  Yani iyi sonucu çoğunlukla kural sağlıyor. Hedef, aynı sonucu ajanın kendisinin öğrenmesiydi;
  bu, Kalkanlı Koridor DQN'in çıkış noktası oldu.

📊 Görsel: Üç ikonlu sorun kartı (kilit – 52 dk, uyarı üçgeni – 82, kum saati – 187).

---

## 8. Kalkanlı Koridor DQN: kalkanlı, çok metrikli, koridor farkındalıklı DQN

### 8.1 Genel mimari

📊 Görsel – Ana döngü şeması (raporun en önemli şeması, tam genişlik):

```
 ┌──────────────┐  durum   ┌─────────────────────┐  karar  ┌──────────────┐ uygula ┌──────────────┐
 │ Trafik (SUMO)│ ───────▶ │ Yapay zekâ ajanı    │ ──────▶ │   KALKAN     │ ─────▶ │ Trafik ışığı │
 │   + TraCI    │          │ (Double DQN)        │         │güvenlik kuralı│        │ (5 s sarı)   │
 └──────────────┘          └─────────────────────┘         └──────────────┘        └──────────────┘
        ▲                                                                                  │
        └──────────────────────────── ödül / ceza ◀────────────────────────────────────────┘
```

Altında 4 kutu: **Durum**, **Ajan**, **Kalkan**, **Ödül** (aşağıdaki alt bölümler). DQL'de olmayıp
bu modelde eklenen öğeler "eklendi" etiketiyle işaretlensin.

📊 Görsel – Çok ajanlı yapı: 10 kavşak yan yana, her birinin üstünde bir "DQN" kutusu;
her ajandan bir önceki ve bir sonraki kavşağa kesikli oklar ("komşu kuyruğu"). Tümü tek bir
"SUMO simülasyonu" çerçevesi içinde ("10 ajan birlikte eğitiliyor").

### 8.2 Durum (ajanın gördükleri, kavşak başına)

| Bileşen | Normalizasyon | DQL'de var mı? | Esin kaynağı |
|---|---|---|---|
| Her detektör grubunda **duran** araç sayısı | /40 | Kısmen (yalnızca kuyruk) | Advanced-XLight |
| Her detektör grubunda **hareket eden** araç sayısı | /40 | Hayır – **eklendi** | Advanced-XLight |
| Her eylem için "kaç saniyedir yeşil almadı" (**kırmızı yaşı**) | /120 | Hayır – **eklendi** | – |
| Mevcut faz (one-hot) ve fazın süresi | /60 | Faz var | – |
| Koridordaki **önceki ve sonraki kavşağın** ana yol kuyruğu | /40 | Hayır – **eklendi** | CoLight (sade hali) |

### 8.3 Eylem

- Her kavşakta 3 eylem = 3 yeşil faz.
- Karar aralığı 10 s; bir faz en az 20 s yeşil kalır (asgari yeşil).
- Faz değişirken yeşilden kırmızıya dönen **her** bağlantı 5 s sarı yanar (doğru sarı geçiş).

### 8.4 Ödül (birleşik ödül)

```
maliyet = w_bekleme · bekleme/1000 + w_basınç · |basınç|/100 + w_açlık · açlık + 0,5 · faz_değişti
ödül    = max(−10, −0,1 · maliyet)
```

(w_bekleme = w_basınç = w_açlık = 1,0)

| Terim | Tanım | Neyi engeller | DQL'de var mı? |
|---|---|---|---|
| **Bekleme** | Detektör alanındaki araçların toplam bekleme süresi | Uzun bekleme | Vardı |
| **Basınç** | Tüm kontrollü bağlantılar için (giriş şeridi araç − çıkış şeridi araç) toplamı | Aracı dolu yola gönderme, kavşaklar arası tıkanma | **Eklendi** (PressLight) |
| **Açlık** | Bekleyen aracı olan en uzun kırmızı bağlantının 60 s'yi aşan kısmı (/30) | Yan yolun hiç yeşil almaması | **Eklendi** |
| **Faz değiştirme** | Faz değiştiyse 0,5 | Gereksiz sık geçiş | Vardı |

**Ham kayıtla doğrulama (faz değiştirme terimi):** DQL'in ödülü
`DQL_bekleme_suresi/train_bekleme_suresi.py` içinde `ödül = −bekleme/1000 − 0,5·[seçilen eylem ≠ önceki eylem]`
olarak tanımlıdır (`SWITCH_PENALTY = 0.5`, 15 Mayıs 2026 commit 52372aa'dan beri; DQL modelleri
bundan sonra eğitildi). Yani faz değiştirme terimi DQL'de **vardır** ve ölçeklenmeden 0,5'tir.
Kalkanlı Koridor DQN'de aynı 0,5 maliyetin içindedir ve 0,1 ölçekle çarpıldığı için ödüle etkisi 0,05'tir.

📊 Görsel: Ödülü dört parçalı "terazi" veya yığılmış çubuk olarak gösteren şema.

### 8.5 Kalkan (güvenlik kuralı) – kalkanlı pekiştirmeli öğrenme

- **Kural:** Bir bağlantı **90 s**'dir kırmızıysa ve onu kullanmak için bekleyen araç varsa,
  ajanın seçimi o bağlantıya yeşil veren eylemle değiştirilir.
- **Doğru sarı:** her geçişte 5 s sarı (her zaman açık).
- **Fark:** "DQL + güvenlik katmanı"nda kural yalnızca ölçümde, sonradan eklenmişti. Burada kalkan
  **eğitim sırasında da açık**; ajan, kalkanın gerçekte uyguladığı eylemle öğrenir
  (Alshiekh ve ark., 2018). Böylece ajan, kalkanı tetiklemeyen davranışı kendi öğrenir.

**Kuralların öncelik sırası** (90 s azami kırmızı, 20 s asgari yeşil ve 5 s sarı birlikteyken):

1. **Sarı kesilmez.** Sarı süren bir kavşakta karar verilmez; sarı bitince hedef yeşile geçilir.
2. **Asgari yeşil kalkandan önce gelir.** Bir faz 20 s dolmadan ne ajan ne kalkan karar verebilir.
3. **Kararlar 10 s'lik anlarda verilir.**
4. **Kalkan:** karar anında, ≥ 90 s kırmızı ve durarak bekleyen aracı olan bağlantılar arasından
   **en uzun süredir kırmızı olan** seçilir. Ajanın önerisi ona yeşil veriyorsa değiştirilmez;
   vermiyorsa, aç bağlantılardan en çoğuna yeşil veren eylem uygulanır (eşitlikte küçük indeks).
5. Faz değişirse yeşilden kırmızıya dönen her bağlantı 5 s sarı yanar; iki fazda da yeşil olan
   bağlantılar yeşil kalır, yeni yeşil sarıdan sonra yanar.

Bu yüzden 90 s **bir tetik eşiğidir, kesin üst sınır değildir**: bekleyen aracı olan bir yaklaşımın
en uzun kırmızısı 2 eylemli kavşakta 90 + 10 + 5 = **105 s**, 3 eylemli kavşakta (başka bir aç
yaklaşım önce hizmet alırsa) 90 + 30 + 5 = **125 s** olabilir. Bu sınırlar otomatik testlerle
doğrulandı (`testler/test_kalkan_ve_faz.py`: hep ana yolu isteyen ve rastgele davranan ajanlar;
`testler/test_senaryo_sumo.py`: gerçek ağda, yüksek talep altında, 10 kavşakta hep ana yolu isteyen
ajan → 524 kalkan tetiklenmesi, tetikten yeşile en uzun 35 s, geçiş çatışması / sarısız geçiş /
fiziksel çarpışma / acil duruş 0; ayrıntı Bölüm 10.7). Bunlar kuralın simülasyondaki davranışını doğrular; **gerçek bir
güvenlik garantisi iddia edilmez.**

📊 Görsel: Karar akış şeması:
"Ajan eylem önerir → [Herhangi bir bağlantı ≥ 90 s kırmızı VE bekleyen araç var mı?]
 → Hayır: ajanın eylemi uygulanır / Evet: o bağlantıya yeşil veren eylem uygulanır
 → Faz değişiyorsa 5 s sarı → Uygulanan eylem deneyim belleğine kaydedilir".

### 8.6 Öğrenme algoritması: Double DQN

- **DQN (Mnih ve ark., 2015):** Q(s, a) değerini sinir ağıyla tahmin eder; deneyim belleği
  (replay memory) ve hedef ağ ile kararlı öğrenme.
- **Double DQN (van Hasselt ve ark., 2016):** Eylemi politika ağı seçer, değerini hedef ağ
  ölçer; DQN'deki Q değerlerinin aşırı iyimser tahminini azaltır.

```
DQN hedefi (DQL):  y = r + γ · max_a' Q_hedef(s', a')
Double DQN hedefi (Kalkanlı Koridor DQN): y = r + γ · Q_hedef(s', argmax_a' Q_politika(s', a'))
```

- Ağ mimarisi DQL ile **aynı** (2 gizli katman × 128 nöron, ReLU), böylece fark
  yalnızca durum, ödül ve eğitim ortamından gelir.
- Her kavşakta ayrı ağ (10 ajan), hepsi aynı simülasyonda eş zamanlı eğitilir.

📊 Görsel: Sinir ağı şeması: Girdi (durum vektörü) → 128 → 128 → 3 çıktı (her eylemin Q değeri).
Yanında politika ağı / hedef ağ / deneyim belleği üçgeni.

### 8.7 DQL ile Kalkanlı Koridor DQN'in karşılaştırması

| Konu | DQL | Kalkanlı Koridor DQN |
|---|---|---|
| Algoritma | DQN | **Double DQN**, Huber kaybı |
| Durum | Detektör kuyrukları + faz | + duran/hareketli ayrımı, kırmızı yaşı, komşu kavşak kuyruğu |
| Ödül | Bekleme (+ faz değiştirme) | **Birleşik:** bekleme + basınç + açlık + faz değiştirme |
| Eğitim ortamı | Her ajan tek başına, diğerleri sabit programda | **10 ajan aynı simülasyonda birlikte** |
| Bölüm uzunluğu | 12.000 s (boşalma dönemi yok) | **19.000 s** (talep sonrası boşalma dahil) |
| Güvenlik kuralı | Yok (sonradan eklenebiliyor) | **Kalkan eğitimde de açık** |
| Sarı süresi | 3 s, yalnızca döngüdeki sonraki faza göre | **5 s, her geçişte doğru sarı** |
| Epsilon azalması | Adım başına (ilk bölümün ortasında 0,05'e iniyordu) | **Bölüm başına** (1,0 → 0,05, ~20 bölüm) |
| Öğrenme oranı | 0,001 | 0,0005 |
| Hedef ağ güncellemesi | 5 bölümde bir | 1000 adımda bir |
| Ağ | 2 × 128 | 2 × 128 (aynı) |

---

## 9. Eğitim süreci

- **30 bölüm**, her bölüm 19.000 s simülasyon, ~110.000+ araç
- Toplam eğitim süresi (ana koşu): **yaklaşık 9,9 saat** (bölüm başına ~20 dk)
- Eğitim parça parça (kaldığı yerden devam ettirilebilir checkpoint'lerle) yapıldı.
- Eğitim tohumları 1001–1030; ölçüm tohumları 1–5 ile çakışmaz.

**Öğrenme eğrisi (ana koşu, `egitim_log.csv`):**

| Bölüm | Epsilon | Varan araç | Ort. seyahat süresi (s, tüm araçlar) | Işınlanma | Ort. ödül | Kalkan müdahalesi |
|---|---|---|---|---|---|---|
| 1 | 1,000 | 106.604 | 295,77 | 14 | −0,4075 | 984 |
| 2 | 0,850 | 108.391 | 230,06 | 0 | −0,3295 | 942 |
| 3 | 0,722 | 108.938 | 182,39 | 33 | −0,2661 | 760 |
| 4 | 0,614 | 108.838 | 167,06 | 95 | −0,2484 | 593 |
| 5 | 0,522 | 109.930 | 161,29 | 91 | −0,2342 | 437 |
| 6 | 0,444 | 111.696 | 147,35 | 57 | −0,2048 | 319 |
| 7 | 0,377 | 111.834 | 147,17 | 69 | −0,2020 | 277 |
| 8 | 0,321 | 112.441 | 142,95 | 71 | −0,1961 | 274 |
| 9 | 0,272 | 113.652 | 132,40 | 59 | −0,1810 | 256 |
| 10 | 0,232 | 113.296 | 141,48 | 70 | −0,1884 | 202 |
| 11 | 0,197 | 114.706 | 127,95 | 34 | −0,1609 | 152 |
| 12 | 0,167 | 114.035 | 135,02 | 45 | −0,1660 | 163 |
| 13 | 0,142 | 114.733 | 126,04 | 30 | −0,1568 | 97 |
| 14 | 0,121 | 115.402 | 111,91 | 7 | −0,1351 | 116 |
| 15 | 0,103 | 115.394 | 114,48 | 13 | −0,1350 | 107 |
| 16 | 0,087 | 115.472 | 117,74 | 20 | −0,1373 | 131 |
| 17 | 0,074 | 116.101 | 100,50 | 2 | −0,1174 | 89 |
| 18 | 0,063 | 116.583 | 106,60 | 3 | −0,1254 | 85 |
| 19 | 0,054 | 115.934 | 107,67 | 16 | −0,1268 | 121 |
| 20 | 0,050 | 116.086 | 104,46 | 2 | −0,1207 | 98 |
| 21 | 0,050 | 116.221 | 104,17 | 3 | −0,1197 | 100 |
| 22 | 0,050 | 116.165 | 103,74 | 0 | −0,1187 | 86 |
| 23 | 0,050 | 115.900 | 104,32 | 0 | −0,1175 | 52 |
| 24 | 0,050 | 116.262 | 102,16 | 0 | −0,1175 | 77 |
| 25 | 0,050 | 115.841 | 104,12 | 0 | −0,1160 | 86 |
| 26 | 0,050 | 115.575 | 107,46 | 6 | −0,1207 | 95 |
| 27 | 0,050 | 116.315 | 100,78 | 0 | −0,1164 | 101 |
| 28 | 0,050 | 116.220 | 101,21 | 0 | −0,1163 | 82 |
| 29 | 0,050 | 116.088 | 105,33 | 0 | −0,1187 | 58 |
| 30 | 0,050 | 116.274 | 98,55 | 0 | −0,1117 | 59 |

Not: Bu tablodaki "ortalama seyahat süresi" ağdaki **tüm araçların** ortalamasıdır (eğitim
göstergesi); koridor test araçlarının süresi değildir. Eğitimde kalkan müdahalesi bölüm
başına sayılır; ölçümdeki 23 ise ölçüm senaryosu başınadır.

📊 Görsel – Öğrenme eğrileri (2×2 küçük grafik, x ekseni = bölüm 1–30):
1. Ortalama seyahat süresi (295,77 → 98,55 s, düşüyor)
2. Ortalama ödül (−0,41 → −0,11, yükseliyor)
3. Kalkan müdahalesi (984 → 59, düşüyor: ajan kuralı "içselleştiriyor")
4. Epsilon (1,0 → 0,05)
Yorum cümlesi: "Ajan ilerledikçe hem trafik akışı iyileşiyor hem de güvenlik kalkanına
daha az ihtiyaç duyuyor; ~20. bölümden sonra eğri düzleşiyor."

---

## 10. Sonuçlar

> Bölüm 10.1–10.5 **ön ölçümdür** (eğitim talebi, yapay giriş kuyruğu, 5 tohum). Ana sonuç Bölüm 10.6'dadır.

### 10.1 Koridor geçiş süresi (ön ölçüm)

Bir araç 10,3 km'lik koridoru ortalama kaç dakikada geçiyor? (5 senaryo × 100 araç;
± = senaryolar arası standart sapma)

| Yöntem | Süre (s) | Süre (dk) | ± (s) | Ort. hız | Medyan | En yavaş araç | Sabit süreliye göre |
|---|---|---|---|---|---|---|---|
| Sabit süreli (mevcut) | 1254 | 20,9 | 99 | 29,6 km/sa | 1203 s | 3206 s (53,4 dk) | referans |
| Yeşil dalga (ofset düzeltilmiş) | 1099 | 18,3 | 43 | 33,8 km/sa | 1070 s | 1842 s (30,7 dk) | %12 daha hızlı |
| DQL | 1040 | 17,3 | 272 | 35,7 km/sa | 693 s | 5786 s (96,4 dk) | %17 daha hızlı, tutarsız |
| DQL + güvenlik katmanı | 677 | 11,3 | 15 | 54,8 km/sa | 671 s | 933 s (15,6 dk) | %46 daha hızlı |
| **Kalkanlı Koridor DQN** | **665** | **11,1** | **10** | **55,8 km/sa** | **658 s** | **1058 s (17,6 dk)** | **%47 daha hızlı** |
| Max-Pressure (öğrenmesiz) | 5842 | 97,4 | 242 | 6,4 km/sa | 5508 s | 12018 s | %366 daha yavaş |
| Max-Pressure + kural | 1967 | 32,8 | 812 | 18,9 km/sa | 1738 s | 9173 s | %57 daha yavaş |

📊 Görsel – Ana grafik: yatay çubuk grafik (dakika), ilk 5 yöntem; hata çubukları ile.
Kalkanlı Koridor DQN mavi ve vurgulu satırda, diğerleri gri; DQL'in hata çubuğu turuncu ve
geniş. Max-Pressure grafiği bozmaması için çubuk olarak değil dipnot olarak verilsin:
"Öğrenmesiz Max-Pressure bu koridorda başarısız oldu (97 dk; kalkanlı sürümü 33 dk)."

**İstatistik notu:** Kalkanlı Koridor DQN ile "DQL + güvenlik katmanı" arasındaki eşleştirilmiş
fark +11,9 s, **%95 güven aralığı −6,6 … +30,5 s**, p = 0,15 (n = 5 tohum). Fark gösterilemedi;
bu **eşitlik kanıtı değildir**: güven aralığı, Kalkanlı Koridor DQN lehine 30 s'ye kadar bir farkı
da dışlamıyor. Medyan sütunu 500 aracın birleşik medyanıdır.

### 10.2 Tohum (senaryo) bazında sonuçlar (s)

| Yöntem | Tohum 1 | Tohum 2 | Tohum 3 | Tohum 4 | Tohum 5 | Ortalama | Std. sapma |
|---|---|---|---|---|---|---|---|
| Sabit süreli | 1166 | 1279 | 1322 | 1366 | 1137 | 1254 | 99 |
| Yeşil dalga (düzeltilmiş) | 1031 | 1106 | 1135 | 1136 | 1087 | 1099 | 43 |
| DQL | 820 | 926 | 1037 | 1507 | 908 | 1040 | 272 |
| DQL + güvenlik katmanı | 684 | 679 | 656 | 672 | 696 | 677 | 15 |
| **Kalkanlı Koridor DQN** | **661** | **654** | **661** | **675** | **675** | **665** | **10** |

📊 Görsel: Çizgi/nokta grafiği; x = tohum 1–5, y = süre. Kalkanlı Koridor DQN düz ve alçak bir
çizgi; DQL tohum 4'te sıçrıyor (1507 s).

### 10.3 Dağılım

📊 Görsel: Her yöntem için kutu grafiği (en kısa – medyan – ortalama – en uzun):

| Yöntem | En kısa | Medyan | Ortalama | En uzun |
|---|---|---|---|---|
| Sabit süreli | 653 s | 1203 s | 1254 s | 3206 s |
| Yeşil dalga (düzeltilmiş) | 591 s | 1070 s | 1099 s | 1842 s |
| DQL | 443 s | 693 s | 1040 s | 5786 s |
| DQL + güvenlik katmanı | 491 s | 671 s | 677 s | 933 s |
| Kalkanlı Koridor DQN | 490 s | 658 s | 665 s | 1058 s |

### 10.4 Toplam yolculuk süresi (giriş kuyruğu dahil)

| Yöntem | Giriş kuyruğu | Koridorda | Toplam | Sabit süreliye göre |
|---|---|---|---|---|
| Sabit süreli | 2199 s | 1254 s | 3453 s (57,5 dk) | – |
| Yeşil dalga (düzeltilmiş) | 2198 s | 1099 s | 3297 s (55,0 dk) | −%4,5 |
| DQL | 2198 s | 1040 s | 3238 s (54,0 dk) | −%6,2 |
| DQL + güvenlik katmanı | 2198 s | 677 s | 2875 s (47,9 dk) | −%16,7 |
| **Kalkanlı Koridor DQN** | 2200 s | 665 s | **2866 s (47,8 dk)** | **−%17,0** |

Not: Toplam, araç bazında (varış − planlanan kalkış) ortalamasıdır. Yuvarlanmış sütunlar
toplanınca 1 s fark görülebilir: Kalkanlı Koridor DQN için ham değerler 2200,45 + 665,34 =
2865,8 ≈ 2866 s (ham CSV ile doğrulandı).

📊 Görsel: Yığılmış yatay çubuk: gri kısım giriş kuyruğu (hepsinde aynı), renkli kısım koridor süresi.
Mesaj: ışık kontrolünün etkilediği kısım yalnızca renkli kısım.

### 10.5 Güvenlik: kim karar veriyor?

| Senaryo başına | Sabit süreli | Yeşil dalga | DQL | DQL + güvenlik katmanı | **Kalkanlı Koridor DQN** |
|---|---|---|---|---|---|
| Acil duruş | 0 | 0 | 82 | 0 | **0** |
| Takılan araç (ışınlanma) | 0 | 0 | 187 | 0 | **0** |
| Sarısız yeşil→kırmızı geçiş | 0 | 0 | 2686 | 0 | **0** |
| Kuralın ajanı düzeltmesi | – | – | – | 885 | **23** |

📊 Görsel: 885 nokta ile 23 noktanın yan yana gösterildiği nokta grafiği (1 nokta = 1 müdahale).

Vurgulanacak cümle:
> "DQL + güvenlik katmanı" ile Kalkanlı Koridor DQN arasında süre farkı gösterilemedi. Ama ilkinde
> kural ajanı 885 kez düzeltiyor; Kalkanlı Koridor DQN'de yalnızca 23 kez. Oran olarak (müdahale /
> karar) karşılaştırma final testtedir (Bölüm 10.6).

### 10.6 Final test: düzeltilmiş talep, üç trafik profili, ağ geneli (ana sonuç)

Ön ölçümdeki yapay giriş kuyruğu ve tek talep düzeyi nedeniyle final değerlendirme ayrı bir
protokolle yeniden yapıldı. Kaynak: `analiz/sonuclar/ISTATISTIK.md` (Bölüm B) ve
`analiz/sonuclar/ISINLANMA.md`; yapılandırma `koridor_olcumleri/deney_ayarlari.json`.

**10.6.1 Protokol**

| Koşul | Değer |
|---|---|
| Talep | Eğitim talebinden türetilmiş **sentetik** profiller (`arac_talepleri/talep_profilleri.py`); `departLane="best"`, `departSpeed="max"`, beş akışta hatalı `number="12000"` yerine `end="12000"` |
| Profiller | **Düşük:** ana yol ×0,5 · yan yol ×0,8 — **Orta:** ana yol ×0,7 · yan yol ×1,0 — **Yüksek:** ana yol ×1,0 · yan yol ×1,3 (eğitim düzeyi, bilerek aşırı doygun) |
| Gün içi yapı | 0–3000 s sakin, 3000–7000 s zirve, 7000–12000 s normal; talep 12.000 s'de biter, simülasyon araçlar boşalana kadar (en çok 24.000 s) sürer |
| Kalibrasyon | Sabit programla ana yol çarpanı taraması: 0,7'de test araçlarının giriş gecikmesi 58 s (eski talepte ~2200 s); orta profil bu yüzden 0,7 |
| Test araçları | 100 koridor test aracı, kalkışlar 0–12.000 s arasına dağıtılmış (sabit RNG tohumu 2026) |
| Test tohumları | **101–110** (ana plan, 10 tohum); ek eğitim tohumları ve ablasyonlar için 101–107 (7 tohum). Model seçiminde kullanılan tohumlar (1–5) ve eğitim tohumları (1001+, 11001+ …) ile çakışmaz |
| Ortak kurallar | Tüm uyarlamalı yöntemlerde karar aralığı 10 s, asgari yeşil 20 s, her geçişte **5 s** sarı; kalkanlı sürümlerde azami kırmızı 90 s |
| Eğitim tohumları | Kalkanlı Koridor DQN için **3 bağımsız eğitim** (eğitim tohumu 1, 2, 3; eski talep) + düzeltilmiş talepte (orta profil) **3 yeni eğitim** (tohum 11, 12, 13) |
| İstatistik | Tohum bazında eşleştirilmiş fark, %95 GA (t), eşleştirilmiş t-testi, Holm düzeltmesi (tablo başına aile), Wilcoxon işaretli sıra testi |

Ayrı raporlanan süreler: **giriş gecikmesi** (planlanan kalkış → ağa giriş, `departDelay`),
**ağda geçen süre** (ağa giriş → varış; ana metrik) ve **toplam süre** (ikisinin toplamı).

**10.6.2 Koridor süresi (ağda geçen süre, test araçları, s; ort. ± tohumlar arası sd)**

| Yöntem | Düşük | Orta | Yüksek |
|---|---|---|---|
| Sabit süreli | 1229,6 ± 93,1 | 2570,0 ± 96,4 | 3091,2 ± 131,0 |
| Yeşil dalga (ofset düzeltilmiş) | 1422,2 | 2643,5 | 3099,2 |
| Max-Pressure | 1754,3 | 2606,7 | 3788,4 (845/1000 vardı) |
| Max-Pressure + kalkan (ortak kurallar) | 3106,8 (940/1000) | 3189,7 (939/1000) | 3554,0 (959/1000) |
| Yalnız kural (öğrenmesiz kalkan) | 3067,2 | 4048,5 | 4687,2 |
| DQL (eğitildiği hâliyle, 3 s sarı) ⚠️ | 879,7 | 1766,8 | 2660,3 |
| DQL + güvenlik katmanı | 1644,9 | 3321,7 | 3125,2 |
| **Kalkanlı Koridor DQN** (eğitim tohumu 1) | **956,7 ± 121,1** | 2323,5 ± 763,9 (973/1000) | 2758,7 ± 348,4 (982/1000) |
| Kalkanlı Koridor DQN, eğitim tohumu 2 / 3 | 1043,0 / 961,1 | 2925,3 / 2442,7 | 4121,2 / 3571,2 |
| **Düzeltilmiş talepte eğitim**, tohum 11 / 12 / 13 | 1413,7 / 925,6 / 1222,2 | **1827,3 / 1592,0 / 1814,9** | 2237,4 / 2820,2 / 3279,5 |

⚠️ DQL'in kısa süreleri **güvensiz** sürüşle elde ediliyor: koşu başına 35–65 acil duruş ve
2087–3830 sarısız yeşil→kırmızı geçiş (Bölüm 10.6.5). Bu nedenle kabul edilebilir bir
yöntem olarak değerlendirilmez; tabloda referans olarak durur.

**Sabit süreli programa göre eşleştirilmiş fark (ağda geçen süre)**

| Karşılaştırma | Profil | Fark (s) | %95 GA | p (Holm) |
|---|---|---|---|---|
| Kalkanlı Koridor DQN (t1) − Sabit | Düşük | **−272,8** | −372,7 … −173,0 | **0,001** |
| Kalkanlı Koridor DQN, 3 eğitimin ort. − Sabit | Düşük | **−289,1** | −359,7 … −218,5 | **< 0,001** |
| Kalkanlı Koridor DQN (t1) − Sabit | Orta | −246,5 | −787,3 … +294,3 | 1,000 |
| Kalkanlı Koridor DQN, 3 eğitimin ort. − Sabit | Orta | −61,8 | −428,6 … +304,9 | 1,000 |
| **Düzeltilmiş talepte eğitim, 3 eğitimin ort. − Sabit** | Orta | **−837,2** | −1072,8 … −601,5 | **0,002** |
| Kalkanlı Koridor DQN (t1) − Sabit | Yüksek | −332,6 | −571,4 … −93,7 | 0,117 |
| Kalkanlı Koridor DQN, 3 eğitimin ort. − Sabit | Yüksek | +363,4 | +39,1 … +687,8 | 0,236 |
| Düzeltilmiş talepte eğitim, 3 eğitimin ort. − Sabit | Yüksek | **−279,4** | −419,4 … −139,5 | **0,030** |
| Düzeltilmiş talepte eğitim, 3 eğitimin ort. − Sabit | Düşük | −83,7 | −159,1 … −8,3 | 0,070 |

Yorum:

- **Düşük trafikte** Kalkanlı Koridor DQN'in üç eğitimi de sabit programdan anlamlı biçimde
  hızlıdır (~%22). Yeşil dalga bu profilde sabitten yavaştır (+192,6 s).
- **Orta trafikte** eski talepte eğitilen model sabitten farklı **gösterilemedi**; tohumlar arası
  sapma çok büyük (±764 s). Aynı yöntem düzeltilmiş talepte yeniden eğitilince fark anlamlı
  hâle geliyor ve sapma küçülüyor. Bu, eğitim talebindeki yapay kuyruğun modelin öğrendiği
  davranışı bozduğunu gösteriyor; düzeltme yalnız ölçüm için değil **eğitim için de** gerekliydi.
- **Yüksek trafikte** (bilerek aşırı doygun) sonuçlar eğitime bağlı ve tutarsız; sabitten
  kesin bir üstünlük iddia edilmez.

**10.6.3 Giriş gecikmesi ve toplam süre**

| Yöntem | Profil | Giriş gecikmesi (s) | Ağda geçen (s) | Toplam (s) |
|---|---|---|---|---|
| Sabit süreli | Düşük | 0,5 | 1229,6 | 1230,1 |
| Sabit süreli | Orta | 96,3 | 2570,0 | 2666,2 |
| Sabit süreli | Yüksek | **1803,4** | 3091,2 | **4894,6** |
| Kalkanlı Koridor DQN (t1) | Yüksek | 0,5 | 2758,7 | 2759,2 |
| Max-Pressure | Orta / Yüksek | 640,8 / 3401,5 | 2606,7 / 3788,4 | 3247,6 / 7189,9 |

Düşük ve orta profilde giriş gecikmesi artık küçüktür (eski talepte ~2200 s). Yüksek profilde sabit
programda koridor girişindeki kuyruk geri taşıp yeni araçların ağa girmesini engelliyor
(1803 s). Uyarlamalı yöntemlerde bu gecikme yok, ancak bunun bedeli yan yollarda sıkışma ve
ışınlanmadır (10.6.6). Bu yüzden yüksek profildeki toplam süre farkı (4895 s → 2759 s)
tek başına ana sonuç olarak sunulmamalıdır.

**10.6.4 Ağ geneli (tüm ~110.000 araç; tohum ortalaması)**

| Metrik | Profil | Sabit süreli | Kalkanlı Koridor DQN (t1) | Düzeltilmiş eğitim (t11 / t12 / t13) |
|---|---|---|---|---|
| Tamamlanan araç oranı | Düşük / Orta / Yüksek | 1,000 / 1,000 / 0,996 | 1,000 / 0,994 / 0,992 | ≥ 0,991 |
| Ort. gecikme, tüm araçlar (s) | Düşük | 132,9 | **47,8** | 60,3 / 46,9 / 55,0 |
| | Orta | 229,8 | 223,5 | **138,2 / 122,3 / 141,0** |
| | Yüksek | 309,1 | 315,3 | 226,8 / 306,4 / 330,9 |
| p95 gecikme, tüm araçlar (s) | Düşük | 639,9 | 135,4 | 199,4 / 155,6 / 231,1 |
| | Orta | 862,2 | 738,7 | 675,4 / 547,4 / 575,2 |
| | Yüksek | 1070,9 | 903,4 | 839,4 / 1021,9 / 1071,8 |
| Ort. bekleme, yan yol (s) | Düşük | 150,7 | 42,2 | 36,7 / 42,9 / 37,6 |
| | Orta | 210,0 | 278,5 | 108,0 / 92,3 / 122,7 |
| | Yüksek | 252,4 | 383,8 | 145,7 / 313,1 / 365,8 |
| Ort. duran araç (kuyruk) | Düşük | 315,0 | 146,5 | 165,1 / 143,5 / 157,6 |
| | Orta | 518,5 | 591,4 | 375,7 / 334,1 / 370,8 |
| | Yüksek | 881,1 | 998,8 | 670,5 / 994,2 / 1087,1 |

Sabit programa göre tüm araçların ortalama gecikmesindeki eşleştirilmiş fark: düşük profilde
Kalkanlı Koridor DQN −85,2 s (%95 GA −90,7 … −79,7; Holm p < 0,001); orta profilde −6,2 s
(−79,8 … +67,3; anlamlı değil); düzeltilmiş eğitimin 3 eğitim ortalaması orta profilde −95,5 s
(−139,4 … −51,6; Holm p = 0,027), yüksek profilde −15,1 s (−25,4 … −4,8; Holm p = 0,092).

Yorum: **Koridor süresindeki iyileşme her profilde ağın geneline yayılmıyor.** Düşük trafikte
ağ geneli de iyileşiyor. Orta ve yüksek trafikte eski talepte eğitilen model yan yollarda
sabitten daha uzun bekletiyor (ör. orta profilde yan yol beklemesi 210 → 279 s). Düzeltilmiş
talepte eğitilen modeller orta profilde hem koridoru hem ağ genelini iyileştiriyor.

**10.6.5 Güvenlik ve kalkan müdahale oranı (koşu başına)**

Müdahale oranı = kalkanın ajanın kararını değiştirdiği sayı / toplam karar sayısı.

| Yöntem | Sarısız geçiş (D / O / Y) | Acil duruş (D / O / Y) | Müdahale oranı (D / O / Y) |
|---|---|---|---|
| DQL | 2086,9 / 2655,7 / 3829,5 | 35,3 / 57,7 / 64,6 | – (kalkan yok) |
| DQL + güvenlik katmanı | 2,3 / 14,2 / 5,5 | 0 / 0 / 0 | %6,6 / %5,1 / %7,8 |
| Max-Pressure + kalkan | 0 / 0 / 0 | 0 / 0 / 0 | %9,8 / %10,5 / %12,0 |
| Yalnız kural | 0 / 0 / 0 | 0 / 0 / 0 | %14,1 / %14,0 / %15,4 |
| **Kalkanlı Koridor DQN (t1)** | **0 / 0 / 0** | **0 / 0 / 0** | **%1,2 / %2,7 / %4,8** |
| Düzeltilmiş talepte eğitim (t11–t13) | 0 (bir koşuda 0,4) | 0 | %2,1–2,8 / %1,6–1,8 / %2,1–3,6 |

(D = düşük, O = orta, Y = yüksek.) DQL + güvenlik katmanında koşu başına birkaç sarısız geçiş
kalmaktadır (2,3 / 14,2 / 5,5); Kalkanlı Koridor DQN'de hiç yoktur.

**10.6.6 Işınlanma: sonuçlar bundan etkileniyor mu?**

SUMO, 300 s'den uzun hareketsiz kalan aracı ileri ışınlar; ışınlanan aracın süresi olduğundan
kısa ölçülür. `analiz/isinlanma_analizi.py` ışınlanmaları koridor test araçları ve diğer araçlar
olarak ayırır:

| Yöntem | Işınlanma / koşu (D / O / Y) | Işınlanan test aracı / 100 (Y) | Yüksek: koridor süresi, tüm test araçları → ışınlanmayanlar |
|---|---|---|---|
| Sabit süreli | 0 / 0,1 / 53 | 0 | 3091,2 → 3091,2 s |
| Kalkanlı Koridor DQN (t1) | 1,4 / 624 / 992 | 0,4 | 2758,7 → 2744,1 s |
| Düzeltilmiş eğitim (t11) | 0 / 127 / 163 | 0 | 2237,4 → 2237,4 s |
| DQL | 220 / 398 / 1302 | 4,7 | 2660,3 → 2556,6 s |
| Max-Pressure + kalkan | 1420 / 1606 / 1858 | 0,8 | 3554,0 → 3530,0 s |

- **Koridor süresi ışınlanmadan kaynaklanmıyor:** Kalkanlı Koridor DQN'de ışınlanan test aracı
  100'de en çok 0,4; bunlar çıkarılınca koridor süresi en çok ~15 s değişiyor.
- **Ağ geneli metrikler ise etkilenebilir:** orta ve yüksek profilde uyarlamalı yöntemlerde koşu
  başına yüzlerce ışınlanma var (çoğu yan yol araçları, nedeni "jam"/"yield"). Işınlanan araçların
  gecikmesi kısaldığından bu yöntemlerin ağ geneli gecikmesi **iyimser** ölçülmüş olabilir.
  Sabit programda ışınlanma neredeyse yoktur.

**10.6.7 Adil karşılaştırma ve kalkan etkisi (orta profil, 7 test tohumu)**

Eşleştirilmiş fark, yöntem − Kalkanlı Koridor DQN (ağda geçen süre):

| Koşu | Fark (s) | %95 GA | p (Holm) |
|---|---|---|---|
| Kalkansız eğitim + **ortak test kalkanı** | +616,5 | −119,1 … +1352,1 | 0,862 |
| Kalkanlı eğitim, test kalkanı kapalı | +736,0 | −372,1 … +1844,2 | 1,000 |
| Kalkansız eğitim, test kalkanı kapalı | +917,1 | +394,5 … +1439,6 | 0,077 |
| Ablasyon: yalnız bekleme ödülü | **+2369,5** | +1301,8 … +3437,2 | **0,029** |
| Ablasyon: sade durum | +1534,7 | +483,4 … +2586,1 | 0,165 |
| Ablasyon: komşusuz | +370,2 | −420,6 … +1161,0 | 1,000 |

- Eğitimde kalkan var/yok karşılaştırması, **iki modelde de aynı test kalkanı açıkken** yapıldığında
  fark gösterilemedi (+616,5 s, Holm p = 0,86). Ön ölçümdeki anlamlı fark (Bölüm 11) eğitim ve test
  kalkanının birlikte değişmesinden etkilenmişti.
- Final testte Holm düzeltmesinden sonra anlamlı kalan tek ablasyon **yalnız bekleme ödülüdür**:
  birleşik ödül (basınç + açlık) orta trafikte belirgin katkı sağlıyor.
- Max-Pressure ve DQL, Kalkanlı Koridor DQN ile aynı faz, asgari yeşil ve 5 s sarı kurallarıyla
  ("+ kalkan" / "+ güvenlik katmanı" satırları) karşılaştırıldı; Max-Pressure'ın basınç hesabı ve
  faz seçimi birim testleriyle doğrulandı (`testler/test_kalkan_ve_faz.py`).

**10.6.8 Eğitim tohumu değişkenliği**

Ortak 7 test tohumunda ağda geçen süre (orta profil): eski talepte eğitilen üç model 2192,1 /
2925,3 / 2442,7 s (eğitimler arası 2520,1 ± 372,7 s); düzeltilmiş talepte eğitilen üç model
1827,3 / 1592,0 / 1814,9 s (1744,7 ± 132,4 s). Düşük profilde eski talepteki üç eğitim birbirine
yakın (941,4 / 1043,0 / 961,1 s). Sonuçlar tek bir eğitime değil üç bağımsız eğitime dayanmaktadır;
eğitimler arasındaki fark küçümsenmemelidir.

📊 Görsel: Üç profil yan yana gruplanmış çubuk grafik (ağda geçen süre): Sabit (gri),
Kalkanlı Koridor DQN (mavi), Düzeltilmiş eğitim 3'lü ortalaması (koyu mavi); hata çubukları %95 GA.
Altına ikinci küçük grafik: yan yol ortalama beklemesi.

### 10.7 Otomatik güvenlik senaryo testleri

`python -m pytest testler -q` → **36 testin tamamı geçiyor** (birim testleri + gerçek ağda senaryo
testleri + hata durumları). Gerçek ağda, yüksek talepte, 10 kavşakta da hep ana yolu isteyen
"inatçı" ajanla 1800 s'lik senaryoda: **524 kalkan tetiklenmesi**; geçersiz ışık durumu (geçiş
çatışması) 0, sarısız geçiş 0, fiziksel çarpışma 0, acil duruş 0. Testin sınırı, kalkan tetiklendikten
sonra aç yaklaşımın 2 eylemli kavşakta en geç 15 s, 3 eylemli kavşakta en geç 35 s içinde yeşil
almasıdır; ölçülen en uzun süre 35 s (3 eylemli kavşak).

Not: SUMO varsayılan olarak 2,5 m'lik güvenlik mesafesi (minGap) ihlalini de "çarpışma" sayar.
Bu senaryoda bir kez, Yeşilyurt AVM göbeğinin içindeki 18 m'lik halka parçasında bir aracın kavşak
içinde acil şerit değiştirmesi sonucu iki araç arasında 1,7 m boşluk kaldı (araçlar temas etmedi;
sabit programda aynı talepte görülmüyor). Bu, SUMO şerit değiştirme modelinin aşırı sıkışıklıktaki
davranışıdır; ışık kontrolünde sarısız geçiş veya geçersiz faz yoktur. Test bu nedenle yalnız
fiziksel teması (`--collision.mingap-factor 0`) sayar. Testler kuralların simülasyondaki davranışını
doğrular; **gerçek bir trafik güvenliği garantisi değildir.**

---

## 11. Ablasyon çalışması: hangi parça ne kattı?

> Bu bölüm ön ölçümdür (eğitim talebi, 5 tohum). Final testteki ablasyon ve ortak test kalkanı
> karşılaştırması Bölüm 10.6.7'dedir; sonuçlar orada farklıdır (yalnız bekleme ödülü anlamlı,
> kalkansız eğitim ortak test kalkanıyla anlamlı değil).

Her satırda Kalkanlı Koridor DQN'den **tek bir parça** çıkarılıp model sıfırdan aynı koşullarda
(30 bölüm) yeniden eğitildi ve aynı 5 tohumla ölçüldü. Fark: tam yönteme göre eşleştirilmiş
ortalama fark ve %95 güven aralığı (n = 5 tohum). p (Holm): dört ablasyon karşılaştırması
için Holm–Bonferroni düzeltmeli eşleştirilmiş t-testi. Medyan: 500 aracın birleşik medyanı
(önceki sürümde bu sütunda tohum medyanlarının ortalaması vardı; ana tablolarla tutarlı
olsun diye düzeltildi).

| Koşu | Çıkarılan parça | Koridor süresi | Medyan | En yavaş | Işınlanma | Kalkan müdahalesi | Fark (%95 GA) | p | p (Holm) |
|---|---|---|---|---|---|---|---|---|---|
| **Tam yöntem** | – | **665 ± 10 s** | 658 s | 1058 s | 0 | 23 | – | – | – |
| Sade durum | Duran/hareketli ayrımı + kırmızı yaşı | 666 ± 7 s | 656 s | 961 s | 0 | 260 | +0,3 (−11,9 … +12,5) | 0,95 | 0,95 |
| Kalkansız | Kalkanlı eğitim (eğitimde ve ölçümde kalkan yok) | 718 ± 17 s | 683 s | 1393 s | 1 | 0 | +52,5 (+29,4 … +75,6) | 0,003 | **0,013** |
| Yalnız bekleme ödülü | Basınç + açlık cezası | 723 ± 56 s | 665 s | 1788 s | 5 | 1065 | +57,1 (−5,0 … +119,3) | 0,063 | 0,19 |
| Komşusuz | Komşu kavşak bilgisi | 879 ± 291 s | 778 s | 3056 s | 85 | 50 | +213,5 (−149,8 … +576,9) | 0,18 | 0,36 |

Yorum kuralı: Holm düzeltmesinden sonra yalnız **kalkansız** eğitimin farkı anlamlı kalır.
Bekleme ödülü (p = 0,06) ve komşusuz (p = 0,18) anlamlı **değildir**; bunlar için "eğilim"
de denmemeli, güven aralığı verilmelidir. Kalkansız karşılaştırmasında eğitim ve test kalkanı
birlikte değiştiği için ortak test kalkanıyla yapılan karşılaştırma Bölüm 10.6'dadır.

Tohum bazında (s):

| Koşu | T1 | T2 | T3 | T4 | T5 |
|---|---|---|---|---|---|
| Tam yöntem | 661 | 654 | 661 | 675 | 675 |
| Sade durum | 669 | 667 | 653 | 672 | 667 |
| Kalkansız | 705 | 704 | 746 | 718 | 716 |
| Yalnız bekleme ödülü | 661 | 688 | 734 | 720 | 808 |
| Komşusuz | 1398 | 739 | 743 | 764 | 750 |

**Yorumlar**

- **Komşu bilgisi:** kapatıldığında bir senaryoda kilitlenme (1398 s, 423 ışınlanma),
  diğer dört tohumda ~80 s daha yavaş. Ortalama fark +214 s ama %95 GA −150 … +577 s,
  Holm p = 0,36: **anlamlı değil**. Tek bir kötü senaryoya dayanıyor.
- **Kalkanlı eğitim:** kalkansız koşu daha yavaş (+52,5 s, %95 GA +29 … +76 s, Holm p = 0,013).
  Ancak burada test kalkanı da kapalıydı; ortak test kalkanıyla karşılaştırma Bölüm 10.6'da.
- **Birleşik ödül:** yalnız bekleme ödülünde kalkan müdahalesi ~1065 (tam yöntemde 23). Süre
  farkı (+57 s, %95 GA −5 … +119 s, Holm p = 0,19) **anlamlı değil**.
- **Duran/hareketli ayrımı + kırmızı yaşı:** süre farkı yok (+0,3 s, %95 GA −12 … +13 s), ancak
  kalkan müdahalesi 23 yerine 260.
- **Genel:** 5 tohumla yalnız kalkanlı eğitimin süre etkisi istatistiksel olarak gösterilebildi.
  Diğer parçaların açık etkisi kalkan müdahalesindedir (kurala bağımlılık).

📊 Görsel: İki yan yana yatay çubuk grafik: (a) koridor süresi (s), (b) kalkan müdahalesi.
Tam yöntem mavi, ablasyonlar gri; farklar turuncu etiketle (+53 s, +57 s, +214 s, 23 → 260,
23 → 1065).

---

## 12. Tartışma ve sınırlamalar

- **Simülasyon ve sentetik talep:** Tüm sonuçlar SUMO simülasyonudur; gerçek sahada test
  edilmemiştir. Talep gerçek trafik sayımına dayanmaz, **sentetiktir**. Gerçek sayım temin
  edilirse talep kalibre edilmelidir.
- **Giriş kuyruğu ve eğitim talebi:** Eğitim talebindeki araç ekleme ayarları ve hatalı bitiş
  süreli beş akış ~37 dk yapay giriş gecikmesi üretiyordu. Final test düzeltilmiş profillerle
  yapıldı. Ana model eski talepte eğitildiği için final test onun için bir genelleme testidir;
  düzeltilmiş talepte yeniden eğitilen modeller orta profilde belirgin şekilde daha iyi sonuç
  verdi (Bölüm 10.6.2). Bu modeller orta profilde eğitildiği için orta profildeki sonuçları
  "eğitim koşuluna yakın" bir testtir; test tohumları eğitimden ayrıdır.
- **Trafik düzeyine bağımlılık:** Kalkanlı Koridor DQN'in sabit programa üstünlüğü düşük trafikte
  açık, orta ve yüksek trafikte eğitime bağlıdır. Yüksek profil bilerek aşırı doygundur; orada
  hiçbir yöntem için güçlü bir sonuç iddia edilmez.
- **Eğitim değişkenliği:** Aynı yöntemin üç bağımsız eğitimi orta profilde 2192–2925 s arasında
  sonuç verdi. Tek bir eğitimin sonucu genellenmemelidir.
- **Ağ geneli ve ışınlanma:** Koridordaki iyileşme her profilde ağın geneline yayılmıyor; orta ve
  yüksek trafikte eski talepte eğitilen model yan yolları sabitten uzun bekletiyor. Uyarlamalı
  yöntemlerde sık görülen ışınlanma, ağ geneli gecikmeyi iyimser gösterebilir. Koridor sonuçları
  ise ışınlanmadan etkilenmiyor (Bölüm 10.6.6).
- **Max-Pressure:** Öğrenmesiz basınç yöntemi bu koridorda, aynı kurallar uygulandığında da sabit
  programdan iyi sonuç vermedi; yan yolları aç bırakıp ışınlanmaya yol açtı. Basıncın ödülün bir
  parçası olarak daha faydalı olduğu, final ablasyonda (yalnız bekleme ödülü +2370 s) de görülüyor.
- **DQL:** Eğitildiği hâliyle DQL bazı profillerde en kısa koridor süresini veriyor, ancak bunu
  sarısız geçiş (koşu başına 2000–3800) ve acil duruşla (35–65) elde ediyor; kabul edilebilir
  değildir. Güvenlik katmanı eklenince süre belirgin uzuyor.
- **İstatistik:** p = 0,15 veya 0,18 gibi değerler eşitlik kanıtı değildir; anlamlı olmayan
  farklar için güven aralığı verildi. Çoklu karşılaştırmalarda Holm düzeltmesi uygulandı.
  Ek eğitimler ve ablasyonlar 7 test tohumuyla ölçüldü (ana plan 10).
- **Güvenlik:** Kalkan bir kural katmanıdır; **gerçek bir trafik güvenliği garantisi değildir.**
  90 s bir tetik eşiğidir; asgari yeşil (20 s), 10 s karar aralığı ve 5 s sarı nedeniyle bir
  yaklaşım en çok 105 s (2 eylemli) / 125 s (3 eylemli kavşak) kırmızı kalabilir (Bölüm 8.5,
  `testler/`). Testler yalnızca simülasyondaki kural davranışını doğrular. Gerçek bir saha
  uygulaması ancak yetkili kurumlarla ve gerekli güvenlik süreçleriyle değerlendirilebilir.
- **Ağ geometrisi:** Ağ OpenStreetMap'ten türetilmiş ve elle düzenlenmiştir; gerçek konumdan
  ~1 km kaymış ve yer yer biçimi bozulmuştur. Kavşak sırası ve şerit yapıları korunmuştur.
- **Yeşil dalga ofset hatası:** İlk yeşil dalga uygulamasında ofset işareti tersti; düzeltilmiş
  sürüm kullanıldı.
- **Önceki rapordaki tablo:** İlk ara rapordaki tablo (tek tohum, eski dosyalar) ve ön ölçüm
  (Bölüm 10.1–10.5) yerine ana sonuç olarak Bölüm 10.6 geçerlidir.

---

## 13. Sonuç ve gelecek çalışmalar

**Üç ana bulgu** (📊 Görsel: 3 koyu renkli kart):

1. **Düşük trafikte %22 daha hızlı ve ağ geneli de iyileşiyor** – Kalkanlı Koridor DQN koridor
   süresini 1230 s'den 957 s'ye indirdi; tüm araçların ortalama gecikmesi 133 s'den 48 s'ye düştü.
   Üç bağımsız eğitimin üçü de sabit programdan anlamlı biçimde hızlı.
2. **Doğru talepte eğitim önemli** – Düzeltilmiş talepte yeniden eğitilen modeller orta trafikte
   koridor süresini sabite göre ortalama 837 s (~%32) kısalttı ve ağ geneli gecikmeyi 96 s azalttı.
   Eski talepte eğitilen modelde bu fark gösterilemedi.
3. **Güvenli ve öğrenen** – Sarısız geçiş ve acil duruş sıfır; kalkan kararların yalnız
   %1,2–4,8'ine müdahale ediyor. Öğrenmesiz "yalnız kural" en kötü sonucu verdiği için başarı
   kuraldan değil öğrenmeden geliyor.

Bunlarla birlikte orta ve yüksek trafikte sonuçlar eğitime bağlı ve değişkendir, yüksek trafikte
yan yollarda sıkışma görülür. Tüm sonuçlar sentetik talep altında SUMO simülasyonudur.

**Gelecek çalışmalar:**

- Gerçek trafik sayımlarıyla kalibre edilmiş, saatlik değişen talep
- Farklı talep düzeylerini birlikte içeren eğitim (yüksek trafikte dayanıklılık için)
- Yan yol beklemesini ve ışınlanmayı doğrudan cezalandıran ödül terimi
- Daha fazla eğitim tohumu ve test tohumu
- Yaya geçişleri ve toplu taşıma önceliğinin modele eklenmesi
- Komşu bilgisinin graf dikkat ağı (tam CoLight) ile genişletilmesi
- Saha öncesi donanım-içinde-döngü testi (yalnızca yetkili kurumlarla)

---

## 14. Kaynaklar

**Tam kaynakça (tam yazar listeleri, DOI'ler, SUMO belgeleri, ağ geometrisi ve talep üretim
yöntemi) `rapor_kaynaklari/kaynakca.md` dosyasındadır; rapora oradan aynen alınmalıdır.**
Metinde Wei ve ark. iki ayrı çalışmadır: **2019a** (PressLight) ve **2019b** (CoLight).

- Mnih, V. ve ark. (2015). *Nature*, 518(7540), 529–533. doi:10.1038/nature14236 (DQN)
- van Hasselt, H., Guez, A., Silver, D. (2016). *AAAI*, 30(1). doi:10.1609/aaai.v30i1.10295 (Double DQN)
- Wei, H. ve ark. (2019a). PressLight. *KDD '19*, 1290–1298. doi:10.1145/3292500.3330949 (Basınç ödülü)
- Wei, H. ve ark. (2019b). CoLight. *CIKM '19*, 1913–1922. doi:10.1145/3357384.3357902 (Komşu bilgisi)
- Zhang, L. ve ark. (2022). Expression might be enough … *ICML 2022*, PMLR 162. proceedings.mlr.press/v162/zhang22ah.html (Advanced-XLight)
- Alshiekh, M. ve ark. (2018). Safe Reinforcement Learning via Shielding. *AAAI*, 32(1), 2669–2678. doi:10.1609/aaai.v32i1.11797 (Kalkanlı öğrenme)
- Varaiya, P. (2013). *Transportation Research Part C*, 36, 177–195. doi:10.1016/j.trc.2013.08.014 (Max-Pressure)
- Lopez, P. A. ve ark. (2018). Microscopic Traffic Simulation using SUMO. *IEEE ITSC*, 2575–2582. doi:10.1109/ITSC.2018.8569938 (SUMO)
- SUMO belgeleri: sumo.dlr.de/docs; araç ekleme: sumo.dlr.de/userdoc/Simulation/VehicleInsertion.html
- OpenStreetMap katkıcıları. Harita verisi, © OpenStreetMap katkıcıları, Open Database License (ODbL). openstreetmap.org/copyright (ağ geometrisi ve sergi görünümündeki bina şekilleri)
- **Talep üretim yöntemi:** sentetik; eğitim talebi netedit ile tanımlanmış olasılıklı akışlar, final profiller `arac_talepleri/talep_profilleri.py` ile ana/yan yol çarpanları uygulanarak üretildi (Bölüm 10.6.1)

---

## 15. Ek

### Ek A – Hiperparametreler (Kalkanlı Koridor DQN)

| Parametre | Değer |
|---|---|
| Algoritma | Double DQN, Huber kaybı, Adam |
| Öğrenme oranı | 5·10⁻⁴ |
| İndirim faktörü (γ) | 0,95 |
| Deneyim belleği | 50.000 |
| Mini-batch | 64 |
| Hedef ağ güncellemesi | her 1000 adımda |
| Epsilon | 1,0 → 0,05, bölüm başına ×0,85 |
| Ağ | 2 gizli katman × 128 nöron |
| Bölüm sayısı / uzunluğu | 30 bölüm × 19.000 s |
| Karar aralığı / asgari yeşil | 10 s / 20 s |
| Sarı süresi | 5 s |
| Azami kırmızı (kalkan) | 90 s |
| Açlık eşiği | 60 s |
| Ödül ağırlıkları | bekleme 1,0 · basınç 1,0 · açlık 1,0 · faz değiştirme 0,5 |
| Ödül ölçeği / kırpma | 0,1 / −10 |

### Ek B – Terimler sözlüğü

| Terim | Anlamı |
|---|---|
| Pekiştirmeli öğrenme (RL) | Ajanın deneme-yanılma ile ödülü en çoklayan davranışı öğrenmesi |
| DQN / Double DQN | Q değerlerini sinir ağıyla tahmin eden RL algoritması / aşırı iyimserliği azaltan sürümü |
| Faz | Trafik ışığında aynı anda yeşil yanan bağlantılar kümesi |
| Basınç | Kavşağa giren ve kavşaktan çıkan şeritlerdeki araç sayısı farkı |
| Açlık | Bir yönün bekleyen aracı olduğu hâlde uzun süre yeşil alamaması |
| Kalkan | Ajanın güvensiz kararını engelleyen kural katmanı |
| Ablasyon | Yöntemden tek bir parçayı çıkarıp etkisini ölçme deneyi |
| Tohum (seed) | Simülasyondaki rastgeleliği belirleyen sayı; farklı tohum = farklı trafik senaryosu |
| Işınlanma | SUMO'nun uzun süre takılan aracı zorla ileri taşıması |
| Ofset | Yeşil dalgada ardışık kavşakların yeşil başlangıçları arasındaki zaman kayması |
| Giriş gecikmesi | Aracın planlanan kalkışı ile ağa girebildiği an arasındaki süre (`departDelay`) |
| Müdahale oranı | Kalkanın ajanın kararını değiştirdiği sayı / toplam karar sayısı |
| Holm düzeltmesi | Aynı tabloda birden çok karşılaştırma yapıldığında p değerlerini şansa karşı düzelten yöntem |

### Ek C – İzleme paneli ve sergi görünümü

Hocanın isteğe bağlı önerisi doğrultusunda iki görsel araç eklendi. Bunlar ölçüm sonuçlarını
değiştirmez.

**İzleme paneli** (`python panel\izleme_paneli.py`): Talep profili (düşük / orta / yüksek) ve
kontrol yöntemi (Kalkanlı Koridor DQN, DQL + güvenlik katmanı, yalnız kural, Max-Pressure, sabit,
yeşil dalga …) seçilip simülasyon canlı başlatılır. Her kavşak için mevcut faz, kuyruklar,
ajanın önerdiği eylem ve kalkanın uyguladığı eylem tabloda; ana ve yan yol gecikmeleri
grafikte canlı gösterilir. İstenirse sumo-gui penceresi de açılır.

**Sergi görünümü** (`python gorsel\sergi_goster.py`): sumo-gui'de koridora gerçek yerler eklendi.
Her kavşağın üstünde adı yazılı bir tabela var; yakındaki bilinen yerler (Yeşilyurt AVM, CityMall
AVM, Atakum Kentpark, Medical Park Hastanesi, Turgut Özal Öğrenci Yurdu, okullar, camiler, parklar,
OMÜ kampüs yön tabelası) **OpenStreetMap'teki gerçek bina şekilleriyle** ve türlerine göre
simgelerle çizildi.

- SUMO ağı gerçek haritadan ~1 km kaymış olduğu için yerler haritaya doğrudan konmadı. Her SUMO
  kavşağı, Atatürk Bulvarı'nı iç taraftan kesen gerçek caddeyle eşleştirildi (10 kavşağın sırası
  ve aralarındaki mesafe oranları tutuyor; ör. Yeşilyurt AVM kavşağının yanında AVM, Türkiş
  kavşağının yanında CityMall, Yenimahalle'de gerçek göbek var).
- Her yer, gerçek yola göre konumu (yol boyunca uzaklık ve yola dik uzaklık) korunarak SUMO
  yoluna taşındı; hiçbir bina SUMO yollarının üstüne binmiyor (ekran görüntüleriyle kontrol edildi).
- Kaynak kod: `gorsel/` (OSM indirme, eşleştirme, simge çizimi). Bina şekilleri © OpenStreetMap
  katkıcıları, ODbL.

🖼️ Fotoğraf: `gorsel/kontrol/` altına `python gorsel\sergi_goster.py --kontrol` ile üretilen
kavşak görüntülerinden iki tanesi (ör. Yeşilyurt AVM göbeği ve Türkiş kavşağı) yan yana.
