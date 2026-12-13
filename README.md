# RL-traffic-signal-control

Samsun Batipark - Engiz koridorundaki 10 sinyalize kavsagin trafik isiklarinin
SUMO simulasyonu ve Derin Q-Ogrenme (DQL) ile kontrolu.

Her kavsak icin ayri bir DQL ajani egitilir (durum: detector kuyruklari + aktif faz,
odul: kavsaktaki toplam bekleme suresi). Egitilen ajanlar daha sonra koridor
boyunca birlikte calistirilir ve sabit sureli program ile yesil dalgaya gore
karsilastirilir.

## Klasor yapisi

| Yol | Icerik |
|---|---|
| `yeni_normal_sure.net.xml`, `yeni_normal_sure.sumocfg` | Ana SUMO agi ve konfigurasyonu (modeller bu agla egitildi) |
| `arac_talepleri/deneme_1.rou.xml` | Egitim ve olcumde kullanilan arac talebi (flow'lar) |
| `Detectors/detector_deneme.add.xml` | Ajanlarin durum olarak okudugu E2 (lanearea) detector'leri |
| `DQL_bekleme_suresi/` | Bekleme suresi odullu DQL egitimi. `kavsak_configleri.py` kavsak tanimlari, `train_*.py` egitim betikleri, `kavsaklar/<kavsak>/` egitilmis modeller (`dql_bekleme_suresi_model.pth`) ve egitim grafikleri |
| `koridor_olcumleri/` | Koridor seyahat suresi olcumu (varsayilan, yesil dalga, DQL). Ayrinti: [koridor_olcumleri/README.md](koridor_olcumleri/README.md) |
| `DQL_koridor/` | Yeni yontem: kalkanli, cok metrikli, koridor farkindalikli DQN (10 ajan birlikte, devam ettirilebilir egitim). Ayrinti: [DQL_koridor/README.md](DQL_koridor/README.md) |
| `DQL_kuyruk_uzunlugu/`, `QL/`, `main.py`, `agent.py` | Onceki denemeler (kuyruk odullu DQL, tablo Q-ogrenme) |
| `normal_sonuclar/`, `yesil_dalga_sonuclar/` | Eski olcum ciktilari |
| `arac_talepleri/talep_profilleri.py`, `profil_*.rou.xml` | Final test talep profilleri (dusuk / orta / yuksek; sentetik) |
| `koridor_olcumleri/final_test.py`, `deney_ayarlari.json` | Final test protokolu (3 profil x 10 test tohumu, ag geneli metrikler) |
| `analiz/istatistik.py` | Sonuc tablolari, eslestirilmis farklar, %95 guven araligi, Holm duzeltmesi |
| `testler/` | Kalkan, sari gecis, Max-Pressure birim testleri; SUMO senaryo guvenlik testleri; hata durumlari |
| `analiz/isinlanma_analizi.py` | Isinlanmalari test araclari / diger araclar olarak ayirir (`analiz/sonuclar/ISINLANMA.md`) |
| `gorsel/` | Sergi gorunumu: OSM'den bilinen yerler, kavsak tabelalari, simgeler; `sergi_goster.py` |
| `panel/izleme_paneli.py` | Canli trafik izleme paneli (istege bagli) |
| `rapor_kaynaklari/` | Rapor belgeleri, `kaynakca.md` |

## Gereksinimler

- Eclipse SUMO 1.26.0 (gelistirme ortami). Baska surumlerde sayilar biraz farkli cikabilir.
- Python 3.13 ve `requirements.txt` icindeki paketler:

```powershell
pip install -r requirements.txt
```

PyTorch icin GPU kullanilacaksa uygun CUDA surumu https://pytorch.org adresinden secilmelidir;
CPU surumu da yeterlidir.

## SUMO_HOME

Betikler `traci` ve `sumolib`'i `%SUMO_HOME%\tools` altindan yukler. `SUMO_HOME`
tanimli degilse betikler hata verip cikar.

```powershell
# Sadece bu oturum icin
$env:SUMO_HOME = "D:\Sumo"
# Kalici (yeni terminal acmak gerekir)
setx SUMO_HOME "D:\Sumo"
```

`sumo` ve `sumo-gui` komutlarinin PATH'te olmasi gerekir (`%SUMO_HOME%\bin`).

Not: Anaconda ortaminda `torch` `numpy`'dan once import edilirse `OMP: Error #15`
hatasi alinabilir. Betikler `numpy`'yi once yukler.

## Hizli baslangic

```powershell
# Koridor olcumu: rapordaki uc mod, tek tohum
python koridor_olcumleri\koridor_seyahat_suresi_olcumu.py --mode all --seed 1

# Bes mod, uc tohum, 4 paralel surec
python koridor_olcumleri\koridor_seyahat_suresi_olcumu.py --mode hepsi --seeds 1 2 3 --max-steps 36000 --jobs 4
```

Tek bir kavsagin modelini egitmek (modelleri degistirir, dikkat):

```powershell
python DQL_bekleme_suresi\train_turkis_kavsak.py
```

## Final test protokolu ve tekrar uretim

Tum final sonuclari su komutlarla uretilir (Windows, SUMO 1.26.0, `SUMO_HOME` tanimli):

```powershell
pip install -r requirements.txt
python arac_talepleri\talep_profilleri.py                       # 1) talep profilleri
python -m pytest testler -q                                       # 2) testler (~2 dk)
# 3) ek egitim tohumlari (her biri ~10-15 saat; modeller depoda hazir)
python DQL_koridor\train_koridor.py --run ana_t2 --train-seed 2 --episodes 30
python DQL_koridor\train_koridor.py --run ana_t3 --train-seed 3 --episodes 30
#    duzeltilmis talepte yeniden egitim (tohum 11-13)
python DQL_koridor\train_koridor.py --run duz_t1 --train-seed 11 --route arac_talepleri/profil_orta.rou.xml --episodes 30
python DQL_koridor\train_koridor.py --run duz_t2 --train-seed 12 --route arac_talepleri/profil_orta.rou.xml --episodes 30
python DQL_koridor\train_koridor.py --run duz_t3 --train-seed 13 --route arac_talepleri/profil_orta.rou.xml --episodes 30
# 4) olcumler (kaldigi yerden devam eder)
python koridor_olcumleri\final_test.py --plan ana ablasyon egitim_tohumlari duzeltilmis_egitim --jobs 5
# 5) tablolar ve istatistik -> analiz\sonuclar\ISTATISTIK.md, ISINLANMA.md
python analiz\istatistik.py
python analiz\isinlanma_analizi.py
```

Surumler: Windows 10, Python 3.13, Eclipse SUMO 1.26.0; Python paketleri `requirements.txt` icinde
sabit surumlerle verilmistir. Test kapsamı: kalkan ve faz kurallari, sari gecis, Max-Pressure basinc
hesabi ve faz secimi (birim), gercek agda inatci ajan senaryosu (SUMO), hata durumlari.

Deney yapilandirmasi `koridor_olcumleri/deney_ayarlari.json` dosyasinda sabittir.
Egitilmis agirliklar: `DQL_koridor/egitimler/<kosu>/modeller.pt` (Koridor DQN) ve
`DQL_bekleme_suresi/kavsaklar/<kavsak>/dql_bekleme_suresi_model.pth` (DQL).
Ham sonuc CSV'leri: `koridor_olcumleri/final_sonuclar/<profil>/{ozetler,araclar}/`.

Izleme paneli ve sergi gorunumu:

```powershell
python panel\izleme_paneli.py          # profil + yontem secip canli izleme
python gorsel\sergi_goster.py          # sumo-gui: kavsak tabelalari, bilinen yerler (OSM bina sekilleri)
python gorsel\sergi_goster.py --kontrol  # her kavsagin ekran goruntusu -> gorsel\kontrol\ (pencere kendisi kapanir)
```

Sergi gorunumu dosyalari `gorsel/` altindadir ve olcumleri etkilemez. Yeniden uretmek icin:
`python gorsel\osm_indir.py`, `python gorsel\simge_ciz.py`, `python gorsel\turgut_ozal_olustur.py`,
`python gorsel\koridor_yerleri_olustur.py`. Harita verisi (c) OpenStreetMap katkicilari, ODbL.

Talep sentetiktir; gercek trafik sayimina dayanmaz. Sonuclar yalnizca SUMO simulasyonudur.

## Uzun isleri baslatma / durdurma (`yonetici.py`)

Egitimler ve final olcumleri tek bir yonetici ile calisir. VS Code veya terminal
kapansa da arka planda devam eder; istenildigi an durdurulabilir.

```powershell
python yonetici.py baslat   # baslat veya kaldigi yerden devam et
python yonetici.py durdur   # hemen durdur
python yonetici.py durum    # egitim bolumleri ve olcum kosulari
```

- Durdurunca yarim kalan egitim bolumu ve yarim kalan olcum kosusu kaybolur (en fazla ~25 dk).
  Tekrar `baslat` denince egitimler son tamamlanan bolumden, olcumler son tamamlanan kosudan devam eder.
- Bilgisayar yeniden baslatilirsa isler durur; `python yonetici.py baslat` ile devam edilir.
- Isler ve paralellik: `yonetici_isleri.json`. Kayit: `yonetici_kayit.txt`, egitim konsollari:
  `DQL_koridor/egitim_<kosu>_yonetici.txt`, olcum konsollari: `koridor_olcumleri/final_sonuclar/kosu_<plan>.txt`.

Yonetici su isleri yapar:

| Is | Aciklama |
|---|---|
| `ana_t2`, `ana_t3` egitimi | Mevcut yontemin (eski egitim talebi) ek egitim tohumlari 2 ve 3 |
| `duz_t1..3` egitimi | Ayni yontem, **duzeltilmis talepte** (`profil_orta.rou.xml`) yeniden egitim, tohum 11-13. Eski modeller ve sonuclar degismez |
| `ana` olcum plani | Tum referanslar + mevcut model, 3 profil x 10 test tohumu |
| `ablasyon` olcum plani | Ablasyonlar ve ortak test kalkani karsilastirmasi (orta profil) |
| `egitim_tohumlari` | `ana_t2`, `ana_t3` bitince olculur |
| `duzeltilmis_egitim` | `duz_t1..3` bitince olculur |
