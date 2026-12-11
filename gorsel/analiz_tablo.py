import json, numpy as np, utm, sys
from yol_cizgisi import *
xy=lambda e:[utm.lonlat_to_xy(p['lon'],p['lat']) for p in e['geometry']]
d=json.load(open('osm/d010.json',encoding='utf-8'))
EKSEN=(-0.66,0.75)
orta=orta_cizgi([xy(e) for e in d['elements']],EKSEN)
np.save('osm_orta.npy',orta)
print('orta cizgi uzunlugu',round(yay_uzunluklari(orta)[-1]))
t=json.load(open('osm/turgut_250.json',encoding='utf-8'))
L=[p for e in t['elements'] if e['tags'].get('highway')=='trunk_link' for p in xy(e)]
sT,_=yol_koordinati(orta,np.mean(L,0)); print('Turgut s',round(sT))
GW=[("atakum_lisesi",1166.61),("yesilyurt_avm",2052.51),("mimar_sinan",2454.75),("turkis",3208.90),("omurevleri",4189.25),("atakent",5676.82),("yenimahalle",6797.88),("pelitkoy",7767.89),("korfez",8374.28),("turgut_ozal",9902.74)]
print('--- SUMO mesafesinden tahmini gercek s')
for n,dd in GW: print(n, round(sT-(9902.74-dd)))
k=json.load(open('osm/kavsak_ozellikleri.json',encoding='utf-8'))
print('--- kavsak ozellikleri')
rows=[]
for e in k['elements']:
    p=np.mean(xy(e),0) if 'geometry' in e else utm.lonlat_to_xy(e['lon'],e['lat'])
    s,dd=yol_koordinati(orta,p); rows.append((round(s),round(dd),e['tags'].get('junction') or e['tags'].get('highway')))
for r in sorted(rows): print(r)
y=json.load(open('osm/onemli_yerler.json',encoding='utf-8'))
print('--- onemli yerler')
rows=[]
for e in y['elements']:
    if 'geometry' in e: g=xy(e)
    elif 'lat' in e: g=[utm.lonlat_to_xy(e['lon'],e['lat'])]
    elif 'bounds' in e: b=e['bounds']; g=[utm.lonlat_to_xy((b['minlon']+b['maxlon'])/2,(b['minlat']+b['maxlat'])/2)]
    else: continue
    s,dd=yol_koordinati(orta,np.mean(g,0)); tg=e['tags']
    if tg.get('highway')=='tram_stop' or abs(dd)<400: rows.append((round(s),round(dd),e['type'][0]+str(e['id']),tg.get('name'),[f'{a}={tg[a]}' for a in ('shop','amenity','leisure','tourism','building','highway') if a in tg]))
for r in sorted(rows): print(*r)
