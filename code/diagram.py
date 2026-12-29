"""Compact chart geometry for the clickable campus map. Derived from the same split faces as the model."""
from collections import defaultdict
def outlines(chunks):
 out=[]
 for v,faces in chunks:
  edges=set()
  for a,b,c in faces:
   for i,j in [(a,b),(b,c),(c,a)]:
    if (j,i)in edges:edges.remove((j,i))
    else:edges.add((i,j))
  adj=defaultdict(set)
  for i,j in edges:adj[i].add(j)
  while edges:
   i,j=min(edges);ring=[i]
   while True:
    ring.append(j);edges.remove((i,j));adj[i].remove(j)
    if j==ring[0] or not adj[j]:break
    i,j=j,min(adj[j])
   if len(ring)>3:out.append([[round(v[k][0],1),round(v[k][1],1)]for k in ring])
 return out
def diagram(plan):
 G=plan['surfaces']
 regions={k:outlines(G[k])for k in ['water','garden','meadow','trees','brush','cars','bike','jog','parkroads','cycle','asphalt','walk','plaza']}
 return dict(regions=regions,crossings=plan['public']['zebras'],treePoints=[[round(x,1),round(y,1),round(h,1),t]for x,y,h,t,j,a in plan['trees']],landmarks=[[0,-35,4,'图书馆'],[-204,18,36,'九曲桥'],[-227,302,11,'人文社科楼'],[-354,-59,22,'纪忠楼'],[709,-133,7,'体育馆'],[783,10,9,'游泳馆'],[344,18,14,'公教楼'],[0,306,10,'至善亭'],[-4,-740,31,'南门'],[648,-622,42,'梅园'],[-606,-600,30,'橘园'],[812,238,12,'桃园'],[673,528,25,'兰园'],[357,471,18,'教研区'],[-18,-354,19,'大草坪'],[543,-414,38,'玫瑰园'],[1004,-132,24,'东门'],[-548,290,26,'钟山书院'],[95,-426,47,'金智楼'],[-95,-422,48,'计算机楼'],[301,-490,49,'田家炳楼'],[634,-444,51,'梅园食堂'],[-596,-488,52,'橘园食堂'],[611,130,53,'桃园食堂'],[535,74.5,37,'教八站']])
def footings(root):
 """Extract flat treads from the adapted architectural mesh so the visitor camera follows the stairs."""
 import numpy as np,json
 archive=root/'assets'/'architecture.npz';source=np.load(archive,allow_pickle=False)
 names=json.loads(archive.with_suffix('.json').read_text('utf8'))
 pieces={'court':['地砖','广场','露台','暖灰'],'steps':['水泥','暖灰','广场'],'entry':['广场'],'terraceP':['花岗岩','暖白石','亭石','石影','亭石白'],'pavilion':['亭石','亭石白']}
 out=[]
 for name,allowed in pieces.items():
  v,idx,l,m=[source[name+'_'+key]for key in 'vilm']
  indices=np.flatnonzero(np.isin(m,[j for j,t in enumerate(names[name]['mats']) if t.split(' · ')[-1] in allowed]))
  start=np.cumsum(l)-l
  for j in indices:
   points=v[idx[start[j]:start[j]+l[j]]];z=points[0,2]
   if np.ptp(points[:,2])>.025 or z<.18 or z>(.91 if name in ['pavilion','terraceP']else 6.42):continue
   area=abs(np.dot(points[:,0]-points[0,0],np.roll(points[:,1]-points[0,1],1))-np.dot(points[:,1]-points[0,1],np.roll(points[:,0]-points[0,0],1)))/2
   if area<.246:continue
   g=points[:,:2].astype('d').round(3);out.append([round(float(z),3),*g.min(0),*g.max(0),g.tolist()])
 return sorted(out,key=lambda r:-r[0])
