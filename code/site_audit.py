"""Independent geometric checks of exterior studies. OSM overlap is NOT a survey accuracy measure."""
import json,sys,hashlib,csv
from pathlib import Path
import numpy as np
import shapely as sh
from cluster import district
from verify import digest
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text('utf8'))
plan=read('data/campus.json')
source=read('ref/osm.json')
raw={e['id']:e for e in source['elements']if e['type']=='way'}
blocks={r['id']:r for r in plan['buildings']}
assert len(raw)>201 and len(blocks)==201 and all(k in raw for k in blocks)
bounds={idx:sh.Polygon(r['shell']) for idx,r in blocks.items()}
assert all(g.is_valid and g.area>0 for g in bounds.values())
with (root/'data'/'建筑目录.csv').open(encoding='utf-8-sig')as f:
 table=list(csv.DictReader(f));assert len(table)==len(blocks)
 for entry in table:
  b=blocks[int(entry['OSM 轮廓编号'])]
  assert b['name']==entry['模型名称'] and b['grade']==entry['建模依据']and float(entry['主要高度约m'])==b['h']
# Horizontal bottom faces include actual entrance recesses. Do not take the convex hull,
# parapet outline or projecting canopy, which erase the concave bays in the source contours.
scores=[]
with np.load(root/'assets'/'facades.npz',allow_pickle=False) as archive:
 for idx,(key,levels)in district.items():
  b=blocks[idx];assert b['floors']==levels and b['grade']=='开源构件改造'
  v,i,l=[archive[key+'_'+j] for j in 'vil'];l=l.astype('i');polys=[]
  for start,size in zip(np.cumsum(l)-l,l):
   coords=v[i[start:start+size]]
   if coords[:,2].max()<.03:polys.append(sh.Polygon(coords[:,:2]).buffer(0))
  base=sh.union_all(polys);target=bounds[idx]
  score=base.intersection(target).area/base.union(target).area
  offset=base.centroid.distance(target.centroid)
  assert score>.95 and offset<1.,(key,score,offset)
  scores.append(dict(name=b['name'],osm=idx,part=key,footprint_iou=round(score,5),centroid_offset_m=round(offset,3),
                     map_area_m2=round(target.area,1),model_area_m2=round(base.area,1),bottom_faces=len(polys)))
forest=sh.points(np.array([t[:2]for t in plan['trees']]))
hero=sh.points(np.array([t[:2] for t in read('work/gardens.json')['canopy']]))
collisions={}
for k in ['buildings','water','asphalt','walk','cycle','bike','cars','meadow']:
 if k=='buildings':g=sh.union_all(list(bounds.values()))
 else:
  seq=[]
  for v,faces in plan['surfaces'][k]:seq.extend(sh.polygons(np.array(v)[np.array(faces)]))
  g=sh.union_all(seq)
 sh.prepare(g)
 collisions[k]=dict(regular=int(sh.contains(g,forest).sum()),near_field=int(sh.contains(g,hero).sum()))
print('Centre point overlaps',collisions,flush=True)
report=dict(footprints=len(blocks),map_time=source['osm3s']['timestamp_osm_base'],area_m2=plan['meta']['area'],osm_boundary=plan['meta']['source_boundary'],
 map_data_sha256=digest(root/'data/campus.json'),donor_geometry_sha256=digest(root/'assets/facades.npz'),
 note='仅比较九组模型底面与同源地图轮廓，不能推算实地误差。树木检查采用树干中心的平面投影，近景树可能位于花池、院落和架空区域。',
 regular=len(forest),near_field=len(hero),tree_centre_overlap=collisions,
 adapted_base=scores,min_iou=min(e['footprint_iou']for e in scores),max_iou=max(e['footprint_iou']for e in scores),
 mean_iou=round(sum(e['footprint_iou']for e in scores)/len(scores),5))
(root/'work'/'geometry.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('OSM comparison',len(scores),'range',report['min_iou'],report['max_iou'],'mean',report['mean_iou'])
assert all(r['regular']==0 for r in collisions.values())
