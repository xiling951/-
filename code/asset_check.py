"""Verify the supplied static assets. --upstream verifies copies from study/ too.
Only --download <new empty directory> fetches the upstream meshes for optional re-extraction.
"""
from pathlib import Path
from PIL import Image
import argparse,sys,json,hashlib,shutil,math
import numpy as np
from verify import digest
root=Path(__file__).resolve().parents[1]
donor=dict(file='dongbaiwei-v1.blend',url='https://github.com/dongbaiwei/SEU-Jiulonghu/releases/download/v1.0.0/SEU-Jiulonghu-v1.0.0.blend',sha256='b7beddf755a732d2aabbb05c8bc93d79a56f4b0feef0514445a5de8eb996e418')
def read(path):return json.loads(path.read_text('utf8'))
def test(path,item):
 if not path.is_file()or digest(path)!=item['sha256']:raise ValueError('Source missing or changed: '+str(path))
 if path.suffix in {'.png','.jpg'}:
  with Image.open(path)as im:im.verify()
def fetch(folder,record):
 import requests
 assert Path(record['file']).name==record['file'] and record['url'].startswith(('https://github.com/dongbaiwei/SEU-Jiulonghu/releases/','https://dl.polyhaven.org/file/ph-assets/'))
 folder.mkdir(parents=True,exist_ok=True)
 dest=folder/record['file'];temp=dest.with_suffix(dest.suffix+'.partial')
 print('Source',record['url'],flush=True)
 with requests.get(record['url'],stream=True,headers={'User-Agent':'JiulonghuCampusArchitecturalStudy/2.0'},timeout=(15,90))as response:
  response.raise_for_status()
  with temp.open('xb')as f:
   for piece in response.iter_content(2**18):f.write(piece)
 test(temp,record);temp.replace(dest)
def verify_static():
 pbr=root/'assets'/'PBR';veg=root/'assets'/'plant'
 records=read(pbr/'sources.json');plants=read(veg/'credits.json');nt=0;nm=0;npic=0
 for record in records.values():
  for kind in ['color','normal']:
   if kind in record:
    file=record[kind];test(pbr/file['file'],file)
    if kind=='color':nt+=1
    else:nm+=1
 for record in plants.values():
  for item in record['textures']:test(veg/item['file'],item);npic+=1
 assert(nt,nm,len(plants),npic)==(14,4,9,19)
 stats={}
 for file in [root/'assets'/'architecture.npz',root/'assets'/'facades.npz',veg/'kit.npz',veg/'specimens.npz']:
  with np.load(file,allow_pickle=False)as data:
   for k in data.files:
    arr=data[k]
    assert np.isfinite(arr).all(),k
    if k.endswith('_i'):
     assert arr.min()>=0 and arr.max()<len(data[k[:-1]+'v'])and data[k[:-1]+'l'].sum()==len(arr),k
   stats[file.name]=len(data.files)
 report=dict(surfaces=nt,normals=nm,plants_and_seating=len(plants),plant_textures=npic,verified_arrays=stats)
 print(report);return report
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 exclusive=ap.add_mutually_exclusive_group()
 exclusive.add_argument('--upstream',action='store_true')
 exclusive.add_argument('--download',type=Path,help='Download the CC BY and CC0 originals into a new folder with the study subfolder structure.')
 ap.add_argument('--report',action='store_true')
 args=ap.parse_args()
 report=verify_static()
 if args.download or args.upstream:
  folder=args.download if args.download else root/'study'
  if args.download:
   folder.mkdir(parents=True,exist_ok=False)
   fetch(folder,donor)
  test(folder/donor['file'],donor)
  ph=folder/'ph';plants=read(root/'assets'/'plant'/'credits.json')
  n=1
  for key,record in plants.items():
   item=record['mesh_source']
   if item:
    if args.download:fetch(ph,item)
    test(ph/item['file'],item);n+=1
   if args.download:
    spec=dict(item or {});spec['include']={}
    for leaf in record['textures']:
     spec['include']['textures/'+leaf['file']]=leaf
     shutil.copy2(root/'assets'/'plant'/leaf['file'],ph/leaf['file'])
    (ph/(key+'.json')).write_text(json.dumps({'blend':{'1k':{'blend':spec}}},ensure_ascii=False,indent=1),'utf8')
  report['upstream_blend_files']=n
  print('Validated',n,'upstream Blender files.')
 if args.report:
  (root/'work').mkdir(exist_ok=True)
  (root/'work'/'assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
