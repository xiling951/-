"""Match two independently rendered scenes by camera, and publish a portable proof."""
from pathlib import Path
import base64,json,hashlib
from credits import CREDIT
from PIL import Image
root=Path(__file__).resolve().parents[1]
baseline=root/'assets'/'before'
old=json.loads((baseline/'cameras.json').read_text('utf8'))
new=json.loads((root/'work'/'shots.json').read_text('utf8'))
descriptions=[
 (4,'图书馆','调整立柱间距和门廊进深，重建连续台阶、石材分缝与两侧花境。'),
 (46,'中央大道花园','依据步道环线和校友总会的航拍照片，细化拼花石材、对称花带和成排树木。'),
 (47,'金智楼','对照教育基金会的公开照片，校准角塔与屋檐，补出深浅不同的开启扇与楼名。'),
 (48,'计算机楼','按学院公开照片细化塔身、入口玻璃和坡屋顶。注意主楼与后方楼体的相对高度。'),
 (51,'梅园食堂','对照总务处照片，调整灰色格栅、白色餐厅题字与玻璃门，在入口布置矮花台。'),
 (52,'橘园食堂','补上沿街柱廊、浅色横梁和红色题字，调整前场铺装。'),
 (53,'桃园食堂','将入口区改成深灰色横檐、立体中英文题字和玻璃门扇。'),
 (17,'屋面','从高处看两座内院、连廊、屋顶格栅与接入中庭的玻璃采光顶。'),
 (34,'题匾','抬头看雨棚的双采光缝、立柱收口、匾额比例和入口玻璃分格。'),
 (3,'月牙湾','拉开视距观察南立面的整体比例、临水台阶与两排树木的间距。'),
 (10,'至善亭','调整八角亭的开口、石材和基座，补上题石和装饰纹样。'),
 (11,'社科楼','按另一套建筑模型修正主楼和退台的关系，区分红色屋冠、玻璃幕墙与底部平台。'),
 (28,'社科楼湖岸','从水边观察悬挑体量、退台下方的入口和沿湖林带。'),
 (32,'生医楼','重塑楼体与裙房的高差，细化竖向遮阳构件、幕墙分格和砖红色基座。'),
 (37,'教八站','在公开地图标出的站点补上候车亭、站名牌、长椅和站台铺装。'),
 (38,'玫瑰园','依据公园范围重做环形步道和花坛。园内种植图案为艺术化设计。'),
 (39,'中心湖','新增木质观景台、横向栏杆和座椅。平台位置与造型按景观效果布置。'),
 (44,'中央大道','近处换成有枝条和纹理叶片的行道树，远景保留轻量树冠。'),
 (45,'中轴鸟瞰','从南面俯瞰图书馆、大草坪和中央大道，比较院系楼的屋顶和中轴花园。'),
 (49,'田家炳楼','校准两段楼体的轮廓，在南侧入口细化玻璃门厅和立面竖向楼名。'),
 (50,'软件楼','将低矮的通用楼体替换为带坡顶和入口雨棚的模型，加入窗台、分格和上悬窗。'),
 (54,'电工实验楼','重做坡屋顶和窗列，细化门廊、题字和接入步道的铺装。'),
 (42,'梅园','细化山墙、窗台与空调外机的表面，整理楼间通行空间和自行车停放区。'),
 (6,'九曲桥','对比中心湖水色、岸线材料、树冠和远处的楼体。'),
 (16,'体育组团','从上方观察灰色金属屋面、周围建筑与道路绿化的关系。'),
 (13,'总平面','在同一正投影下核对建筑轮廓、庭院、绿地和道路。两版使用相同的校园范围。'),
 (31,'南大门','旧镜头被原来的门体挡住。固定相机后，可以看到重新校准的两座门楼和校名石。')]
views={v[0]:v for v in old['views']}
def encoded(p):
    with Image.open(p) as im:
        assert im.size==(1620,1080) and im.format=='JPEG',p
        im.verify()
    return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
pairs=[]
for n,short,detail in descriptions:
    sid=f'{n:02d}'
    assert views[sid]==new[n-1] and sid==new[n-1][0],sid
    pairs.append(dict(id=sid,label=short,title=views[sid][1],body=detail,
                       old=encoded(baseline/(sid+'.jpg')),new=encoded(root/'work'/'proofs'/(sid+'.jpg'))))
assert len({p['id'] for p in pairs})==len(pairs)
(root/'work'/'pairs.json').write_text(json.dumps([{k:v for k,v in p.items() if k not in ('old','new')} for p in pairs],ensure_ascii=False,indent=2),'utf8')
html=(root/'web'/'compare.html').read_text('utf8').replace('@@CREDIT@@',CREDIT)
assert html.count('@@DATA@@')==1
dest=root/'build'/'新旧对照.html'
dest.write_text(html.replace('@@DATA@@',json.dumps(pairs,ensure_ascii=False,separators=(',',':'))),'utf8')
print(len(pairs),'pairs',dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
