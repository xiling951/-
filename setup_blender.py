"""Keep a verified portable Blender installation under tools/."""
from pathlib import Path
import requests,hashlib,zipfile
D=Path(__file__).resolve().parent/'tools'
D.mkdir(exist_ok=True)
url='https://download.blender.org/release/Blender4.5/'
version='blender-4.5.18'
base=version+'-windows-x64'
name=base+'.zip'
expected='a30713554b8fe83e92114d7792a75cbc5204333b6edd886852c82195572a6c34'
archive=D/name
def agrees():
 if not archive.exists():return False
 with archive.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()==expected
if not agrees():
 for attempt in range(4):
  try:
   begin=archive.stat().st_size if archive.exists() and archive.stat().st_size<398359975 else 0
   with requests.get(url+name,headers={'Range':f'bytes={begin}-'} if begin else {},stream=True,timeout=90) as r:
    print(r.status_code,r.headers.get('content-length'),flush=True);r.raise_for_status()
    with archive.open('ab' if r.status_code==206 and begin else 'wb') as f:
     for i,block in enumerate(r.iter_content(1024*512)):
      f.write(block)
      if i%32==0:print(f.tell(),flush=True)
   if agrees():break
  except requests.exceptions.RequestException as e:print(str(e),flush=True)
if not agrees():raise ValueError('Archive does not match published digest')
print('verified. extracting',flush=True)
with zipfile.ZipFile(archive) as z:z.extractall(D)
assert (D/base/'blender.exe').is_file()
(D/base/'portable').mkdir(exist_ok=True)
(D/'blender.txt').write_text(base+'/blender.exe',encoding='utf8')
print(base,flush=True)
