"""Assemble the editable or complete edition from validated assets and release products."""
import hashlib,json,csv,struct,shutil,os,zipfile,sys
from pathlib import Path
from verify import digest
root=Path(__file__).resolve().parents[1]
os.chdir(root)
build=Path('build')
qa=build/'验证'
qa.mkdir(exist_ok=True)
source_only='--source' in sys.argv
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def check(val,msg):
    if not val:raise ValueError(msg)
def safe_copy(src,target):
    src=Path(src)
    if src.is_file():
        if src.suffix=='.md' and src.name=='工作流与来源.md':
            target.write_text(src.read_text('utf8').replace('](README.md)','](使用说明.md)'),encoding='utf8')
        else:shutil.copy2(src,target)
    else:raise FileNotFoundError(src)
    check(target.is_file(),target)
for src,dst in [('README.md','使用说明.md'),('工作流与来源.md','工作流与来源.md'),('来源与许可.md','来源与许可.md'),
                ('assets/dongbaiwei-LICENSE.md','dongbaiwei-LICENSE.md'),
                ('web/node_modules/three/LICENSE','THREE-LICENSE.txt'),('code/open_blender.cmd','打开Blender工程.cmd'),
                ('data/建筑目录.csv','建筑目录.csv')]:
    safe_copy(src,build/dst)
native=read(build/'检查结果.json')
check(native['status']=='PASS' and native['sha256']==digest(build/'九龙湖校区.blend'),'native integrity')
check(native['footprints']==201 and native['trees']==7891 and native['details']['plant_canopy']==123 and native['packed_images']==46 and not native['unpacked_paths'],'native coverage')
check(native['coverage']=={'开源构件改造':15,'轮廓体量':63,'照片分型':110,'专题塑形':13} and native['adapted_meshes']==33,'assets')
check((native['stills'],native['film_frames'],native['film_shots'],native['crystal_frames'])==(54,1248,14,144) and native['crystal_loop_error']==0 and native['crystal_in_frame'],'cameras')
base_reports={'work/assets.json':'assets.json','work/geometry.json':'geometry.json','work/clearances.json':'clearances.json'}
for src,name in base_reports.items():safe_copy(src,qa/name)
a=read(qa/'assets.json')
check((a['surfaces'],a['normals'],a['plants_and_seating'],a['plant_textures'])==(14,4,9,19),'asset counts')
g=read(qa/'geometry.json')
check(g['map_data_sha256']==digest(Path('data/campus.json')) and g['donor_geometry_sha256']==digest(Path('assets/facades.npz')),'input hashes')
check(g['footprints']==201 and len(g['adapted_base'])==9 and g['min_iou']>.95 and not any(r['regular'] for r in g['tree_centre_overlap'].values()),'geometric checks')
c=read(qa/'clearances.json')
check(c['max_visible_base_gap']<=.05 and c['regular']==7891 and c['near']==123,'tree roots')
check(all(any(k in r['hit'][0] for k in ['绿岛','环岛花坛']) for r in c['regular_centre_hits']),'regular canopy clearance')
check(not any((r['above'][1] or 0)>2 for r in c['details']),'near canopy clearance')
reports={'work/glb-validation.json':'glb-validation.json','work/instances.json':'instances.json',
         'work/reloaded.json':'glb-import.json','work/film-check.json':'film.json','work/fx-check.json':'crystal.json',
         'work/pairs.json':'pairs.json','work/spheres.json':'spheres.json',
         'review/browser/test.json':'walkthrough.json','review/gallery/test.json':'gallery.json',
         'review/compare/test.json':'compare.json','review/panorama/test.json':'panorama.json',
         'work/rebuild.json':'rebuild.json'}
if not source_only:
    safe_copy('验收记录.md',build/'验收记录.md')
    for src,name in reports.items():safe_copy(src,qa/name)
    for filename,num in [('walkthrough',31),('gallery',8),('compare',5),('panorama',21)]:
        t=read(qa/(filename+'.json'))
        check(not t['errors'] and not t['requests'] and len(t['checks'])>=num,filename)
        if filename in ['compare','panorama']:
            proof=read(qa/('pairs.json' if filename=='compare' else 'spheres.json'))
            check({item['id'] for item in proof}==set(t['views']) and len(proof)==(27 if filename=='compare' else 15),filename+' coverage')
    for film,count in [('film',1248),('crystal',144)]:
        v=read(qa/(film+'.json'))['streams'][0]
        check((v['width'],v['height'],int(v['nb_read_frames']))==(1920,1080,count),film)
    imported=read(qa/'glb-import.json')
    check(imported['coarse_tree_objects']==7891 and imported['osm_ids']==201,'reload')
    issues=read(qa/'glb-validation.json')['issues']
    check(issues['numErrors']==issues['numWarnings']==0,'glb')
    info=read(qa/'instances.json')
    check(info['groups']==47 and info['checked']==12449 and info['matchedToInstancing']==info['unusedNotices']==141 and info['largestAbsoluteError']<.0002,'instancing')
    check(read(qa/'rebuild.json')['status']=='PASS','rebuild')
    from pypdf import PdfReader
    check(len(PdfReader(str(build/'九龙湖校区图册.pdf')).pages)==14,'PDF pages')
    check((build/'飞越九龙湖.srt').read_text('utf-8-sig').count('-->')==14,'subtitles')
