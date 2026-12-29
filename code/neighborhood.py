"""Adapted campus dining halls and the academic court on the main axis."""
from adapt import *
from cluster import district
archive=np.load(ROOT/'assets'/'facades.npz',allow_pickle=False)
facades=json.loads((ROOT/'assets'/'facades.json').read_text('utf8'))
facade_mats={
 'Base':'concrete','Blue':'slate','Cream':'stone','Glass':'blue','Ivory':'snow','Pale':'light','Solar':'solar','Stone':'concrete2','Zinc':'silver',
 '中性灰填充':'concrete','光伏蓝':'solar','冷灰石材':'stone','古铜':'brass','底层深石':'concrete2','水泥灰线脚':'light','深灰框架':'frame','深蓝幕墙':'night',
 '灰色窗间墙':'concrete','灰蓝玻璃':'steelglass','焦廷标馆红':'red','白色铝板':'light','石板灰坡顶':'slate','纪忠楼浅灰外墙':'limestone','象牙白石材':'snow',
 '银铝竖框':'al','青灰瓦':'slate'}
def district_blocks(root):
 for idx,(key,n) in district.items():
  b=catalog[idx];x,y=b['xy'];c=group_for(b,root)
  v,i,l,m=[archive[key+'_'+s]for s in 'vilm']
  ids=[facade_mats[s.split(' · ')[-1]]for s in facades[key]['mats']]
  if key in ('taoyuan','juyuan','meiyuan'):
   # Identify the isolated raised fascia lettering by the source material slot and its bounds.
   mat={'taoyuan':'白色铝板','juyuan':'焦廷标馆红','meiyuan':'底层深石'}[key]
   slot=next(j for j,t in enumerate(facades[key]['mats'])if t.endswith(mat))
   which=np.unique(i[np.repeat(m==slot,l)])
   if key=='taoyuan':
    which=which[(v[which,1]<97.2)&(v[which,2]>4.22)]
    assert len(which)==1412
    # Never transform just one side of an extruded glyph.
    touched=np.add.reduceat(np.isin(i,which).astype('i'),(np.cumsum(l)-l).astype('i'))
    assert ((touched==0)|(touched==l)).all()
    v[which,0]=612.44+(v[which,0]-614.461)*.703;v[which,2]=5.45+(v[which,2]-5.19)*.565
    v[which,1]-=.047
   if key=='meiyuan':
    ids[slot]='light';v[which,1]-=.157;v[which,2]=4.287+(v[which,2]-4.275)*.798
   if key=='juyuan':
    v[which,0]=-593.33+(v[which,0]+593.33)*.82;v[which,2]=5.38+(v[which,2]-5.16)*.761
  obj=assembled('01 / '+facades[key]['name'],c,v,i,l,m,ids,(x,y,0),info(b))
  obj['构件编号']=key
  improve(c,b,key,v,i,l,m,ids)
