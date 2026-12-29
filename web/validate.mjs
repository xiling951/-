import validator from 'gltf-validator';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const pathGLB=path.join(root,'build','九龙湖校区.glb');
const bytes=await fs.readFile(pathGLB);
const header=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)).toString('utf8'));
const ids=header.nodes.map(o=>o.extras?.OSM_way).filter(i=>i>0);
const forest=header.nodes.filter(n=>n.name?.startsWith('林相 / ')).map(o=>o.extensions?.EXT_mesh_gpu_instancing?.attributes).filter(Boolean);
const trees=forest.reduce((v,r)=>v+header.accessors[r.TRANSLATION].count,0);
const plan=JSON.parse(await fs.readFile(path.join(root,'data','campus.json'),'utf8'));
if(ids.length!==plan.buildings.length||plan.buildings.some(b=>!ids.includes(b.id))||trees!==plan.trees.length) throw Error('Lossy scene graph');
console.log('GLB coverage',ids.length,'trees',trees,'buffers',header.buffers.length,'images',header.images.length);
const data=await validator.validateBytes(new Uint8Array(bytes.buffer,bytes.byteOffset,bytes.length),{uri:'campus.glb',maxIssues:10000});
await fs.writeFile(path.join(root,'work','glb-validation.json'),JSON.stringify(data,null,2));
console.log(data.issues.numErrors,'errors',data.issues.numWarnings,'warnings',data.issues.numInfos,'info');
console.log(data.issues.messages.slice(0,4));
console.log(data.info?.totalTriangleCount,'triangles before instancing');
// The validator does not decode EXT_mesh_gpu_instancing. Verify its accessor
// lengths, rotations, dimensions and individual transforms against the frozen plan.
const dataStart=28+bytes.readUInt32LE(12);
const attrIndices=new Set();
function readValues(index,dim,count) {
 const acc=header.accessors[index],view=header.bufferViews[acc.bufferView];
 if(acc.componentType!==5126||acc.type!=='VEC'+dim||acc.count!==count||view.buffer!==0)throw Error('Bad attribute shape');
 const width=view.byteStride||4*dim,base=acc.byteOffset||0;
 if(width<4*dim||base+(count-1)*width+4*dim>view.byteLength)throw Error('Short attribute buffer');
 attrIndices.add(index);
 return Array.from({length:count},(_,i)=>Array.from({length:dim},(_,k)=>bytes.readFloatLE(dataStart+(view.byteOffset||0)+base+i*width+4*k)));
}
const groups=new Map();
for(const [x,y,h,k,j,a] of plan.trees){
 const name='林相 / '+k+' '+(j+1);
 if(!groups.has(name))groups.set(name,[]);
 groups.get(name).push([[x,.012,-y],[0,Math.sin(a/2),0,Math.cos(a/2)],[h*.1,h*.1,h*.1]]);
}
const placements=JSON.parse(await fs.readFile(path.join(root,'work','instance-plan.json'),'utf8'));
let added=0;
for(const [key,poses] of Object.entries(placements)){
 const name='细节 / '+key;
 added+=poses.length;
 groups.set(name,poses.map(([x,y,z,a,u,v,w])=>[[x,z,-y],[0,Math.sin(a/2),0,Math.cos(a/2)],[u,w,v]]));
}
if(!header.asset.copyright.includes("dongbaiwei")||!header.asset.copyright.includes('OpenStreetMap'))throw Error('Missing GLB credits');
if(header.materials.filter(m=>m.alphaMode==='MASK').length<4||header.materials.filter(m=>m.normalTexture).length<4)throw Error('Lost cutouts / normal maps');
let largestError=0,rotError=0,checked=0;
for(const node of header.nodes){
 const attrs=node.extensions?.EXT_mesh_gpu_instancing?.attributes;
 if(!attrs)continue;
 const expect=groups.get(node.name);
 if(!expect)throw Error('Unexpected prototype '+node.name);
 const values=['TRANSLATION','ROTATION','SCALE'].map((key,t)=>readValues(attrs[key],t===1?4:3,expect.length));
 for(let i=0;i<expect.length;i++){
  for(let j=0;j<3;j++)values[j][i].forEach((v,k)=>{largestError=Math.max(largestError,Math.abs(v-expect[i][j][k]))});
  rotError=Math.max(rotError,Math.abs(Math.hypot(...values[1][i])-1));checked++;
 }
 groups.delete(node.name);
}
if(groups.size||!(largestError<.0001)||!(rotError<.00001)||checked!==plan.trees.length+added)throw Error('Instance data did not round trip');
const leftovers=data.issues.messages.filter(m=>m.code==='UNUSED_OBJECT');
const covered=leftovers.filter(m=>m.pointer?.startsWith('/accessors/')&&attrIndices.has(Number(m.pointer.split('/').at(-1)))).length;
const report={groups:forest.length+Object.keys(placements).length,forest:trees,details:added,checked,attributeArrays:attrIndices.size,largestAbsoluteError:largestError,rotationNormError:rotError,unusedNotices:leftovers.length,matchedToInstancing:covered};
console.log(report);
await fs.writeFile(path.join(root,'work','instances.json'),JSON.stringify(report,null,2));
if(data.issues.truncated)process.exitCode=2;
if(data.issues.numErrors)process.exitCode=1;
