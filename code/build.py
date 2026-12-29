"""Build the editable three-scene Blender project without any external add-ons."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from body import *
from arbor import trees
from film import animate
from crystal import exhibit
from collections import Counter

def controllers():
 for c in list(bpy.data.collections):
  if '轮廓来源' not in c:continue
  b=catalog[int(c['轮廓来源'].split()[-1])]
  objects=[o for o in c.objects if not o.parent]
  p=Vector((*b['xy'],0))
  ctrl=anchor('◇ '+b['name']+' · 整组移动',p,c);ctrl.empty_display_size=3.8
  ctrl['用途']='移动这个空物体可将建筑和题字一起移动。'
  for o in objects:
   if o.type=='MESH' and o.data.users==1 and o.location.length<.001 and p.length>10:
    o.data.transform(Matrix.Translation(-p))
    o.location=p
   o.parent=ctrl;o.location-=p
def desktop(s):
 for screen in bpy.data.screens:
  for area in screen.areas:
   for sp in area.spaces:
    if sp.type=='VIEW_3D':
     sp.clip_start=.15;sp.clip_end=15000;sp.lens=49;sp.shading.type='SOLID'
     sp.shading.light='STUDIO';sp.shading.color_type='MATERIAL'
     sp.shading.show_shadows=True;sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
     sp.shading.curvature_ridge_factor=.6;sp.shading.curvature_valley_factor=1.25
     sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.109,.141,.149)
     sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False
     sp.overlay.show_floor=False;sp.overlay.show_cursor=False;sp.overlay.show_extras=False
     sp.overlay.show_relationship_lines=False;sp.overlay.show_text=False
     sp.region_3d.view_location=(169,-78,2)
     sp.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
     sp.region_3d.view_distance=1840
     sp.region_3d.view_perspective='CAMERA'
     sp.region_3d.view_camera_zoom=10
    if sp.type=='TEXT_EDITOR':sp.text=bpy.data.texts.get('请先阅读 · 九龙湖')
 for o in s.objects:
  if o.get('skip_glb'):o.hide_set(True)
def annotate(s,f,fx):
 s.name='01 · 九龙湖校区 / Campus'
 s.render.filepath='//output/stills/';s.frame_start=1;s.frame_end=len(SHOTS);s.render.fps=1
 for j,r in enumerate(SHOTS,1):s.timeline_markers.new(camname(r),frame=j).camera=bpy.data.objects[camname(r)]
 s.frame_set(1);s.camera=bpy.data.objects[camname(SHOTS[0])]
 grid=Counter(o.type for o in s.objects)
 s['建筑与连廊轮廓数']=len(catalog);s['树木实例']=len(plan['trees']);s['OSM 时间']=plan['meta']['osm_timestamp']
 s['场地面积约 km²']=round(plan['meta']['area']/1e6,3)
 for scene in [s,f,fx]:
  scene['建筑构件改编']='© dongbaiwei · 东南大学九龙湖校区数字重建 v1.0.0 · CC BY 4.0 · https://github.com/dongbaiwei/SEU-Jiulonghu · https://creativecommons.org/licenses/by/4.0/'
  scene['其他资产']='Poly Haven · CC0 · https://polyhaven.com/ · 详见随附来源表'
  scene['版本']='精细版 2.1'
 s['标注树木与近景乔木总数']=len(plan['trees'])+sum(o.get('prototype')=='plant_canopy'for o in s.objects)
 s['补充地图时间']=plan['public']['timestamp']
 text=bpy.data.texts.new('请先阅读 · 九龙湖')
 text.write("""东南大学 · 九龙湖校区    |    JIULONGHU
精细版 2.1  ·  秋日建筑沙盘  ·  独立学习项目  ·  Blender 4.5 LTS

01  九龙湖校区
左、右方向键按帧换机位。数字小键盘 0 离开或进入摄影机。
中键旋转，Shift 加中键平移，滚轮缩放。选择建筑后按小键盘句号居中。
F12 以 Cycles 渲染当前视角。默认使用实体材质色预览，可切换到渲染预览查看湖面和金属。
在大纲中展开编号集合。移动地标时选 ◇ 开头的空物体，保留文字与构件的相对位置。
楼体的自定义属性记录地图轮廓、参考层数及高度依据。植物共享网格，可按树种隐藏。

02  飞越九龙湖
时间轴含 14 个镜头，24 fps，按空格播放。原生摄影机的位移、焦距与旋转可编辑。

03  水晶爆破
在图书馆前展出虚拟水晶，长 6 秒。空格播放，Shift 加左方向键回到开头。
动画只作用于数字展品。后两个场景引用主场景的建筑和地形，修改会同步。

资料说明
本工程依据开放地图、校方图片及规划资料重建外景。学校未参与制作。
平面经局部近似投影与旋转，1 个 Blender 单位对应 1 米。
没有实测地形、室内和结构数据，楼高、立面、绿化等有估算。书院为方案示意。
不得据此判断现场状态。静帧、影片为艺术表现。
地图与轮廓 © OpenStreetMap contributors，ODbL 1.0
https://www.openstreetmap.org/copyright
校方规划参考 https://jbjsc.seu.edu.cn/2025/0630/c44712a534647/page.htm
地图衍生数据和参考文献随项目提供。外部照片未打包。
部分建筑网格改编自 © dongbaiwei《东南大学九龙湖校区数字重建》v1.0.0
https://github.com/dongbaiwei/SEU-Jiulonghu
CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/
筛选图书馆、至善亭、南门、人文社科楼、生医楼、金智楼、计算机楼、田家炳楼、实验与软件楼、三座餐厅和环岛的构件，局部校正、重做材质与 UV、调整植物并加建细节。
Poly Haven · CC0 · https://polyhaven.com/  材质、乔灌木、花卉、模块座椅均有修改。
停车、植被图斑和校车站参照地图。泊位占用、花境、站亭、亲水平台、灯杆等是设计性补充。

机位编号
"""+'\n'.join(camname(r)for r in SHOTS))
 for font in list(bpy.data.fonts):
  if font.name!='Bfont':
   assert not any(getattr(z,'font',None)==font for z in bpy.data.curves)
   bpy.data.fonts.remove(font,do_unlink=True)
 for im in bpy.data.images:
  if im.users and im.type=='IMAGE' and not im.packed_file:im.pack()
 log('counts',dict(grid),'textures',len([im for im in bpy.data.images if im.packed_file and im.users>0]))
def main():
 s,c=assemble();controllers();trees(col('08  ·  园林植被'))
 f=animate(s);fx=exhibit(s)
 if bpy.context.window:bpy.context.window.scene=s
 annotate(s,f,fx);bpy.context.view_layer.update();desktop(s)
 doc=BUILD/'九龙湖校区.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(doc),compress=True,relative_remap=True)
 log('saved',doc,doc.stat().st_size)
if __name__=='__main__':main()
