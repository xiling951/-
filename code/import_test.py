"""Load the finished exchange asset into a clean Blender process without reference to .blend."""
import bpy,sys,json,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'build'/'九龙湖校区.glb'),import_pack_images=True)
objs=list(bpy.context.scene.objects)
ids=[o.get('OSM_way')for o in objs if 'OSM_way'in o]
trees=[o for o in objs if '林相 /' in o.name and o.type=='MESH']
positions=[tuple(round(a,2) for a in o.matrix_world.translation)for o in trees]
summary={'all':len(objs),'coarse_tree_objects':len(trees),'osm_ids':len(set(ids)),'images':len(bpy.data.images),'sample_positions':positions[:2]}
print("STUDIO GLB RELOAD",summary,flush=True)
assert len(set(ids))==201
(root/'work/reloaded.json').write_text(json.dumps(summary,ensure_ascii=False),encoding='utf8')
