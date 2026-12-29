"""Inspect planted centres against actual meshes including custom courtyards, not only OSM polygons."""
from pathlib import Path
import bpy,sys,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
file=root/'build'/'九龙湖校区.blend'
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
s=sorted(bpy.data.scenes,key=lambda x:x.name)[0];bpy.context.window.scene=s
points=json.loads((root/'work'/'gardens.json').read_text('utf8'))['canopy']
plants=[o for o in s.objects if o.get('prototype')=='plant_canopy']
positions=sorted([(o.matrix_world.translation.copy(),o)for o in plants],key=lambda q:q[1].name)
assert len(positions)==len(points)
regular=[]
for ob in s.objects:
 if 'tree'in ob:regular.append(ob.matrix_world.translation.copy())
 if 'tree'in ob or str(ob.get('prototype','')).startswith('plant_'):ob.hide_viewport=True
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def hit(x,y,z,direction,distance):
 good,hit,normal,face,ob,mat=s.ray_cast(dg,Vector((x,y,z)),Vector((0,0,direction)),distance=distance)
 return (ob.name,round(hit.z,3)) if good else (None,None)
values=[]
for j,(x,y,z,h)in enumerate(points):
 pos,o=min(positions,key=lambda q:(q[0].x-x)**2+(q[0].y-y)**2)
 assert abs(pos.x-x)<.005 and abs(pos.y-y)<.005
 base=min((o.matrix_world@Vector(t)).z for t in o.bound_box)
 floor=hit(x,y,z+.3,-1,6);over=hit(x,y,z+.3,1,h-.55)
 values.append(dict(index=j,base=round(base,3),support=floor,above=over,gap=round(base-floor[1],3)if floor[0]else 99))
probes=[]
for j,p in enumerate(regular):
 h=hit(p.x,p.y,p.z+.55,1,4.45)
 if h[0]:probes.append(dict(centre=[round(p.x,2),round(p.y,2)],hit=h))
report=dict(max_visible_base_gap=max(t['gap']for t in values),
 near=len(points),regular=len(regular),details=values,regular_centre_hits=probes)
(root/'work'/'clearances.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
print('Centres',len(values),'elevated',sum(t['gap']>.05 for t in values),'overhead',sum(t['above'][0]is not None for t in values),'regular',len(probes))
for t in values:
 if t['gap']>.05 or t['above'][0]:print(t)
