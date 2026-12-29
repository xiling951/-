"""Export the authored Blender exhibit alone for interactive playback."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from craft import *
from film import CUTS
bpy.ops.wm.open_mainfile(filepath=str(BUILD/'九龙湖校区.blend'))
s=sorted(bpy.data.scenes,key=lambda s:s.name)[2];bpy.context.window.scene=s;s.frame_set(1)
bpy.context.view_layer.update()
parts=next(c for c in s.collection.children if c.name.startswith('93 '));assert len(parts.objects)>80
for o in s.objects:
 need=o.name in parts.objects and o.type=='MESH'
 if need or o.select_get():o.select_set(need)
dest=WORK/'fx.glb'
bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_animations=True,
 export_animation_mode='SCENE',export_frame_range=True,export_force_sampling=True,
 export_materials='EXPORT',export_image_format='AUTO',export_texcoords=True,export_normals=True,export_extras=False,
 export_apply=False,export_cameras=False,use_selection=True,use_active_scene=True,
 export_yup=True,export_lights=False)
(WORK/'movie.json').write_text(json.dumps(CUTS,ensure_ascii=False),encoding='utf8')
log('exhibit bytes',dest.stat().st_size)
