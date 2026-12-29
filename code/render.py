"""Load the actual saved file and render selected frames. No geometry is regenerated."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lighting import *
p=argparse.ArgumentParser()
p.add_argument('--mode',choices=['stills','film','fx'],default='stills')
p.add_argument('--frames',default='1')
p.add_argument('--folder',default='review')
p.add_argument('--size',type=int,default=1200)
p.add_argument('--samples',type=int,default=8)
p.add_argument('--ratio',type=float)
p.add_argument('--quality',choices=['studio','preview'],default='preview')
p.add_argument('--skip',action='store_true')
p.add_argument('--src',default='build/九龙湖校区.blend')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
bpy.ops.wm.open_mainfile(filepath=str(ROOT/args.src))
s=sorted(bpy.data.scenes,key=lambda a:a.name)[['stills','film','fx'].index(args.mode)]
bpy.context.window.scene=s;gpu(s)
if args.quality=='preview' and s.cycles.device=='GPU':
 try:
  if bpy.context.preferences.addons['cycles'].preferences.compute_device_type=='OPTIX':s.cycles.denoiser='OPTIX'
 except Exception:pass
s.render.resolution_x=args.size
height=round(args.size*(args.ratio or (2./3 if args.mode=='stills' else 9/16)))
s.render.resolution_y=height;s.render.resolution_percentage=100
s.cycles.samples=args.samples
s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.compression=18
s.render.image_settings.color_depth='8';s.render.image_settings.color_mode='RGB'
out=ROOT/args.folder;out.mkdir(parents=True,exist_ok=True)
def frames(text):
 if text=='all':return list(range(1,s.frame_end+1))
 if text=='check':
  a=sorted(m.frame for m in s.timeline_markers)+[s.frame_end+1]
  return sorted(set(k for i,j in zip(a,a[1:]) for k in (i,(i+j)//2,j-1)))
 head=[]
 for q in text.split(','):
  if '-' in q:
   a,b=q.split('-');head+=list(range(int(a),int(b)+1))
  else:head.append(int(q))
 return head
for k in frames(args.frames):
 assert 1<=k<=s.frame_end
 suffix='%02d' if args.mode=='stills' else '%04d'
 dest=out/((suffix%k)+'.png')
 if args.skip and dest.is_file() and dest.stat().st_size>10000:continue
 s.frame_set(k)
 if args.mode!='fx':
  correct=max([m for m in s.timeline_markers if m.frame<=k and m.camera],key=lambda m:m.frame)
  if s.camera!=correct.camera:raise AssertionError('Unbound shot '+str(k))
 s.render.filepath=str(dest)
 log('render',args.mode,k,s.camera.name)
 bpy.ops.render.render(scene=s.name,write_still=True)
 assert dest.stat().st_size>1000
 log('written',args.mode,k)
log('complete')
