"""Optional reduction of CC0 plants into static UV meshes for the vegetation collection."""
import json,bpy,numpy as np,hashlib,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1];ph=root/'study'/'ph';dst=root/'assets'/'plant'
parts={'fern_02':('a','b'),'potted_plant_02':('pot','leaves'),'grass_medium_01':('geonodes_large_a_LOD2',),'fir_tree_01':()}
built={}
for name,objects in parts.items():
 spec=json.loads((ph/(name+'.json')).read_text('utf8'))['blend']['1k']['blend']
 for k,f in spec['include'].items():
  if not ('_diff_'in k or '_alpha_'in k) or 'dry'in k:continue
  if name=='fir_tree_01'and not 'twig'in k:continue
  path=ph/f['url'].split('/')[-1]
  assert hashlib.file_digest(path.open('rb'),'md5').hexdigest()==f['md5']
  shutil.copy2(path,dst/path.name)
 if not objects:continue
 p=ph/(name+'_1k.blend')
 assert hashlib.file_digest(p.open('rb'),'md5').hexdigest()==spec['md5']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 for j,part in enumerate(objects):
  ob=bpy.data.objects[name+'_'+part];mesh=ob.data
  v=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',v.ravel())
  v=v@np.asarray(ob.matrix_world.to_3x3(),dtype='f').T
  if name=='potted_plant_02':v+=np.asarray(ob.matrix_world.translation,dtype='f')
  i=np.empty(len(mesh.loops),'i');l=np.empty(len(mesh.polygons),'i');uv=np.empty((len(i),2),'f')
  mesh.loops.foreach_get('vertex_index',i);mesh.polygons.foreach_get('loop_total',l);mesh.uv_layers.active.data.foreach_get('uv',uv.ravel())
  print(name,part,len(v),len(l),v.min(0).round(3),v.max(0).round(3),flush=True)
  for t,x in zip('vilu',(v,i,l,uv)):built[name+str(j)+'_'+t]=x
np.savez_compressed(dst/'specimens.npz',**built)