sources='adapt album amenities arbor asset_check body botany build buildings check clearances cluster compact compare craft credits crystal diagram districts encode export extract_facades fetch_osm film gallery gardens geometry grounds hall import_test institutes landmarks landscape layout lighting neighborhood ornament pack panorama parts pictures planting prepare previous render sample_assets site_audit sphere sports surfaces verify webfx webmesh'.split()
code=['code/'+k+'.py' for k in sources]+['code/open_blender.cmd']
web=['web/'+k for k in 'app.js atmosphere.js bundle.mjs chart.js compare-test.mjs compare.html gallery-test.mjs gallery.html graphics.js guide.js index.html map-labels.js package.json package-lock.json panorama.html panorama.js panorama-test.mjs style.css test.mjs validate.mjs'.split()]
assets=sorted(p.as_posix()for p in Path('assets').rglob('*') if p.is_file() and p.suffix in {'.md','.npz','.jpg','.png','.json'})
base=['README.md','工作流与来源.md','来源与许可.md','requirements.txt','setup_blender.py','rebuild.ps1','data/建筑目录.csv','data/campus.json','ref/osm.json','ref/publicrealm.json','ref/landscape.overpass']+code+web+assets
common=['九龙湖校区.blend','打开Blender工程.cmd','检查结果.json','使用说明.md','工作流与来源.md','来源与许可.md','dongbaiwei-LICENSE.md','THREE-LICENSE.txt','建筑目录.csv']+['验证/'+x for x in base_reports.values()]
media=['作品导览.html','九龙湖校区.glb','九龙湖漫游.html','新旧对照.html','九龙湖全景.html','飞越九龙湖.mp4','飞越九龙湖.srt','水晶爆破.mp4','九龙湖校区图册.pdf','渲染图/机位索引.csv','验收记录.md']+[f'渲染图/{i:02}.png' for i in range(1,55)]+['验证/'+x for x in reports.values()]
base+=['build/'+i for i in common]
full=base if source_only else base+['验收记录.md']+['build/'+i for i in media]
check(len(set(full))==len(full),'duplicate paths')
for rel in full:
    p=Path(rel)
    check(p.is_file() and p.stat().st_size>30 and p.resolve().is_relative_to(root),rel)
    if p.suffix=='.py':compile(p.read_text(encoding='utf-8'),rel,'exec')
    if rel.startswith('build/渲染图/') and p.suffix=='.png':
        with p.open('rb') as f:check(struct.unpack('>II',f.read(24)[16:])==(2688,1792),rel)
with (build/'建筑目录.csv').open(encoding='utf-8-sig') as f:
    check(len(list(csv.DictReader(f)))==201,'CSV')
hashes={n:digest(Path(n)) for n in full}
def manifest(items):return ''.join(hashes[p]+'  '+p+'\n' for p in sorted(items))
def package(edition,items):
    zpath=Path('九龙湖校区-'+edition+'.zip')
    tmp=zpath.with_suffix('.zip.part')
    prefix='九龙湖校区/'
    with zipfile.ZipFile(tmp,'w',allowZip64=True) as z:
        for p in sorted(items):
            store=Path(p).suffix in {'.mp4','.png','.blend','.pdf'}
            z.write(p,prefix+p,compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED,compresslevel=3)
        z.writestr(prefix+'SHA256SUMS.txt',manifest(items).encode('utf8'),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp) as z:
        check(len(z.namelist())==len(items)+1,'manifest length')
        check(z.read(prefix+'SHA256SUMS.txt').decode('utf-8')==manifest(items),'hash list')
        check(z.testzip() is None,'ZIP CRC')
        for item in items:
            with z.open(prefix+item) as arc:
                check(hashlib.file_digest(arc,'sha256').hexdigest()==hashes[item],item)
    tmp.replace(zpath)
    report={'archive':zpath.name,'bytes':zpath.stat().st_size,'count':len(items)+1,'sha256':digest(zpath),'crc':'PASS','files':'SHA-256 PASS'}
    print(report,flush=True)
    return report
def main():
    results=[package('Blender源文件',base),package('完整工程',full)]
    Path('SHA256SUMS.txt').write_text(manifest(full),encoding='utf-8')
    Path('压缩包校验.txt').write_text(''.join(r['sha256']+'  '+r['archive']+'\n' for r in results),encoding='utf-8')
    Path('work').mkdir(exist_ok=True)
    Path('work/archive-check.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
    if source_only:
        result=package('Blender源文件',base)
        Path('work/source-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    else:main()
