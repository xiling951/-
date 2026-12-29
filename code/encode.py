"""Pack the native Blender frames into an H.264 file. Optional chapter text is separate."""
import subprocess as sub,sys,json,re,hashlib
from pathlib import Path
from credits import CREDIT
ROOT=Path(__file__).resolve().parents[1];BUILD=ROOT/'build';WORK=ROOT/'work'
MODE=sys.argv[1] if len(sys.argv)>1 else 'film'
film=MODE=='film';n=1248 if film else 144
title='飞越九龙湖' if film else '水晶爆破'
folder=WORK/MODE;files=sorted(folder.glob('*.png'))
assert [f.name for f in files]==['%04d.png'%i for i in range(1,n+1)],len(files)
assert all(f.stat().st_size>17000 for f in files)
out=BUILD/(title+'.mp4')
def time(k):
 n=round(k*1000/24)
 return '%02d:%02d:%02d,%03d'%(n//3600000,n//60000%60,n//1000%60,n%1000)
cuts=json.loads((WORK/'movie.json').read_text('utf8'))if film else [('水晶爆破',144)]
markers=[];f=0;cues=[]
for i,(label,N,*rest)in enumerate(cuts,1):
 markers.append(f/24);cues.append(f'{i}\n{time(f)} --> {time(f+N-1)}\n{label}\n');f+=N
assert f==n
if film:(BUILD/'飞越九龙湖.srt').write_text('\n'.join(cues),encoding='utf-8-sig')
args=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24','-threads','3','-start_number','1','-i',str(folder/'%04d.png'),
 '-frames:v',str(n),'-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
 '-c:v','libx264','-threads','6','-crf','16','-preset','medium','-tune','animation','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
 '-force_key_frames',','.join(map(str,markers)),'-movflags','+faststart','-metadata','title='+title+' | 东南大学九龙湖校区建模','-metadata','copyright='+CREDIT,'-metadata','comment=九龙湖校区 · 精细版 / 外景创作 · 含估算 / '+CREDIT,str(out)]
print('encode',out,flush=True);sub.run(args,check=True)
probe=json.loads(sub.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,nb_read_frames,duration,pix_fmt','-of','json',str(out)]))
assert len(probe['streams'])==1
v=probe['streams'][0];assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==('h264',1920,1080,'24/1',n)
assert abs(float(v['duration'])-n/24)<.01
print('verified',v,flush=True)
(WORK/(MODE+'-check.json')).write_text(json.dumps(probe,ensure_ascii=False,indent=2),encoding='utf8')
