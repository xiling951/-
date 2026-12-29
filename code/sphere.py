"""Cycles spherical field study from the saved model. Cameras look in +Y with a local yaw."""
import argparse,json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lighting import *
p=argparse.ArgumentParser()
p.add_argument('--ids',default='04,34,36,39,10,33,37,08,40,38,51,47,52,44,19')
p.add_argument('--dest',default='work/spheres')
p.add_argument('--size',type=int,default=6144)
p.add_argument('--samples',type=int,default=28)
p.add_argument('--skip',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'build'/'九龙湖校区.blend'),use_scripts=False,load_ui=False)
s=sorted(bpy.data.scenes,key=lambda a:a.name)[0]
bpy.context.window.scene=s;s.timeline_markers.clear();s.frame_set(1);gpu(s)
if s.cycles.device=='GPU' and bpy.context.preferences.addons['cycles'].preferences.compute_device_type=='OPTIX':
 s.cycles.denoiser='OPTIX'
s.render.resolution_x=args.size;s.render.resolution_y=args.size//2;s.render.resolution_percentage=100
s.cycles.samples=args.samples;s.cycles.use_auto_tile=True;s.cycles.tile_size=1536;s.render.use_persistent_data=False
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;s.render.image_settings.color_mode='RGB'
out=ROOT/args.dest;out.mkdir(parents=True,exist_ok=True)
cam=link(bpy.data.objects.new('Panorama',bpy.data.cameras.new('Panorama')),s.collection)
s.camera=cam
cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR'
cam.data.clip_start=.06;cam.data.clip_end=9000
views=[]
for item in args.ids.split(','):
 k=int(item)
 idx,title,eye,target,lens=SHOTS[k-1]
 # Sky stays level. Initial inclination is a viewing parameter.
 dx,dy,dz=[target[n]-eye[n]for n in range(3)]
 yaw=math.atan2(dx,dy)
 cam.location=eye;cam.rotation_euler=(math.pi/2,0,-yaw)
 pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy)))
 dest=out/(idx+'.jpg')
 views.append(dict(id=idx,title=title,yaw=round(math.degrees(yaw),5),pitch=round(pitch,3),eye=eye))
 if args.skip and dest.exists()and dest.stat().st_size>10000:continue
 s.render.filepath=str(dest);log('sphere',idx,title,'start')
 bpy.ops.render.render(scene=s.name,write_still=True)
 assert dest.stat().st_size>10000
 log('sphere',idx,'complete',dest.stat().st_size)
(out/'index.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),'utf-8')
