"""Round-trip checks on the .blend itself. Use a fresh Blender process."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import *
from collections import Counter
import hashlib
fn=BUILD/'九龙湖校区.blend'
bpy.ops.wm.open_mainfile(filepath=str(fn))
main,film,fx=sorted(bpy.data.scenes,key=lambda s:s.name)
assert bpy.context.scene==main
assert main.camera and main.camera.name.startswith('01 ')
assert len(main.timeline_markers)==54
assert len(film.timeline_markers)==14
assert film.frame_end==1248 and fx.frame_end==144
ids=Counter(int(o['OSM_way'])for o in main.objects if 'OSM_way' in o)
assert sorted(ids)==sorted(catalog) and all(k==1 for k in ids.values())
forest=[o for o in main.objects if 'tree' in o]
assert len(forest)==len(plan['trees'])
assert len(set(o.data.name for o in forest))==18
detail=Counter(o['prototype'] for o in main.objects if o.get('prototype'))
specimens=[o for o in main.objects if o.get('构件编号')]
expected={'pavilion','coffer','terraceP','tablet','entry','library','steps','court','crown','east','west','stone','southCN','southEN','social','terrace','boardwalk','crest','bio','green','bioplaza','island1','island2','island3'}
from cluster import district
expected.update(q[0] for q in district.values())
assert sorted(o['构件编号']for o in specimens)==sorted(expected)
assert all('dongbaiwei'in o['几何来源']for o in specimens)
assert all(o.get('分组原型') is None for o in main.objects)
for key,n in json.loads((WORK/'gardens.json').read_text('utf8'))['counts'].items():assert detail['plant_'+key]==n
for typ,prefix in [('cars','car_'),('bike','bike_')]:
 assert sum(item[5]for item in plan['public']['stalls'] if item[1]==typ)==sum(n for k,n in detail.items() if k.startswith(prefix))
images=[i for i in bpy.data.images if i.users>0 and i.type=='IMAGE']
assert all(i.packed_file for i in images)
assert not bpy.utils.blend_paths(absolute=True,packed=False,local=True),bpy.utils.blend_paths(absolute=True,packed=False,local=True)
met={};surfaces=sum(len(o.data.polygons) for o in main.objects if o.type=='MESH')
meshes={o.data.name:o.data for o in main.objects if o.type=='MESH'}
vertices=faces=triangles=0
for k,M in meshes.items():
 nv=len(M.vertices);nf=len(M.polygons)
 assert nv and nf,k
 co=np.empty(nv*3,dtype='f');M.vertices.foreach_get('co',co);assert np.isfinite(co).all(),k
 assert all(mat for mat in M.materials),k
 vertices+=nv;faces+=nf;triangles+=len(M.loops)-2*nf
 for layer in M.uv_layers:
  val=np.empty(2*len(layer.data),dtype='f')
  layer.data.foreach_get('uv',val)
  assert np.isfinite(val).all(),k
for s in [main,film]:
 bpy.context.window.scene=s
 for m in s.timeline_markers:
  s.frame_set(m.frame)
  assert s.camera==m.camera and s.camera in list(s.objects)
  assert s.camera.data.clip_end>=5000
bpy.context.window.scene=fx
pieces=[o for o in fx.objects if o.name.startswith('碎晶 ·')]
assert len(pieces)==48
bpy.context.view_layer.update()
def evaluate(k):
 fx.frame_set(k);dg=bpy.context.evaluated_depsgraph_get();dg.update()
 return dg
def loc(k):
 dg=evaluate(k)
 return np.array([list(x.evaluated_get(dg).matrix_world.translation)for x in pieces])
a,b,d=loc(1),loc(64),loc(144)
assert np.max(np.abs(a-d))<.001
log('displacement 64',np.round(np.linalg.norm(a-b,axis=1),2))
traj=[]
assert not any(o.name in main.objects for o in pieces)
bounds=[]
for f in range(1,145):
 dg=evaluate(f)
 traj.append(np.array([tuple(x.evaluated_get(dg).matrix_world.translation)for x in pieces]))
 mat=fx.camera.evaluated_get(dg).matrix_world.inverted()
 for ob in pieces:
  m=mat@ob.evaluated_get(dg).matrix_world
  for v in ob.data.vertices:
   x,y,z=m@v.co
   assert z<0,(f,x,y,z,ob.name,str(bpy.context.scene),str(dg.scene))
   bounds.append((.5+x*fx.camera.data.lens/(36*-z),.5+y*fx.camera.data.lens/(36*9/16*-z)))
bounds=np.array(bounds)
disp=np.linalg.norm(np.array(traj)-a,axis=2)
log('range',np.round(disp.max(axis=0),2))
assert disp.max(axis=0).min()>.55
log('crystal projection',bounds.min(0),bounds.max(0))
assert bounds.min()>.027 and bounds.max()<.974
report={'status':'PASS','blender':bpy.app.version_string,'sha256':hashlib.file_digest(fn.open('rb'),'sha256').hexdigest(),
'file_bytes':fn.stat().st_size,'scenes':[s.name for s in (main,film,fx)],'map_attribution':plan['meta']['attribution'],
'footprints':len(ids),'coverage':dict(Counter(b['grade']for b in catalog.values())),
'mesh_objects':sum(o.type=='MESH' for o in main.objects),'distinct_meshes':len(meshes),
'vertices_distinct':vertices,'faces_distinct':faces,'triangles_distinct':triangles,
'faces_including_instances':surfaces,'packed_images':len(images),'unpacked_paths':[],
'main_materials':len(set(mat.name for m in meshes.values()for mat in m.materials)),
'adapted_meshes':len(specimens),'details':dict(sorted(detail.items())),'street_instances':sum(detail.values()),'total_trees':len(forest)+detail['plant_canopy'],'landuse':{k:len(v)for k,v in plan['public']['ids'].items()},'road_crossings':len(plan['public']['zebras']),
'bridge_objects':len(plan['bridges']),'trees':len(forest),'tree_prototypes':18,'stills':len(main.timeline_markers),'film_shots':len(film.timeline_markers),
'film_frames':film.frame_end,'crystal_frames':fx.frame_end,'crystal_shards':len(pieces),'crystal_loop_error':float(np.max(np.abs(a-d))),'crystal_in_frame':True,'minimum_crystal_margin':round(float(min(bounds.min(),1-bounds.max())),5)}
log(report)
(BUILD/'检查结果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
