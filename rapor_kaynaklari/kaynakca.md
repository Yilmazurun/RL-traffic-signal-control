# Kaynakça (final rapor için)

Raporda metin içi atıflar yazar-yıl biçiminde verilir. Wei ve ark. (2019) iki ayrı
çalışma olduğundan **2019a** (PressLight) ve **2019b** (CoLight) olarak ayrılmıştır.

## Akademik kaynaklar

1. **Mnih, V.**, Kavukcuoglu, K., Silver, D., Rusu, A. A., Veness, J., Bellemare, M. G., Graves, A.,
   Riedmiller, M., Fidjeland, A. K., Ostrovski, G., Petersen, S., Beattie, C., Sadik, A., Antonoglou, I.,
   King, H., Kumaran, D., Wierstra, D., Legg, S., Hassabis, D. (2015). Human-level control through deep
   reinforcement learning. *Nature*, 518(7540), 529–533. https://doi.org/10.1038/nature14236
   — DQN.
2. **van Hasselt, H.**, Guez, A., Silver, D. (2016). Deep reinforcement learning with double Q-learning.
   *Proceedings of the AAAI Conference on Artificial Intelligence*, 30(1). https://doi.org/10.1609/aaai.v30i1.10295
   — Double DQN.
3. **Wei, H.**, Chen, C., Zheng, G., Wu, K., Gayah, V., Xu, K., Li, Z. (2019a). PressLight: Learning max
   pressure control to coordinate traffic signals in arterial network. *Proceedings of the 25th ACM SIGKDD
   International Conference on Knowledge Discovery & Data Mining (KDD '19)*, 1290–1298.
   https://doi.org/10.1145/3292500.3330949 — basınç ödülü.
4. **Wei, H.**, Xu, N., Zhang, H., Zheng, G., Zang, X., Chen, C., Zhang, W., Zhu, Y., Xu, K., Li, Z. (2019b).
   CoLight: Learning network-level cooperation for traffic signal control. *Proceedings of the 28th ACM
   International Conference on Information and Knowledge Management (CIKM '19)*, 1913–1922.
   https://doi.org/10.1145/3357384.3357902 — komşu kavşak bilgisi.
5. **Zhang, L.**, Wu, Q., Shen, J., Lü, L., Du, B., Wu, J. (2022). Expression might be enough: Representing
   pressure and demand for reinforcement learning based traffic signal control. *Proceedings of the 39th
   International Conference on Machine Learning (ICML 2022)*, PMLR 162.
   https://proceedings.mlr.press/v162/zhang22ah.html — Advanced-XLight; duran/hareketli araç ayrımı.
6. **Alshiekh, M.**, Bloem, R., Ehlers, R., Könighofer, B., Niekum, S., Topcu, U. (2018). Safe reinforcement
   learning via shielding. *Proceedings of the AAAI Conference on Artificial Intelligence*, 32(1), 2669–2678.
   https://doi.org/10.1609/aaai.v32i1.11797 — kalkanlı öğrenme.
7. **Varaiya, P.** (2013). Max pressure control of a network of signalized intersections. *Transportation
   Research Part C: Emerging Technologies*, 36, 177–195. https://doi.org/10.1016/j.trc.2013.08.014
   — Max-Pressure.
8. **Lopez, P. A.**, Behrisch, M., Bieker-Walz, L., Erdmann, J., Flötteröd, Y.-P., Hilbrich, R., Lücken, L.,
   Rummel, J., Wagner, P., Wießner, E. (2018). Microscopic traffic simulation using SUMO. *2018 21st
   International Conference on Intelligent Transportation Systems (ITSC)*, 2575–2582.
   https://doi.org/10.1109/ITSC.2018.8569938 — SUMO.

## Yazılım ve dokümantasyon

9. Eclipse SUMO 1.26.0 – Kullanıcı belgeleri. https://sumo.dlr.de/docs/
10. SUMO – Araç ekleme (Vehicle Insertion). https://sumo.dlr.de/userdoc/Simulation/VehicleInsertion.html
    — giriş kuyruğu ve `departLane` / `departSpeed` ayarları.
11. SUMO – TraCI (Traffic Control Interface). https://sumo.dlr.de/docs/TraCI.html
12. SUMO – Çıktılar: TripInfo, Summary, Statistic. https://sumo.dlr.de/docs/Simulation/Output/index.html
13. PyTorch 2.11. https://pytorch.org
14. OpenStreetMap katkıcıları. OpenStreetMap harita verisi (ODbL). https://www.openstreetmap.org
    — ağ geometrisi ve sergi görünümündeki bina şekilleri (`gorsel/`).

## Ağ geometrisi ve talep (raporda belirtilecek)

- **Ağ geometrisi:** Ağ dosyası (`yeni_normal_sure.net.xml`) **OpenStreetMap** verisinden türetilmiş
  (dosyada `origBoundary` 35,98–36,27° D / 41,34–41,54° K ve UTM 37N projeksiyonu kayıtlı; yol tipleri
  OSM etiketleri, ör. `highway.trunk`; koridor biçimi OSM'deki Atatürk Bulvarı / D010 ile örtüşüyor) ve
  SUMO netedit 1.26 ile düzenlenmiştir (kavşak fazları, detektörler). Atıf: "© OpenStreetMap katkıcıları,
  ODbL" — https://www.openstreetmap.org/copyright
- **Talep:** Talep gerçek trafik sayımına dayanmaz, **sentetiktir.** Eğitim talebi
  (`arac_talepleri/deneme_1.rou.xml`) netedit ile elle tanımlanmış olasılıklı akışlardır (3 dönem:
  0–3000 s düşük, 3000–7000 s zirve, 7000–12000 s normal). Final test profilleri
  (`profil_dusuk/orta/yuksek.rou.xml`) bu dosyadan `arac_talepleri/talep_profilleri.py` ile ana yol
  ve yan yol çarpanları uygulanarak üretilmiştir.