# Footprint heights and the original fascia/curtain wall spacing come from the adapted mesh.
# Add actual mullion returns, recessed top lights, bottom hardware and split panes at scene scale.
def improve(c,b,key,v,i,l,m,ids):
 x,y=b['xy'];M=Mesh('02 / 窗框、勾缝与开启扇',c,(x,y,0))
 start=(np.cumsum(l)-l).astype('i')
 service=b['kind']=='dining'
 shade='silver' if service else 'frame'
 facecount=0
 for j in np.flatnonzero((l==4)&np.isin(m,[k for k,t in enumerate(ids)if t in ('night','blue','steelglass')])):
  f=v[i[start[j]:start[j]+4]].astype('d');zmin=f[:,2].min();zmax=f[:,2].max()
  tall=zmax-zmin
  if tall<1.135:continue
  norm=np.cross(f[1]-f[0],f[2]-f[0]);size=np.linalg.norm(norm)
  if size<1.73:continue
  norm/=size
  if abs(norm[2])>.02:continue
  nx,ny=norm[:2]
  tx,ty=-ny,nx
  span=np.ptp(f[:,:2]@np.array([tx,ty]))
  if span<1.24:continue
  u,v1,z=f.mean(0);u-=x;v1-=y
  if service and np.dot((u,v1),(nx,ny))<0:continue
  facecount+=1
  angle=atan2(ty,tx)
  def strip(horizontal,drift,high,w,d,h,swatch):
   M.box(u+tx*horizontal+nx*drift,v1+ty*horizontal+ny*drift,high,w,d,h,swatch,angle)
  # Slim blades project beyond the donor's painted windows. Structural piers remain in front.
  count=max(1,round(span/(1.46 if tall>5 else 1.23 if service else 1.115)))
  fw=span/count
  if tall<4.42:
   strip(0,.058,zmin-.023,span+.089,.187,.096,'concrete'if service else 'light')
   strip(0,.073,zmax-.044,span+.04,.144,.095,shade)
   strip(0,.065,zmin+tall*.71,span+.025,.116,.058,shade)
   for k in range(count+1):
    pivot=k*fw-span/2
    deep=k%4==0 or k in (0,count)
    strip(pivot,.068,z,.085 if deep else .054,.163 if deep else .105,tall+.042,shade)
    if k<count:
     sel=(k*13+3*int(j)+b['id'])%19
     if sel<9:
      swatch=('blue'if sel<6 else 'steelglass')if not service else ('steelglass' if sel<3 else 'night')
      strip(pivot+fw*.5,.014,z,fw-.062,.018,tall-.095,swatch)
     if sel in (1,4,8)and not service:
      strip(pivot+fw*.5,.027,zmax-tall*.16,fw-.073,.013,.19*tall,'blind')
   if service:strip(0,.12,zmax+.102,span+.057,.21,.153,'silver')
  else:
   for level in np.arange(zmin+.16,zmax,1.893):
    strip(0,.068,level,span,.115,.082,'al')
   for k in range(count+1):
    strip(k*fw-span/2,.076,z,.075,.142,tall,'frame'if k%2 else 'al')
 M.finish(props={'窗带面数':facecount,'依据':'按改编网格的玻璃外法向与跨度自动细分竖梃和开启扇'})
 if key not in portals:return
 cx,cy,w,height,stair=portals[key]
 F=Mesh('03 / 前室、雨棚灯与石阶',c,(cx,cy,0))
 # Set the new entrance just forward of the existing wall; avoid an unrealistic gap under the doors.
 F.box(0,.192,(stair+height)*.5,w,.44,height-stair,'frame')
 F.box(0,.375,stair-.08,w+1.7,2.03,.18,'tile2')
 for k in range(6):
  unit=w/6
  a=-w/2+unit*(k+.5);hi=height-stair
  F.box(a,-.054,stair+hi*.5,unit-.061,.054,hi-.129,['blue','night','steelglass','blue','night','steelglass'][k])
  for z in [stair+.085,height-.076,height-.494]:F.box(a,-.123,z,unit,.101,.082,'al')
  F.box(a,-.103,stair+.879,unit-.075,.043,.059,'silver')
  if k in [1,2,3,4]:
   d=(.5*unit-.166)*(1 if k%2 else -1);xpos=a+d
   F.cyl(xpos,-.238,stair+.727,.024,1.09,'brass',8)
   for z in [stair+.781,stair+1.765]:F.rod((xpos,-.088,z),(xpos,-.245,z),.019,'bronze',6)
 for k in range(7):
  F.box(-w/2+k*w/6,-.118,stair+hi*.5,.064,.104,hi,'silver')
 for side in (-1,1):
  F.box(side*(w/2+.13),-.054,stair+hi*.5,.223,.415,hi,'limestone')
 for j in range(3):
  z=stair-j*(stair-.16)/3
  F.box(0,-.484-j*.41,.5*z,w+1.36,.512,z,'tile2')
  F.box(0,-.75-j*.41,z-.018,w+1.38,.18,.063,'stone')
 for j in range(9):F.box(-w*.51+j*w*.1275,-.595,height+.08,w*.099,.119,.091,'lamp')
 F.box(0,-.773,height+.25,w+1.62,2.45,.302,'frame')
 F.box(0,-1.99,height+.27,w+1.7,.089,.11,'al')
 if key in ('soft','e2'):
  F.box(0,-2.524,height+.452,w*.84,.113,.796,'frame')
  F.box(0,-2.412,height+.799,w*.88,.41,.096,'light')
  label(c,'门厅 / '+b['name'],b['name'],cx,cy-2.603,height+.45,min(4.06,.524*len(b['name'])),.427,'gilded',calligraphy=True,depth=.043)
 if key=='meiyuan':
  F.box(0,-1.931,4.294,20.85,.115,1.29,'concrete')
  for j in range(173):F.box(-10.33+j*.12,-2.024,4.317,.043,.099,1.26,'al')
  for j in (-1,1):
   for k in range(3):
    F.box(5.97*j,-.937,3.412+.068*k,3.734,.992,.053,'silver')
 if key=='taoyuan':
  label(c,'门楣 / 英文名','SOUTHEAST UNIVERSITY',cx+4.091,cy-4.233,5.106,5.022,.282,'light',depth=.054)
  F.box(0,-4.06,4.227,20.6,.407,.093,'silver')
 if key in ('meiyuan','taoyuan','juyuan'):
  for side in [-1,1]:
   a=(w*.5+1.815)*side
   F.box(a,-1.433,.387,1.94,1.286,.506,'concrete2')
   F.box(a,-1.433,.654,1.982,1.332,.084,'stone')
   F.box(a,-1.433,.743,1.803,1.135,.102,'hedge')
 # Connect the door apron to the nearest walk and distinguish the threshold with a dark strip.
 depth={'juyuan':13.92,'meiyuan':14.1,'taoyuan':7.31,'soft':11.73,'e2':10.87,'cse':6.5,'jinzhi':6.4,'tian':9.34}[key]
 steps=w+3.1 if service else w+1.623
 F.box(0,-depth/2-.23,.123,steps,depth,.092,'tile2')
 for side in (-1,1):F.box(side*(steps*.5-.255),-depth/2-.27,.172,.162,depth-.18,.009,'concrete2')
 if service:
  front={'meiyuan':2.27,'taoyuan':4.3,'juyuan':6.97}[key]
  F.box(0,-front*.5-1.93,.09,steps+20.35,front+3.07,.13,'tile')
 F.finish()
