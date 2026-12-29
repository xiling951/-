from lighting import *
from hall import hall,monument
from sports import arena,swim,tracks
from buildings import common
from districts import districts
from institutes import institutes
from adapt import library,pavilion,gateway,roundels,street_seats
from grounds import terrain

def assemble():
 blank();palette()
 from arbor import leaves
 leaves()
 s=lights()
 site=col('01  ·  地形、水系与道路')
 terrain(site)
 from grounds import bridges
 bridges(site)
 key=col('02  ·  校园地标')
 library(key);hall(key);pavilion(key);arena(key);swim(key);gateway(key)
 roundels(col('04 / 环岛景观',site))
 street_seats(col('09  ·  阅读椅'),[(x,y,a,.106) for x,y,a in [(-92,-77,0),(91,-77,0),(-91,-96,pi),(91,-96,pi),(81,-115,0),(-81,-115,0),(611,-13,0),(625,-13,0),(652,-13,0),(677,-13,0)]])
 institutes(col('03  ·  教研楼与院系'))
 districts(col('04  ·  书院、学生生活与东门'))
 from neighborhood import district_blocks,axis
 district_blocks(col('12  ·  学院与餐厅'))
 axis(col('13  ·  中央大道与花园'))
 common(col('05  ·  校园建筑群'))
 tracks(col('06  ·  运动场地'))
 from gardens import gardens
 gardens(s.collection)
 from planting import install
 install(s.collection)
 from amenities import streets,courtyard
 street=col('11  ·  街道、停放区与滨水空间')
 courtyard(street);streets(street)
 ids=[o['OSM_way']for o in s.objects if 'OSM_way' in o]
 assert sorted(ids)==sorted(catalog),(set(catalog)-set(ids),len(ids))
 log('coverage',len(ids),'objects',len(s.objects))
 return s,site
