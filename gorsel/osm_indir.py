"""Koridor icin OSM verisini indirir (Overpass). (c) OpenStreetMap katkicilari, ODbL."""
import sys, time, urllib.parse, urllib.request
from pathlib import Path

SUNUCULAR = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter",
             "https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter"]


def indir(sorgu, hedef):
    hedef = Path(hedef)
    if hedef.exists() and hedef.stat().st_size > 100:
        return hedef
    veri = urllib.parse.urlencode({"data": sorgu}).encode()
    for deneme in range(6):
        for url in SUNUCULAR:
            try:
                req = urllib.request.Request(url, data=veri, headers={"User-Agent": "sumo-gorsel-script"})
                icerik = urllib.request.urlopen(req, timeout=240).read()
                if icerik.lstrip().startswith(b"{"):
                    hedef.write_bytes(icerik)
                    return hedef
            except Exception as e:  # sunucu dolu vb.
                print("  ", url, e, file=sys.stderr)
        time.sleep(10 * (deneme + 1))
    raise RuntimeError("OSM indirilemedi: " + str(hedef))


if __name__ == "__main__":
    osm = Path(__file__).resolve().parent / "osm"
    osm.mkdir(exist_ok=True)
    bbox = "41.32,36.19,41.40,36.31"
    indir(f'[out:json][timeout:180];way({bbox})["highway"~"^(trunk|primary)$"]["name"~"Atatürk Bulvarı"];out geom tags;', osm / "d010.json")
    indir(f'[out:json][timeout:180];way({bbox})["highway"~"^(trunk|primary)$"]["name"~"Atatürk Bulvarı"]->.d;'
          f'(node(around.d:40)["highway"="traffic_signals"];way(around.d:60)["junction"~"roundabout|circular"];'
          f'way(around.d:5)["highway"="trunk_link"];);out geom tags;', osm / "kavsak_ozellikleri.json")
    indir(f'[out:json][timeout:180];way({bbox})["highway"~"^(trunk|primary)$"]["name"~"Atatürk Bulvarı"]->.d;'
          f'(nwr(around.d:400)["name"]["shop"="mall"];'
          f'nwr(around.d:400)["name"]["amenity"~"^(school|university|college|hospital|townhall|police|place_of_worship|library|marketplace)$"];'
          f'nwr(around.d:400)["name"]["leisure"~"^(park|stadium|sports_centre)$"];'
          f'nwr(around.d:400)["name"]["tourism"];nwr(around.d:400)["name"]["building"~"dormitory|university|hospital"];'
          f'nwr(around.d:400)["name"]["highway"="tram_stop"];);out geom tags;', osm / "onemli_yerler.json")
    print("tamam")
