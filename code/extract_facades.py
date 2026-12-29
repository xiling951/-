"""Optional one-time mesh extraction. The distributed edition uses only the static npz file.
Run with Blender 4.5 --background --factory-startup --disable-autoexec --python code/extract_facades.py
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
 "meiyuan": "梅园食堂",
 "juyuan": "橘园食堂",
 "taoyuan": "桃园食堂",
 "jinzhi": "金智楼",
 "cse": "计算机楼",
 "tian": "田家炳楼 · 02",
 "tianN": "田家炳楼",
 "soft": "软件楼",
 "e2": "电子电工实验楼"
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
out=root/'assets'
np.savez_compressed(out/'facades.npz',**data)
(out/'facades.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
