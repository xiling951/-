"""A local table of contents for the complete edition. No web server or dependencies."""
from pathlib import Path
import json,base64,html
root=Path(__file__).resolve().parents[1]
work=root/'work'
build=root/'build'
shots=json.loads((work/'shots.json').read_text(encoding='utf-8'))
chips=[]
ids={s[0]for s in shots}
spheres={s['id']for s in json.loads((work/'spheres.json').read_text('utf8'))}
pairs={s['id']for s in json.loads((work/'pairs.json').read_text('utf8'))}
assert len(ids)==54 and len(pairs)==27 and len(spheres)==15 and pairs|spheres<=ids
for num,title,*rest in shots:
    assert (build/'渲染图'/(num+'.png')).exists()
    tiny=base64.b64encode((work/'thumbs'/(num+'.jpg')).read_bytes()).decode()
    label=html.escape(title.replace('全景 · 校区沙盘','校区全景'))
    chips.append(f'<button class="shot" data-id="{num}" data-pano="{int(num in spheres)}" data-pair="{int(num in pairs)}" data-name="{label}"><img src="data:image/jpeg;base64,{tiny}" alt=""><span><b>{num}</b>{label}</span></button>')
for name in ['九龙湖全景.html','新旧对照.html','飞越九龙湖.srt','九龙湖校区图册.pdf','九龙湖漫游.html','飞越九龙湖.mp4','水晶爆破.mp4','九龙湖校区.blend','九龙湖校区.glb','建筑目录.csv']:
    assert (build/name).exists(),name
doc=(root/'web'/'gallery.html').read_text(encoding='utf-8').replace('<!-- THUMBNAILS -->','\n'.join(chips))
(build/'作品导览.html').write_text(doc,encoding='utf-8')
print('Published gallery',len(chips))
