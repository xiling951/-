"""Extract swatches of CC0 botany for an instanced, portable Blender collection. See asset notes."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
D=Path(__file__).resolve().parents[1]
ph=D/'study'/'ph';dst=D/'assets'/'plant'
data={};meta={}
def collect(obj,key,material=None):
 mesh=obj.data;v=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',v.ravel())
 local=np.asarray(obj.matrix_world.to_3x3(),dtype='f')
 v=v@local.T
 n=len(mesh.polygons);idx=np.empty(len(mesh.loops),'i');length=np.empty(n,'i');slot=np.empty(n,'i')
 mesh.loops.foreach_get('vertex_index',idx);mesh.polygons.foreach_get('loop_total',length)
 mesh.polygons.foreach_get('material_index',slot)
 uv=np.empty((len(idx),2),'f');mesh.uv_layers.active.data.foreach_get('uv',uv.ravel())
 materials=[m.name for m in mesh.materials]
 if material is not None:
  keep=(slot==materials.index(material));use=np.repeat(keep,length);length=length[keep];uv=uv[use];which,idx=np.unique(idx[use],return_inverse=True);v=v[which]
 print(key,'v',len(v),'p',len(length),'bounds',v.min(0).round(2),v.max(0).round(2),flush=True)
 if key=='canopy':
  # Leaflet centres describe the real distribution. Rebuild them with lower-cost branching clusters.
  p=np.cumsum(length)-length
  c=(np.add.reduceat(v[idx],p,axis=0)/length[:,None]).astype('f')
  for scale in [.27,.37,.47,.57,.67]:
   print('scale',scale,'occupied',len(np.unique((c/scale).round().astype('i'),axis=0)),flush=True)
  data['scatter']=c[::23].astype('f')
  return
 if key=='twigs':
  # Keep closed portions of the branch mesh with a simple position grid collapse.
  # Reproject the original bark texture below using world height.
  for res in [.022,.041,.067,.089]:
   bins,first,inv=np.unique(np.round(v/res).astype('i'),axis=0,return_index=True,return_inverse=True)
   s=np.cumsum(length)-length
   ar=inv[idx];mask=np.zeros(len(length),dtype=bool)
   for steps in [3,4]:
    loc=s[length==steps]
    points=ar[loc[:,None]+np.arange(steps)]
    mask[length==steps]=(np.diff(np.sort(points,axis=1),axis=1)>0).all(axis=1)
   print('twigs',res,mask.sum(),flush=True)
   if mask.sum()<52000:break
  uv=uv[np.repeat(mask,length)];idx=ar[np.repeat(mask,length)]
  ids,idx=np.unique(idx,return_inverse=True);idx=idx.ravel()
  v=v[first[ids]];length=length[mask]
 if key=='branches':return
 data[key+'_v']=v;data[key+'_i']=idx.astype('u4');data[key+'_l']=length.astype('u2');data[key+'_u']=uv
 meta[key]=[obj.name,len(v),len(length)]
for name,items in [('flower_gazania',['b_LOD1','d_LOD1','c_LOD2']),('flower_empodium',['d_LOD2','e_LOD1']),('shrub_02',['a_LOD2','b_LOD2','d_LOD2']),('jacaranda_tree',['trunk_LOD1','leaves_d_LOD1','leaves_e_LOD1'])]:
 p=ph/(name+'_1k.blend')
 spec=json.loads((ph/(name+'.json')).read_text('utf8'))['blend']['1k']['blend']
 assert hashlib.file_digest(p.open('rb'),'md5').hexdigest()==spec['md5']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 for j,suf in enumerate(items):collect(bpy.data.objects[name+'_'+suf],name+str(j))
 if name=='jacaranda_tree':
  main=bpy.data.objects['jacaranda_tree_LOD1']
  for key,source in [('canopy','leaves'),('twigs','branches')]:collect(main,key,name+'_'+source)
np.savez_compressed(dst/'kit.npz',**data)
(dst/'kit.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
print('kit bytes',(dst/'kit.npz').stat().st_size)
