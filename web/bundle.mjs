import path from 'node:path';
import {fileURLToPath} from 'node:url';
import fs from 'node:fs';
import zlib from 'node:zlib';
import {build} from 'esbuild';
import {execFileSync} from 'node:child_process';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'..');
process.chdir(root);
const read=p=>fs.readFileSync(p,'utf8');
const data=JSON.parse(read('work/webplan.json'));
data.bridges=JSON.parse(read('data/campus.json')).bridges;
data.movie=JSON.parse(read('work/movie.json'));
fs.mkdirSync('work/thumbs',{recursive:true});
if(!fs.existsSync('work/thumbs/54.jpg')||process.argv.includes('--refresh'))
 execFileSync('ffmpeg',['-loglevel','error','-y','-framerate','1','-start_number','1','-i',process.argv.includes('--trial')?'review/testing/%02d.png':'work/stills/%02d.png','-vf','scale=232:154:flags=lanczos','-q:v','4','work/thumbs/%02d.jpg']);
const thumbs=data.shots.map(([id])=>'data:image/jpeg;base64,'+fs.readFileSync('work/thumbs/'+id+'.jpg').toString('base64'));
const cache=p=>{
 const dest=p+'.gz';
 if(!fs.existsSync(dest)||fs.statSync(dest).mtimeMs<fs.statSync(p).mtimeMs)fs.writeFileSync(dest,zlib.gzipSync(fs.readFileSync(p),{level:7}));
 return fs.readFileSync(dest).toString('base64');
};
const bundle=await build({entryPoints:['web/app.js'],bundle:true,write:false,format:'iife',target:'es2021',minify:true,legalComments:'inline'});
const txt='window.THUMBS='+JSON.stringify(thumbs)+';window.CAMPUS='+JSON.stringify(data).replaceAll('<','\\u003c')+';window.JADE="'+cache('work/fx.glb')+'";';
const page=read('web/index.html').replace('__STYLE__',()=>read('web/style.css')).replace('__DATA__',()=>txt)
 .replace('__APP__',()=>('/*! '+read('web/node_modules/three/LICENSE')+' */\n'+bundle.outputFiles[0].text).replace(/<\/script/gi,'<\\/script'))
 .replace('__PACK__',()=>cache(process.argv.includes('--raw')?'build/九龙湖校区.glb':'work/web.glb'));
const dest=process.argv.includes('--trial')?'work/预览.html':process.argv.includes('--raw')?'work/raw.html':'build/九龙湖漫游.html';
fs.writeFileSync(dest,page);
console.log('Compiled',dest,fs.statSync(dest).size);
