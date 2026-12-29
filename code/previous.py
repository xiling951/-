"""Optional, read-only framing study. Requires a separate original 1.x Blender file outside this project.
The packaged comparison works entirely from the already rendered baseline in assets/before/.
"""
import sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lighting import *
from credits import OSM
old=ROOT.parent/'build'/'九龙湖校区.blend'
assert old.is_file()and old!=BUILD/'九龙湖校区.blend'
digest=hashlib.file_digest(old.open('rb'),'sha256').hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(old),load_ui=False,use_scripts=False)
s=sorted(bpy.data.scenes,key=lambda s:s.name)[0];bpy.context.window.scene=s
s.timeline_markers.clear()
ids=[3,4,6,7,10,11,12,13,16,17,22,28,31,32,34,36,37,38,39,42,44,45,46,47,48,49,50,51,52,53,54]
s.frame_end=54
for num,name,eye,look,lens in SHOTS:
 if int(num)not in ids:continue
 cam=link(bpy.data.objects.new('Matched '+num,bpy.data.cameras.new('Matched '+num)),s.collection)
 view(cam,eye,look,lens)
 s.timeline_markers.new(cam.name,frame=int(num)).camera=cam
gpu(s)
if s.cycles.device=='GPU':s.cycles.denoiser='OPTIX'
s.cycles.samples=24;s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.render.resolution_x=1620;s.render.resolution_y=1080
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.render.image_settings.color_mode='RGB'
dst=ROOT/'assets'/'before';dst.mkdir(exist_ok=True)
record={'source':'九龙湖校区 v1','blend_sha256':digest,'author':OSM,'views':[]}
for f in ids:
 s.frame_set(f);assert s.camera.name=='Matched %02d'%f
 path=dst/('%02d.jpg'%f)
 if not ('--append' in sys.argv and f<=44 and path.is_file()):
  s.render.filepath=str(path);bpy.ops.render.render(scene=s.name,write_still=True)
 record['views'].append(SHOTS[f-1]);log('old',f,path.stat().st_size)
assert digest==hashlib.file_digest(old.open('rb'),'sha256').hexdigest()
(dst/'cameras.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')
