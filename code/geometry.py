from pathlib import Path
from math import *
import json
from shapely.geometry import Polygon,LineString, Point
from shapely import make_valid, affinity
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data';DATA.mkdir(exist_ok=True)
ref=ROOT/'ref'
raw=json.loads((ref/'osm.json').read_text('utf8'))
ways={e['id']:e for e in raw['elements'] if e['type']=='way'}
origin=(118.81408,31.88984)
def unit(p):return (round((p['lon']-origin[0])*94609,3),round((p['lat']-origin[1])*110888,3))
def points(i):
 return [unit(k) for k in ways[i]['geometry'] if k]
def poly(i):return Polygon(points(i)).buffer(0)
def line(i):return LineString(points(i))
def tag(i):return ways[i].get('tags',{})
def name(i):return tag(i).get('name','')
campus=poly(171389014)
def stat(g):return tuple(round(x) for x in (g.centroid.x,g.centroid.y,*g.bounds,g.area))
bids=[i for i in ways if 'building' in tag(i) and len(points(i))>=3 and campus.buffer(8).intersects(poly(i))]
if __name__=='__main__':
 print('campus',stat(campus),len(bids))
 print('buildings')
 for i in bids:
  nm=name(i)
  if not (tag(i)['building']=='dormitory' or (nm[:2] in ['橘园','梅园','桃园'] and '食堂' not in nm)):
   print(i,nm,tag(i).get('building'),stat(poly(i)))
 print('key outlines')
 for i in (300030310,300020024,300030325,630686644,300020042,1315047648,1189832655):
  print(i,name(i),[tuple(round(c,1) for c in p)for p in points(i)])
 for i in ways:
  t=tag(i)
  if ('water' in t or t.get('natural')=='water' or t.get('leisure')=='track' or 'bridge' in t or 'landuse' in t) and campus.intersects(line(i)):
   print(i,name(i),t.get('natural',t.get('landuse',t.get('leisure',t.get('bridge')))),stat(poly(i) if len(points(i))>=4 and points(i)[0]==points(i)[-1] else line(i)))
