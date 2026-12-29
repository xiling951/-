"""Publish camera renders, lossless and JPEG proofs used in the printed booklet."""
from pathlib import Path
import json, csv, shutil, struct, subprocess, zlib
from credits import CREDIT

root=Path(__file__).resolve().parents[1]
work=root/'work'
build=root/'build'
shots=json.loads((work/'shots.json').read_text(encoding='utf-8'))
assert [s[0] for s in shots]==[f"{i:02}" for i in range(1,len(shots)+1)]
dest=build/'渲染图'
dest.mkdir(parents=True,exist_ok=True)
for sid,name,eye,look,lens in shots:
    src=work/'stills'/(sid+'.png')
    with src.open('rb') as f:
        header=f.read(24)
        assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:24])==(2688,1792),src
    raw=src.read_bytes()
    assert raw[12:16]==b'IHDR'
    note=b'iTXt'+b'Copyright\0\0\0\0\0'+CREDIT.encode('utf8')
    packed=struct.pack('>I',len(note)-4)+note+struct.pack('>I',zlib.crc32(note))
    (dest/src.name).write_bytes(raw[:33]+packed+raw[33:])
with (dest/'机位索引.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['图片','相机帧号','名称','投影','焦距(mm)','正交宽度(m)','相机 X','相机 Y','相机 Z','目标 X','目标 Y','目标 Z'])
    for sid,name,eye,look,lens in shots:
        out.writerow([sid+'.png',int(sid),name,'正交' if lens<0 else '透视',lens if lens>0 else '',-lens if lens<0 else '',*eye,*look])
shutil.copy2(root/'data'/'建筑目录.csv',build/'建筑目录.csv')
proofs=work/'proofs'
proofs.mkdir(parents=True,exist_ok=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','1','-start_number','1','-i',str(work/'stills'/'%02d.png'),
                '-vf','scale=1620:1080:flags=lanczos','-pix_fmt','yuvj444p','-q:v','3','-frames:v',str(len(shots)),'-start_number','1',str(proofs/'%02d.jpg')],check=True)
assert all((proofs/(s[0]+'.jpg')).stat().st_size>30000 for s in shots)
print('Published',len(shots),'renders and album proofs.', flush=True)
