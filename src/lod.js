import * as THREE from 'three';
// Two versions of one model: the finely turned one for the few copies nearest the visitor, the plain one everywhere else.
export class Lod{
  constructor(scene,M,lo,hi,place,mats,near,cap,cast){
    this.near=near;this.cap=cap;this.t=new THREE.Matrix4();this.key=null;
    this.a=place.map((p,i)=>({x:p[0],y:p[2]+1.6,z:-p[1],s:Math.max(0,Math.max(p[4],p[5])-1)*6,m:mats[i]}));
    const mk=(src,n)=>src.map(o=>{const m=M[o.material.name],I=new THREE.InstancedMesh(o.geometry,m,n);I.userData.w=o.matrixWorld.clone();I.castShadow=cast(m.name);I.receiveShadow=true;I.layers.enable(1);scene.add(I);return I;}),g={};
    for(const i of this.a)(g[Math.floor((Math.atan2(-i.z,i.x)+Math.PI)/6.2832*7.999)]??=[]).push(i);
    this.lo=Object.values(g).map(items=>({items,parts:mk(lo,items.length)}));this.hi=mk(hi,cap);}
  fill(parts,items){for(const I of parts){I.visible=items.length>0;I.count=items.length;items.forEach((i,k)=>I.setMatrixAt(k,this.t.copy(i.m).multiply(I.userData.w)));I.instanceMatrix.needsUpdate=true;if(items.length)I.computeBoundingSphere();}}
  update(p){
    for(const i of this.a)i.d=Math.hypot(i.x-p.x,i.y-p.y,i.z-p.z)-i.s;
    const n=new Set(this.a.filter(i=>i.d<this.near).sort((a,b)=>a.d-b.d).slice(0,this.cap)),key=this.a.map(i=>n.has(i)?1:0).join('');if(key===this.key)return;this.key=key;
    for(const g of this.lo)this.fill(g.parts,g.items.filter(i=>!n.has(i)));this.fill(this.hi,[...n]);}
}
