import * as THREE from 'three';
// Floor heights of the pavilions, read once from the models themselves: the terrace is drawn from above, cut off at 1.3 m, into a depth picture.
export function floorMap(R,scene,half=150,N=2048,top=1.3){
  const c=new THREE.OrthographicCamera(-half,half,half,-half,0,2),rt=new THREE.WebGLRenderTarget(N,N),m=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});m.blending=THREE.NoBlending;
  c.position.set(0,top,0);c.up.set(0,0,-1);c.lookAt(0,0,0);c.updateMatrixWorld();c.layers.enableAll();
  const hid=[];scene.traverse(o=>{if((o.isMesh||o.isPoints||o.isSprite)&&o.visible&&(o.material.name==='person'||o.material.transparent||o.material.isShaderMaterial)){o.visible=false;hid.push(o);}});
  const bg=scene.background,ov=scene.overrideMaterial,cc=R.getClearColor(new THREE.Color()),ca=R.getClearAlpha(),su=R.shadowMap.enabled,b=new Uint8Array(N*N*4);
  scene.background=null;scene.overrideMaterial=m;R.shadowMap.enabled=false;R.setClearColor(0xffffff,1);R.setRenderTarget(rt);R.clear();R.render(scene,c);R.readRenderTargetPixels(rt,0,0,N,N,b);
  R.setRenderTarget(null);scene.background=bg;scene.overrideMaterial=ov;R.shadowMap.enabled=su;R.setClearColor(cc,ca);for(const o of hid)o.visible=true;rt.dispose();m.dispose();
  const H=new Float32Array(N*N);for(let i=0;i<N*N;i++){const h=top-2*(b[i*4]/256+b[i*4+1]/65536+b[i*4+2]/16777216);H[i]=h>.05&&h<.75?h:0;}   // higher things are furniture, not floor
  return(x,y)=>{const u=Math.floor((x+half)/(2*half)*N),v=Math.floor((y+half)/(2*half)*N);return u<0||v<0||u>=N||v>=N?0:H[v*N+u];};
}
