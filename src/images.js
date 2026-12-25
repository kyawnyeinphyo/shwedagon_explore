import * as THREE from 'three';
// Buddha images: full sculpture near the visitor, a light copy of the same shape everywhere else.
const NEAR=24,HALL=45,CAP=28;
export class Images{
  constructor(scene,G,M,inst){
    this.a=['bimage','bimagem','bimages'].flatMap(n=>inst[n].map(p=>({hall:n==='bimage',c:new THREE.Vector3(p[0],p[2],-p[1]),m:new THREE.Matrix4().compose(new THREE.Vector3(p[0],p[2],-p[1]),new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),p[3]),new THREE.Vector3(p[4],p[6],p[5]))})));
    const mk=(src,n)=>src.map(o=>{const I=new THREE.InstancedMesh(o.geometry,M[o.material.name],n);I.userData.w=o.matrixWorld.clone();I.castShadow=I.receiveShadow=true;scene.add(I);return I;});
    const g={};for(const i of this.a)(g[Math.floor((Math.atan2(i.c.z,i.c.x)+Math.PI)/6.2832*7.999)]??=[]).push(i);
    this.lo=Object.values(g).map(items=>({items,parts:mk(G.bimagelo,items.length)}));
    this.hi=[{hall:true,parts:mk(G.bimage,4)},{hall:false,parts:mk(G.bimagem,CAP)}];this.key=null;this.t=new THREE.Matrix4();}
  fill(parts,items){for(const I of parts){I.visible=items.length>0;I.count=items.length;items.forEach((i,k)=>I.setMatrixAt(k,this.t.copy(i.m).multiply(I.userData.w)));I.instanceMatrix.needsUpdate=true;if(items.length)I.computeBoundingSphere();}}
  update(p){
    for(const i of this.a)i.d=i.c.distanceTo(p);
    const near=new Set([...this.a.filter(i=>i.hall&&i.d<HALL),...this.a.filter(i=>!i.hall&&i.d<NEAR).sort((a,b)=>a.d-b.d).slice(0,CAP)]);
    const key=this.a.map(i=>near.has(i)?1:0).join('');if(key===this.key)return;this.key=key;
    for(const g of this.lo)this.fill(g.parts,g.items.filter(i=>!near.has(i)));
    for(const h of this.hi)this.fill(h.parts,[...near].filter(i=>i.hall===h.hall));}
}