portals={
 'meiyuan':(635.03,-469.46,7.41,3.329,.517),
 'taoyuan':(614.48,100.57,8.22,3.697,.521),
 'juyuan':(-593.34,-514.12,9.81,3.566,.55),
 'jinzhi':(75.1,-448.29,6.45,3.617,.544),
 'cse':(-76.21,-447.28,6.45,3.617,.544),
 'tian':(329,-512.43,5.986,3.761,.64),
 'soft':(-100.04,-477.76,5.56,3.384,.503),
 'e2':(99.02,-481.98,5.68,3.384,.503)
}
def axis(root):
 # The Alumni Association's aerial view shows a circular mosaic between the two central lanes.
 # Centre and radii come from the OSM path loop. Exact tessellation and planting are interpretive.
 X,Y=-4.258,-497.55
 M=Mesh('01 / 中央大道 · 圆形广场与石材拼纹',root,(X,Y,0))
 M.cyl(0,0,.051,12.8,.099,'tile2',112)
 M.ring(0,0,.155,12.16,.161,'concrete2',128)
 M.ring(0,0,.155,11.88,.073,'bronze',128)
 for i,r in enumerate([11.1,8.41,5.96,3.06]):
  for j in range(40):
   if j%10 in (0,9)and i!=3:continue
   t=tau*(j+.031)/40
   M.ring(0,0,.158,r,1.161 if i<3 else .41,'concrete2' if j%2 else 'warm',5,t,.938*tau/40)
  for sign in (-1,1):
   M.ring(0,0,.16,r+sign*(.7 if i!=3 else .38),.074,'bronze',96)
 for j in range(16):
  a=tau*j/16;lo=1.07;hi=2.74 if j%2==0 else 2.01
  M.patch([(r*cos(u),r*sin(u),.174)for u,r in [(a,hi),(a+pi/16,lo),(a,.39)]],'warm')
  M.patch([(r*cos(u),r*sin(u),.174)for u,r in [(a,hi),(a,.39),(a-pi/16,lo)]],'concrete2')
 M.cyl(0,0,.16,.395,.019,'brass',32)
 M.finish(props={'参考':'https://seuaa.seu.edu.cn/2023/1228/c51495a477424/page.psp','说明':'位置与形式据公开航拍和圆形步道，分缝、中心铺纹和色带为设计'})
 N=Mesh('02 / 中心花园 · 绿篱与镜像花境',root,(X,Y,0))
 # Paths, grass intervals and tree positions were cross-checked in the metric XY plane.
 red='smokeleaf'
 breaks=[-409.3,-433.54,-454.09,-475.57,-498.47,-520.4,-541.63,-562.05,-580.07]
 for side in (-1,1):
  for j,(top,bottom)in enumerate(zip(breaks,breaks[1:])):
   w=top-bottom-4.09;middle=(top+bottom)/2-Y
   pos=side*(13.51 if j not in (3,4)else 16.28)
   N.box(pos,middle,.158,5.42,w,.134,'concrete')
   N.box(pos,middle,.31,5.19,w-.26,.327,'hedge')
   N.box(pos+.345*side,middle,.46,3.68,w-.54,.347,red)
   for sign in (-1,1):
    N.box(pos,middle+sign*(w*.5-.33),.394,5.04,.45,.306,'hedge')
    N.box(pos+sign*side*2.49,middle,.45,.33,w-.43,.26,'hedge')
   for k in range(10):
    u=pos+side*(.77+1.078*cos(k*.58))
    N.box(u,middle-w*.5+1.24+(w-2.44)*k/9,.64,.9,1.62,.165,'russet' if (j+k)%3 else red,.056*sin(k))
   if j in (1,2,5,6):
    px=side*7.66
    N.box(px,middle,.167,2.945,9.25,.156,'tile2')
    N.box(px+side*1.01,middle,.312,.757,8.87,.383,'stone')
    N.box(px+side*1.01,middle,.519,.597,8.56,.327,'hedge')
    for z in (-2.1,2.1):
     N.box(px+.16*side,middle+z,.442,.688,3.14,.607,'concrete2')
     for k in range(4):N.box(px+side*(-.102+k*.164),middle+z,.772,.143,3.24,.077,'cedar')
   if j in (3,4):
    for k in range(13):
     t=(.194+k*.087)*(1 if j==3 else -1)
     u=side*13.94*cos(t);v=13.94*sin(t)
     N.box(u,v,.28,1.79,1.413,.402,'hedge',t*side)
     N.box(u,v,.568,1.32,1.328,.193,red,t*side)
 for sy in [-1,1]:
  for a in [-1,1]:
   N.box(a*4.11,sy*47.11,.16,3.91,70.1,.021,'tile')
   for v in [2.27,5.987]:N.box(a*v,sy*47.11,.177,.082,69.16,.009,'concrete2')
   for j in range(7):N.box(a*4.11,sy*(14+j*10.4),.18,3.93,.118,.008,'concrete2')
  N.box(0,sy*47.7,.111,4.4,70.31,.15,'lawn')
  for j in (15,36.8,57.6,78.8):
   N.box(0,sy*j,.209,4.57,2.152,.052,'tile2')
 for y in breaks[1:8]:
  for s in [-1,1]:
   a=13 if y==breaks[4]else 2.035
   l=30.12-a
   N.box(s*(a+l/2),y-Y,.191,l,2.67,.042,'path')
 # Preserve the existing circular walking line and the two lanes across the centre.
 N.finish(props={'说明':'参考总图中轴与航照配置绿篱和石凳，物种、种植与间隔为示意'})
