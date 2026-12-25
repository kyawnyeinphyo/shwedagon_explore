import * as THREE from 'three';
// Trees in three grades of one shape: every leaf sprig close by, a lighter crown in the middle distance, a few large sprays far away.
export class Trees{
  constructor(scene,M,parts,place,near,nearCap,mid,midCap,cast){
    this.near=near;this.nearCap=nearCap;this.mid=mid;this.midCap=midCap;this.t=new THREE.Matrix4();this.key=null;const q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
    this.a=place.map(p=>({x:p[0],y:p[2]+4,z:-p[1],g:0,m:new THREE.Matrix4().compose(new THREE.Vector3(p[0],p[2],-p[1]),q.setFromAxisAngle(Y,p[3]),new THREE.Vector3(p[4],p[6],p[5]))}));
    const mk=(src,n)=>src.map(o=>{const m=M[o.material.name];if(!m)console.warn('material?',o.material.name);const I=new THREE.InstancedMesh(o.geometry,m,Math.max(1,n));I.userData.w=o.matrixWorld.clone();I.castShadow=cast(m.name);I.receiveShadow=true;scene.add(I);return I;}),S={};
    for(const i of this.a)(S[Math.floor((Math.atan2(-i.z,i.x)+Math.PI)/6.2832*7.999)+(Math.hypot(i.x,i.z)>190?8:0)]??=[]).push(i);
    this.far=Object.values(S).map(items=>({items,parts:mk(parts[2],items.length)}));this.hi=mk(parts[0],nearCap);this.md=mk(parts[1],midCap);}
  fill(P,items){for(const I of P){I.visible=items.length>0;I.count=items.length;items.forEach((i,k)=>I.setMatrixAt(k,this.t.copy(i.m).multiply(I.userData.w)));I.instanceMatrix.needsUpdate=true;if(items.length)I.computeBoundingSphere();}}
  update(p){for(const i of this.a)i.d=Math.hypot(i.x-p.x,i.y-p.y,i.z-p.z)*(i.g===2?1:i.g===1?.93:1.07);              // a tree keeps its grade a little longer, so it does not flicker between two
    const s=[...this.a].sort((a,b)=>a.d-b.d);let h=0,m=0,key='';for(const i of s)i.n=i.d<this.near&&h<this.nearCap?(h++,2):i.d<this.mid&&m<this.midCap?(m++,1):0;for(const i of this.a)key+=i.n;if(key===this.key)return;this.key=key;for(const i of this.a)i.g=i.n;
    for(const g of this.far)this.fill(g.parts,g.items.filter(i=>!i.g));this.fill(this.md,this.a.filter(i=>i.g===1));this.fill(this.hi,this.a.filter(i=>i.g===2));}
}
