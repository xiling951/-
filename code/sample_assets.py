"""Optional one-time mesh extraction. The distributed edition uses only the static npz file.
Run with Blender 4.5 --background --factory-startup --disable-autoexec --python code/sample_assets.py
after placing verified public donor files in study/. No donor scenes/scripts are distributed.
"""
from pathlib import Path
import hashlib, json, bpy, numpy as np, math
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
d=root/'study'
p=d/'dongbaiwei-v1.blend'
assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()=='b7beddf755a732d2aabbb05c8bc93d79a56f4b0feef0514445a5de8eb996e418'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
# The first building is the local pivot. Reset the donor's 3.66-degree yaw.
C,S=math.cos(math.radians(3.66)),math.sin(math.radians(3.66))
rot=np.array([[C,-S,0],[S,C,0],[0,0,1]],'d')
data={};info={}
names={
 'library':'李文正图书馆','crown':'图书馆 · 双庭屋面及金属阵列','entry':'图书馆 · 正门金匾与悬挑雨篷',
 'steps':'图书馆 · 双段台阶与石砌花台','court':'图书馆 · 南广场与横向绿篱',
 'social':'人文社科科研楼','terrace':'社科 · 阶梯楼翼与架空连廊','crest':'社科 · 波形铜红屋冠','boardwalk':'社科 · 临湖玻璃厅及滨水步道',
 'bio':'生医科研综合楼','green':'生医 · 雾青遮阳片与铜色裙房','bioplaza':'生医 · 入口广场与沿街绿化',
 'pavilion':'至善亭','coffer':'至善亭 · 八角藻井与天光口','tablet':'至善亭 · 斜面题石及铺地','terraceP':'至善亭 · 花岗岩台基与踏步',
 'stone':'南大门 · 校名石与门塔','southCN':'东南大学 | 金属字','southEN':'SOUTHEAST UNIVERSITY | 金属字',
 'west':'南门门房','east':'南门门房 · 02','island1':'环岛花坛','island2':'环岛花坛.001','island3':'环岛花坛.002',
 'car':'停车场 | 车辆点景'
}
def geometry(o,k,align=True):
 assert o.type=='MESH'
 mesh=o.data; v=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',v.ravel())
 tr=np.array(o.matrix_world);v=v.astype('d')@tr[:3,:3].T+tr[:3,3]
 if align:v=(v-np.array([7.,204.,0]))@rot
 n=len(mesh.polygons);nv=len(mesh.loops)
 idx=np.empty(nv,'i');lens=np.empty(n,'i');slots=np.empty(n,'i')
 mesh.loops.foreach_get('vertex_index',idx);mesh.polygons.foreach_get('loop_total',lens)
 mesh.polygons.foreach_get('material_index',slots)
 assert lens.sum()==len(idx) and lens.min()>=3 and np.isfinite(v).all()
 mats=[m.name if m else 'none' for m in mesh.materials]
 info[k]=dict(name=o.name,vertices=len(v),polygons=n,mats=mats,bounds=[v.min(0).round(4).tolist(),v.max(0).round(4).tolist()])
 data[k+'_v']=v.astype('<f4');data[k+'_i']=idx.astype('<u4');data[k+'_l']=lens.astype('<u2');data[k+'_m']=slots.astype('u1')
 print(k,o.name,n,np.round(v.min(0),2),np.round(v.max(0),2),flush=True)
for key,name in names.items():geometry(bpy.data.objects[name],key)
p=d/'ph'/'modular_street_seating_1k.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
for o in bpy.data.objects:
 if o.type=='MESH':
  print('PH',o.name,len(o.data.polygons),o.dimensions[:],o.location[:],[m.name for m in o.data.materials],flush=True)
  geometry(o,'seat'+str(len([k for k in info if k.startswith('seat')])),False)
out=root/'assets'
np.savez_compressed(out/'architecture.npz',**data)
(out/'architecture.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
print('static data bytes',(out/'architecture.npz').stat().st_size)
