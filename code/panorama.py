"""The spherical viewer includes Cycles renders and a georegistered inset. No network resources."""
from pathlib import Path
from PIL import Image
from credits import CREDIT
import sys,base64,json,hashlib
root=Path(__file__).resolve().parents[1]
trial='--proof'in sys.argv
folder=root/'review'/'sphere' if trial else root/'work'/'spheres'
items=json.loads((folder/'index.json').read_text('utf8'))
shots={s[0]:s for s in json.loads((root/'work'/'shots.json').read_text('utf8'))}
labels={
 '04':('图书馆门廊','站在广场看柱廊与台阶，转身可见月牙湾。',86),
 '34':('檐下题匾','沿雨棚的采光缝向上看，留意层层收进的门框。',99),
 '36':('九曲桥','沿木桥看向湖对岸，转身寻找图书馆和纪忠楼。',96),
 '39':('湖畔平台','从木质平台眺望湖面。这处休憩空间采用示意设计。',97),
 '10':('至善亭','环绕草坪的树木之间，亭门和题石朝向南面。',85),
 '33':('亭内藻井','向上看八角形藻井，向下看基座和地面的放射纹样。',94),
 '37':('教八站','站台上有候车长椅和站牌，背后是公共教学区。',71),
 '08':('焦廷标馆','沿道路看朱红色折面外壳及环绕门厅的体量。',91),
 '40':('体育馆','面对体育馆的宽台阶，可以看见环形幕墙下的环廊。',89),
 '38':('玫瑰园','从稍高处看步道和花坛。种植图案按景观效果设计。',90),
 '51':('梅园食堂','近看门廊格栅、玻璃门和两侧花槽。',89),
 '47':('金智楼','向上看角塔，转身比较中央大道两侧相对的院楼。',83),
 '52':('橘园食堂','观察沿街廊柱与红色题字，树梢上方是银白色屋檐。',96),
 '44':('中央大道','从树下向北看。不同树种和秋色为艺术化配置。',87),
 '19':('校园上空','从扇形大草坪向北俯瞰，在水系之间找到校园中轴。',97)}
def src(p,dim=None):
 with Image.open(p)as im:
  if dim:assert im.size==dim,(p,im.size)
  im.verify()
 return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
records=[];ledger=[]
for key,(name,note,hfov) in labels.items():
 entry=next(q for q in items if q['id']==key)
 assert entry['eye']==shots[key][2]
 size=(1280,640) if trial else (6144,3072)
 photo=folder/(key+'.jpg')
 ledger.append({**entry,'dimensions':size,'sha256':hashlib.sha256(photo.read_bytes()).hexdigest()})
 records.append(dict(**entry,name=name,note=note,fov=hfov,thumb=src(root/'work'/'thumbs'/(key+'.jpg')),image=src(photo,size)))
schema=(root/'web'/'panorama.html').read_text('utf8')
for marker,value in [('@@LICENSE@@',CREDIT),('@@SCRIPT@@',(root/'web'/'panorama.js').read_text('utf8')),('@@MAP@@',src(root/'work'/'proofs'/'13.jpg',(1620,1080))),('@@SCENES@@',json.dumps(records,ensure_ascii=False,separators=(',',':')))]:
 assert marker in schema
 schema=schema.replace(marker,value)
dest=root/'work'/'全景样片.html' if trial else root/'build'/'九龙湖全景.html'
dest.write_text(schema,encoding='utf8')
if not trial:(root/'work'/'spheres.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf8')
print('Equirectangular scenes',len(records),'bytes',dest.stat().st_size)
