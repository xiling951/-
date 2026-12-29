"""Optional data refresh. The distributed plan is frozen."""
from pathlib import Path
import requests,sys
out=Path(__file__).resolve().parents[1]/'ref'
out.mkdir(exist_ok=True)
q='''[out:json][timeout:70][bbox:31.875,118.798,31.900,118.832];
(way[building];way[highway];way[landuse];way[water];way[leisure];way[natural=water];way[amenity=university];rel[amenity=university];rel[building];rel[natural=water];);
out geom;'''
for base in ['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter']:
 try:
  r=requests.get(base,params={'data':q},headers={'User-Agent':'JiulonghuCampusArchitecturalStudy/1.0'},timeout=(12,90))
  print(base,r.status_code,len(r.content),r.text[:130],flush=True)
  if r.ok and len(r.json().get('elements',[]))>100:
   (out/'osm.json').write_bytes(r.content);print('elements',len(r.json()['elements']));break
 except Exception as e:print(str(e)[:150],flush=True)
