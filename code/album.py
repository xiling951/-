"""Landscape presentation booklet. Use --proof for the quick review images."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,Color
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fontlib
from reportlab.pdfbase.ttfonts import TTFont
from math import sin,cos,radians
import sys,os,shutil,json,subprocess
from reportlab import rl_config
rl_config.useA85=0
from pypdf import PdfReader
from credits import CREDIT
CC='https://creativecommons.org/licenses/by/4.0/'
MODEL='https://github.com/dongbaiwei/SEU-Jiulonghu'
ROOT=Path(__file__).resolve().parents[1]
PROOF='--proof'in sys.argv
SNAPSHOT='--snapshot' in sys.argv
OUT=ROOT/'output'/'pdf';OUT.mkdir(parents=True,exist_ok=True)
TMP=ROOT/'tmp'/'pdfs';TMP.mkdir(parents=True,exist_ok=True)
BUILD=ROOT/'build';REVIEW=ROOT/'review'
IM=REVIEW/'cams' if PROOF else ROOT/'work'/'proofs'
MOV=REVIEW/'fx' if PROOF else ROOT/'work'/'fx'
target=(TMP/'draft.pdf')if PROOF else (OUT/'九龙湖校区图册.pdf')
FONT=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
for nick,file in [('title','STZHONGS.TTF'),('normal','Deng.ttf'),('bold','Dengb.ttf'),('serif','STSONG.TTF'),('en','segoeui.ttf'),('num','segoeuib.ttf')]:
 fontlib.registerFont(TTFont(nick,str(FONT/file)))
W,H=1040,676
D=canvas.Canvas(str(target),pagesize=(W,H),pageCompression=1,initialFontName='normal')
D.setTitle('九龙湖校区 | 外景建模与三维漫游 · 精细版');D.setSubject(CREDIT);D.setAuthor('九龙湖校区建模学习项目')
DG='113b39';DK='092f33';text='1b3536';muted='506b66';paper='f5f4ec';green='206a5c';light='dbe7dd';orange='aa532e';gold='ecc17b';white='ffffff';rule='c6d4cd'
def cc(c):return HexColor('#'+c)
def box(x,y,w,h,col,alpha=1):
 D.saveState();D.setFillColor(cc(col));D.setFillAlpha(alpha);D.rect(x,H-y-h,w,h,fill=1,stroke=0);D.restoreState()
def tx(s,x,y,size,face='normal',col=text,align='l',limit=None):
 w=fontlib.stringWidth(s,face,size)
 if limit and w>limit+.01:raise ValueError((s,x,w,limit))
 if align=='r':x-=w
 if align=='c':x-=w*.5
 assert x>-.15 and x+w<W+.15 and y+size<H+1,(x,y,s,w)
 D.setFillColor(cc(col));D.setFont(face,size);D.drawString(x,H-y-size*.855,s)
 return w
def lines(seq,x,y,sz=15,lead=25,face='normal',col=text,limit=None):
 for j,line in enumerate(seq):tx(line,x,y+lead*j,sz,face,col,limit=limit)
def ln(x,y,u,v,c=rule,w=.85):
 D.setStrokeColor(cc(c));D.setLineWidth(w);D.line(x,H-y,u,H-v)
def image(i,x,y,w,h,mode='cover',a=.5,b=.5):
 f=(IM/((str(i).zfill(2))+('.png'if PROOF else '.jpg')))if isinstance(i,int)else Path(i)
 if not f.exists():raise FileNotFoundError(f)
 im=ImageReader(str(f));u,v=im.getSize()
 k=(min if mode=='contain' else max)(w/u,h/v);ww=k*u;hh=k*v
 D.saveState();cl=D.beginPath();cl.rect(x,H-y-h,w,h);D.clipPath(cl,stroke=0)
 D.drawImage(str(f),x+(w-ww)*a,H-y-(h-hh)*b-hh,ww,hh,mask=None);D.restoreState()
def link(url,x,y,w,h):D.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def circle(x,y,r,col,stroke=white,thick=1.1):
 D.setFillColor(cc(col));D.setStrokeColor(cc(stroke));D.setLineWidth(thick);D.circle(x,H-y,r,fill=1,stroke=1)
def numbered(x,y,t):
 circle(x,y,10.2,DK);tx(str(t).zfill(2),x,y-5.65,10.3,'num',white,'c')
def tab(x,y,i):
 box(x,y,32,24,DK,.93);tx(str(i).zfill(2),x+16,y+5,11,'num',gold,'c')
def page(k,en,name,sub,dark=False):
 D.bookmarkPage('pg'+str(k));D.addOutlineEntry(name,'pg'+str(k))
 ink=white if dark else DG
 box(0,0,W,H,DK if dark else paper)
 tx('JIULONGHU   /   '+en,40,26,11.1,'num',gold if dark else green)
 tx('东南大学   ·   九龙湖校区',W-40,24,13,'bold',ink,'r')
 tx(name,40,50,30,'title',ink)
 tx(sub,W-40,64,14,'normal',light if dark else muted,'r',620)
 ln(40,96,1000,96,'41706a'if dark else rule)
def end(k,dark=False):
 color=light if dark else muted;ln(40,631,1000,631,'406664' if dark else rule)
 tx('校园外景建模研究',40,644,11.8,'bold',color)
 tx('地图与轮廓',184,644,11.2,'normal',color)
 tx('© OpenStreetMap contributors   /   ODbL 1.0',250,644,10.44,'en',color)
 link('https://www.openstreetmap.org/copyright',180,641,320,20)
 tx('建筑构件改编自',504,644,11.2,'normal',color)
 tx('© dongbaiwei   /   CC BY 4.0',596,644,10.44,'en',color)
 link(MODEL,500,641,180,20);link(CC,680,641,70,20)
 tx('Poly Haven   /   CC0',790,644,10.44,'en',color)
 link('https://polyhaven.com/',786,641,120,20)
 tx(str(k).zfill(2)+'   /   14',1000,642,12,'num',gold if dark else green,'r')
 D.showPage()
def caption(num,name,body,x,y,w):
 tx(str(num).zfill(2),x,y+2,12.4,'num',orange)
 tx(name,x+29,y,16.4,'bold',DG,limit=w-30)
 tx(body,x,y+26,13.2,'normal',muted,limit=w)
def titlepage():
 D.bookmarkPage('pg1');D.addOutlineEntry('九龙湖校区','pg1')
 image(3,0,0,W,H)
 box(0,0,W,181,'edf4ef',.49)
 tx('东 南 大 学     /     南 京 · 江 宁',46,30,15,'bold',DG)
 tx('九龙湖校区',42,59,59,'title',DK)
 tx('校园外景建模与三维漫游   ·   精细版 2.1',48,136,20,'normal',DG)
 tx('JIULONGHU',985,47,25,'num',DG,'r')
 tx('CAMPUS    /    NANJING',985,87,13.4,'en',DG,'r')
 ln(842,122,985,122,green,1.75)
 box(0,610,1040,66,DK,.92)
 tx('BLENDER    /    4.5 LTS',44,632,14,'num',gold)
 tx('独立学习项目   ·   外景示意模型',271,631,15,'normal',white)
 tx('改编建筑构件',594,622,11.7,'normal',light)
 tx('© dongbaiwei    /    SEU-Jiulonghu    /    CC BY 4.0',686,621,11.2,'en',light)
 link(MODEL,585,618,275,18);link(CC,861,618,92,18)
 tx('地图与轮廓',594,645,11.7,'normal',light)
 tx('© OpenStreetMap contributors   /   ODbL 1.0',686,644,11.3,'en',light)
 link('https://www.openstreetmap.org/copyright',585,642,391,22)
 D.showPage()
def overview():
 page(2,'MODEL','全景与建模范围','从校园中轴向两侧展开，水系连接教学与生活组团。')
 image(1,40,118,697,465)
 tx('01    校区全景',40,595,14.4,'bold',DG)
 tx('西南向斜俯视',737,594,13.2,'normal',muted,'r')
 tx('约',762,128,16,'bold',green);tx('2.46',790,112,47,'num',DG);tx('km²',909,130,19,'en',DG)
 lines(['开放地图边界围合的平面面积。','图书馆附近为模型局部原点。'],762,178,14.6,23,col=muted)
 ln(762,240,997,240)
 tx('201',760,254,40,'num',DG);tx('个建筑及连廊轮廓',851,271,16,'bold',DG)
 for j,(a,b,t) in enumerate([(15,'改造已有建筑构件',green),(13,'地标单独塑形','518d87'),(110,'按照片归纳立面','ba8f4c'),(63,'按轮廓生成体量','79918b')]):
  y=313+31*j;box(763,y+3,10,10,t);tx(str(a),789,y-2,16,'num',DG);tx(b,838,y,14.7,'normal',text)
 lines(['同一栋楼可能由多段轮廓组成，','一个轮廓也可能覆盖整片组团。'],762,441,14.4,22,col=muted)
 ln(762,507,999,507)
 tx('8,014',763,520,27,'num',DG);tx('棵树木实例',857,528,15,'bold',DG)
 lines(['其中 123 棵采用精细枝叶网格。','树位、树高和物种分布均为设计。'],762,564,13.7,21,col=muted)
 end(2)
def planpage():
 page(3,'INDEX','校区地标索引','深色圆点对应右侧目录。列表末列为工程机位。')
 x,y=40,117;w=727;h=w*2/3
 image(13,x,y,w,h)
 # Match the saved orthographic camera to the local metric XY frame.
 def pos(a,b):return (x+w*.5+(a-173)*w/2390,y+h*.5-(b+92)*w/2390)
 pts=[(0,0,'李文正图书馆','04'),(-6,-259,'扇形大草坪','05'),(-222,13,'九曲桥','06'),(-355,-63,'纪忠楼','22'),(-1,308,'至善亭','10'),(-244,315,'人文社科综合楼','11'),(367,-18,'公共教学区','14'),(643,40,'焦廷标馆','08'),(700,-134,'九龙湖体育馆','07'),(811,4,'游泳馆','09'),(657,520,'兰园宿舍','25'),(1015,-133,'东大门','24')]
 for j,(a,b,name,camera) in enumerate(pts,1):
  u,v=pos(a,b);numbered(u,v,j)
  yy=127+(j-1)*39.2;numbered(792,yy+7.8,j)
  tx(name,812,yy,14.9,'bold',DG,limit=146)
  tx(camera,994,yy+1,13,'num',orange,'r')
  if j!=12:ln(810,yy+28,996,yy+28)
 # True north is 3.66 degrees clockwise from local up.
 angle=radians(3.66);tx('N',68,142,12,'num',DK,'c')
 ln(66,193,66+sin(angle)*35,193-cos(angle)*35,DK,1.65)
 ln(68,158,63,169,DK,1.3);ln(68,158,72,169,DK,1.3)
 s=500*w/2390;box(56,574,s,4,DK);box(56+s/2,574,s/2,4,white)
 tx('0',56,580,10.5,'num',DK);tx('500 m',56+s,580,10.5,'num',DK,'r')
 tx('13    校区总平面',40,606,13,'bold',DG)
 tx('公开地图投影与艺术重建，供模型定位使用。',768,606,12.4,'normal',muted,'r')
 end(3)
def spread(k,en,t,sub,large,two):
 page(k,en,t,sub)
 image(large[0],40,116,617,421)
 caption(*large,40,551,617)
 for i,(num,name,desc)in enumerate(two):
  y=116+i*256
  image(num,679,y,321,177)
  tx(str(num).zfill(2)+'    '+name,679,y+186,14.4,'bold',DG)
  tx(desc,679,y+210,12.7,'normal',muted,limit=321)
 end(k)
def grid(k,en,t,sub,items):
 page(k,en,t,sub)
 notes={6:['桥面跟随地图中的','转折，岸线与水面','分层处理。'],10:['把八角形藻井与','入口的石材包边','分开塑形。'],
  11:['主楼 18 层，屋面','高度逐级降低。'],8:['圆形报告厅与剧场','由门厅连接。'],
  14:['模型保留楼栋之间','的庭院和连接体。'],18:['按不同学院的建筑','照片调整玻璃色带','与窗间距。'],
  25:['地图对应一个轮廓，','楼群内部布局经过','简化。'],12:['长条宿舍楼沿运动','场西侧排布。'],
  31:['校准两侧门楼和','门房间距，补全','玻璃分格与檐口。'],
  32:['分开处理塔楼立面','的竖向构件和裙楼','下方的砖红色基座。'],
  34:['从台阶向上看，','可以看见顶棚下的','两道采光缝。'],
  33:['由内到外分层布置','辐射纹样、石梁与','八角形边框。'],
  37:['根据公开站点位置','添加候车棚、站名','和木质座椅。'],
  38:['公园边界取自地图，','内部花坛与步道按','景观效果布置。'],
  39:['台面、栏杆与长椅','是对临水休憩空间','的示意。'],
  51:['根据食堂外观照片','调整入口格栅、','题字和门窗分格。'],
  52:['用米色横梁衬托','红色题字，补上','门前的绿化花台。'],
  53:['深灰色檐下设有','成排玻璃门，檐口','标有中英文名称。'],
  49:['对齐两段楼体，','在南侧门厅加入','玻璃与竖向题字。'],
  44:['近景使用枝叶网格，','远景树冠保留季节','色彩和林带层次。']}
 for j,(num,name,desc)in enumerate(items):
  x=40+(j%2)*490;y=122+(j//2)*252
  image(num,x,y,312,208)
  tx(str(num).zfill(2),x+327,y+7,20,'num',orange)
  tx(name,x+327,y+44,16.3,'bold',DG,limit=146)
  tx(desc,x+327,y+78,12.1,'bold',green,limit=145)
  ln(x+327,y+105,x+463,y+105)
  lines(notes[num],x+327,y+123,13.3,22,col=muted,limit=141)
 end(k)

def differences():
 page(12,'COMPARISON','旧版与精细版','固定机位和镜头参数，对照两版的外形与布置。离线对照页可拖动查看 27 组画面。')
 for j,(num,title,sub) in enumerate([(4,'图书馆门廊',['修正檐口、柱距','和入口的比例。','两侧增加花池，','台阶贯通立面。']),(37,'教八站',['从地图里找到','站点，再放入','候车亭和座椅，','替换行道树。'])]):
  y=116+251*j
  image(ROOT/'assets'/'before'/('%02d.jpg'%num),40,y,359,237)
  image(num,408,y,359,237)
  for x,word in [(51,'旧版'),(419,'精细版')]:
   box(x,y+11,59,23,DK,.92);tx(word,x+29.5,y+15,12.6,'bold',white,'c')
  x=792
  tx('CAM   /   %02d'%num,x,y+12,12.5,'num',orange)
  tx(title,x,y+45,22,'title',DG)
  ln(x,y+87,997,y+87);lines(sub,x,y+107,15.8,27,col=muted)
 end(12)
def playback():
 page(13,'INTERACTION','打开与漫游','主场景负责建筑展示，另外两个场景引用同一套校园模型。'+('下图为离线漫游的实际画面。' if SNAPSHOT else ''),True)
 items=[('05-snow','雪景漫游'),('10-tour','自动飞览'),('07-burst','水晶特效')] if SNAPSHOT else [('0001','悬浮'),('0049','散开'),('0144','复原')]
 for j,(n,word) in enumerate(items):
  x=40+j*324
  frame=(REVIEW/'browser' if SNAPSHOT else MOV)/(n+'.png')
  if not PROOF:
   dest=TMP/('frame-'+n+'.jpg')
   subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(frame),'-vf','scale=1056:594:force_original_aspect_ratio=increase:flags=lanczos,crop=1056:594','-pix_fmt','yuvj444p','-q:v','2',str(dest)],check=True)
   frame=dest
  image(frame,x,119,312,175.5)
  tx(('0'+str(j+1)) if SNAPSHOT else n,x,306,12,'num',gold);tx(word,x+49,303,15,'bold',white)
 ln(40,342,1000,342,'386661')
 rows=[('01','静态校园','在 Blender 中打开主工程。','方向键逐帧切换 54 个机位。','按 F12 渲染当前机位。'),
 ('02','飞越九龙湖','切换到第二个场景后按空格。','十四组镜头沿时间轴自动切换。','网页中按 T 可预览飞行路线。'),
 ('03','水晶爆破','第三个场景展示六秒循环动画。','48 块晶片散开后重新合拢。','建筑保持原样。')]
 for i,(num,name,*rest)in enumerate(rows):
  x=40+i*324
  tx(num,x,365,19,'num',gold);tx(name,x+44,361,20,'title',white)
  lines(rest,x,404,15.2,26,'normal',light)
 box(40,512,960,89,'174a49')
 tx('离线网页',57,527,15.8,'bold',gold)
 tx('双击“九龙湖漫游.html”，在浏览器里打开校园。用鼠标拖动和滚轮观察沙盘。',171,527,14.6,'normal',white)
 tx('M   地点与检索      V   步行      WASD   移动      T   飞览      E   水晶动画      H   隐藏界面      R   全景',171,561,14.1,'normal',light)
 end(13,True)
def sourcing():
 page(14,'PROCESS','模型怎样建成','流程与来源可追溯。下方带下划线的文字可点击。')
 items=[
 ('01','轮廓底图',['读取 OpenStreetMap 的学校边界、建筑和道路，','将经纬度换算为局部米制坐标，沿校园中轴旋转。']),
 ('02','构件校准',['从 dongbaiwei 的开源工程中提取建筑构件，','对照校方照片校准尺度与朝向，重做材质和局部造型。']),
 ('03','材质与配景',['使用 Poly Haven 的材质、植物和座椅，','调整纹理坐标与细节层次，在相同网格之间共享数据。']),
 ('04','重新打开验证',['复核 201 个轮廓编号、46 张内嵌图像与 54 个机位。','在两个屏幕尺寸下断网测试网页，检查水晶复原。'])]
 for j,(a,b,rest)in enumerate(items):
  x=40+(j%2)*493;y=122+j//2*116
  tx(a,x,y+1,16,'num',orange);tx(b,x+41,y-3,18.2,'bold',DG)
  lines(rest,x,y+32,14.3,23,col=muted,limit=466)
 box(40,353,960,80,'e2e9dd')
 tx('使用范围',54,371,16,'bold',DG)
 lines(['本模型用于外景展示和建模学习。大部分楼高、立面细节、树位及地形经过估算或简化。','校方公布的人文社科综合楼高度为 87 米，主楼 18 层。钟山书院按院落式设计作示意。'],168,365,14.2,26,col=text)
 tx('公开资料与方法参考',40,457,17.6,'bold',DG)
 refs=[
 ('东南大学基本建设处','九龙湖校区规划总平面图','https://jbjsc.seu.edu.cn/2025/0630/c44712a534647/page.htm'),
 ('东南大学基本建设处','已竣工项目与建筑照片','https://jbjsc.seu.edu.cn/18724/list.htm'),
 ('建筑构件改编','© dongbaiwei / SEU-Jiulonghu v1.0.0',MODEL),
 ('构件授权','署名 4.0 国际许可协议',CC),
 ('材质与配景','Poly Haven / CC0','https://polyhaven.com/license'),
 ('基础地图','OpenStreetMap contributors / ODbL 1.0','https://www.openstreetmap.org/copyright')]
 for j,(a,b,url)in enumerate(refs):
  x=40+j//3*493;y=499+(j%3)*37
  tx(a,x,y,13.8,'normal',muted)
  w=tx(b,x+160,y,13.55,'bold',green,limit=302)
  ln(x+160,y+17,x+160+w,y+17,green,.7);link(url,x+160,y-2,w,21)
 end(14)
titlepage();overview();planpage()
spread(4,'LIBRARY','李文正图书馆','柱廊、金字门额和两座内院构成中轴的视觉中心。',
 (4,'正门与大台阶','从广场望向入口。中文门额已转为可编辑的几何网格。'),
 [(17,'天井与屋顶','俯视能看清两座中庭和两侧的低层翼楼。'),(5,'前广场与草坪','月牙湾沿草坪北侧向东西两端延伸。')])
grid(5,'LANDMARKS','从九曲桥到至善亭','四个校园地标，分别从湖面、广场与道路观察。',[
 (6,'九曲桥与纪忠楼','连续折线桥面穿过湖面'),(10,'至善亭','四向尖拱与 1902 纪年'),
 (11,'人文社科综合楼','主塔与阶梯式退台'),(8,'焦廷标馆','朱红铭牌墙与折面金属壳')])
spread(6,'SPORTS','东侧体育组团','体育馆的环形金属幕墙和游泳馆的交叉拱顶形成两种不同的轮廓。',
 (16,'体育馆与游泳馆','主馆周围分布四座副馆，北侧是连续红色拱顶的游泳馆。'),
 [(7,'体育馆入口','宽台阶连接广场与二层环廊。'),(9,'泳馆屋盖','一个大拱与七个小拱相交，白色收边沿交线铺设。')])
grid(7,'CAMPUS LIFE','教学楼与生活区','平面沿用地图轮廓，窗列、屋顶和设备采用重复构件。',[
 (14,'公共教学区','坡屋顶与楼梯塔'),(18,'教研楼组团','玻璃幕墙与竖向格栅'),
 (25,'兰园宿舍','组团内楼栋依据照片拆分'),(12,'桃园片区','低层连廊串联宿舍')])
grid(8,'ARCHITECTURE','门楼、幕墙与藻井','从已有模型提取建筑构件，重新校准和组装，再按近景需要补充细节。',[
 (31,'南大门','校名石与双塔'),(32,'生医科研综合楼','玻璃幕墙与裙房'),
 (34,'图书馆入口','题匾与雨棚'),(33,'至善亭内部','仰观藻井')])
grid(9,'STREETSCAPE','日常经过的地方','补上站台、座椅和花坛，从步行高度观察校园。',[
 (37,'教八站','两江东路旁的候车亭'),(38,'宿迁玫瑰园','环形步道与花坛'),
 (39,'中心湖','木质观景平台'),(44,'中央大道','近景行道树')])
spread(10,'CENTRAL AVENUE','中轴花园与两侧院楼','沿中央大道望向图书馆。参考校友总会的航拍照片，重做中轴的铺地与花园。',
 (46,'中央大道花园','环形拼花居中，步道两侧的花坛与树阵排列在中轴线上。'),
 [(47,'金智楼','塔楼、坡檐和深浅不同的开启窗。'),(48,'计算机楼','调整入口塔身、门厅与屋顶的比例。')])
grid(11,'FOOD AND STUDY','从食堂到教学楼','同样的步行视角，沿着雨棚、门窗与招牌辨认三座食堂。',[
 (51,'梅园食堂','格栅与白色题字'),(52,'橘园食堂','沿街柱廊与红字'),
 (53,'桃园食堂','中英文双语横檐'),(49,'田家炳楼','楼名与南侧门厅')])
differences();playback();sourcing()
D.save()
pdf=PdfReader(str(target));assert len(pdf.pages)==14
full='\n'.join(p.extract_text()for p in pdf.pages)
assert all(x in full for x in ['校区地标索引','人文社科综合楼','图书馆','水晶爆破','模型怎样建成','宿迁玫瑰园','中轴花园','梅园食堂','田家炳楼','8,014','dongbaiwei','54 个机位'])
print('pages',len(pdf.pages),'text',len(full),'size',target.stat().st_size)
if not PROOF:shutil.copyfile(target,BUILD/target.name)
