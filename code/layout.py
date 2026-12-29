from geometry import *
from shapely.geometry import MultiPolygon,box, GeometryCollection, MultiLineString
from shapely import ops, union_all, prepared, orient_polygons, get_parts
from shapely import constrained_delaunay_triangles as cdt
from shapely.affinity import rotate,translate
import random
phi=radians(-3.66);C=cos(phi);S=sin(phi)
def vec(p): x,y=p;return (round(x*C-y*S,2),round(x*S+y*C,2))
def ring(i):return [vec(p) for p in points(i)]
def area(i):return Polygon(ring(i)).buffer(0)
def path(i):return LineString(ring(i))
border=area(171389014)
def getPolys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 if hasattr(g,'geoms'):return [a for q in g.geoms for a in getPolys(q)]
 return []
def getLines(g):
 if g.is_empty:return []
 if 'LineString'==g.geom_type:return [g]
 if hasattr(g,'geoms'):return [a for q in g.geoms for a in getLines(q)]
 return []
def pts(seq):return [[round(x,2),round(y,2)] for x,y in seq]
def short(p):return [[round(x),round(y)] for x,y in p]
sports=[i for i in ways if tag(i).get('leisure') in ['pitch','track','sports_centre','bleachers'] and len(ring(i))>=4 and border.contains(area(i).centroid)]
water=area(332131128)
moon=area(332132208)
lawn=area(171397239)
if __name__=='__main__':
 print('border',stat(border))
 for i in [300030310,300020024,300020030,300020023,300030325,851764288,1056927538,1056927534,1056927536,1056927514,1056927537,1056927550,1488713409,630686661,300030302,300030319,300020042,630436309,1315047648,171397239,332132208,299961605,299961591,630136421,299961587]:
  print(i,name(i),short(ring(i)))
 print('fields')
 for i in sports:print(i,tag(i).get('leisure'),tag(i).get('sport',''),stat(area(i)))
 print('Lawn paths')
 for i in ways:
  if tag(i).get('highway') and path(i).intersects(lawn.buffer(12)):
   print(i,name(i),tag(i).get('highway'),short(path(i).simplify(4).coords)[:9])
