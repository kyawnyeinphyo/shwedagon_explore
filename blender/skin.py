"""People's pictures: MakeHuman skins (CC0) with eyebrows and lash lines painted in, and one sheet of hair, lashes and eyes.
Run with Blender's python; needs ffmpeg."""
import numpy as np, subprocess, os, sys
import human as hm
O=os.path.join(hm.D,'..','..','public','tex')
def load(n):
    f=os.path.join(hm.D,n);w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().split(','))
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgba','-'],capture_output=True).stdout,np.uint8).reshape(h,w,4).astype(np.float32)/255
def save(a,n,*q): h,w=a.shape[:2];subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba' if a.shape[2]==4 else 'rgb24','-s',f'{w}x{h}','-i','-',*q,os.path.join(O,n)],input=(np.clip(a,0,1)*255+.5).astype(np.uint8).tobytes(),check=True)
def dense(P,uv,k):                                                # k x k points on each quad
    t=(np.arange(k)+.5)/k;a,b=np.meshgrid(t,t);w=np.stack([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b],-1).reshape(-1,4);return (w@P).reshape(-1,3),(w@uv).reshape(-1,2)
def one(i,skin,sex,old,brow):
    V,c=hm.body(sex,dict(old=old));P=c(V);_,vt,F=hm.obj('base');ez=c(np.array(hm.joints(V)['eye.L'][0]))[2];F=[f for f in F if f[0]=='body' and P[f[1]][:,1].max()<-.05 and abs(P[f[1]][:,2].mean()-ez-.012)<.045]
    B,U=dense(np.array([P[f[1]] for f in F]),np.array([vt[f[2]] for f in F]),64);im=load(skin)[:,:,:3];H,W=im.shape[:2];acc=np.zeros((H,W),np.float32);h_=.0003;grid=np.zeros((420,560),np.float32)
    cell=lambda X:(np.clip(((X[:,2]-ez+.05)/h_).astype(int),0,419),np.clip((X[:,0]/h_+280).astype(int),0,559))
    for n,st in((brow,.88),('eyelashes02',.12 if sex=='m' else .32)):
        Q,v2,F2=hm.fit(n,V);Q=c(Q);t=load(n+'.png')[:,:,3];h,w=t.shape;X,u=dense(np.array([Q[f[1]] for f in F2]),np.array([v2[f[2]] for f in F2]),60 if n==brow else 26);a=t[np.clip(((1-u[:,1])*h).astype(int),0,h-1),np.clip((u[:,0]*w).astype(int),0,w-1)]*st
        if n!=brow: a=a*(np.abs(X[:,2]-ez)<.012)
        np.maximum.at(grid,cell(X),a)
    np.maximum.at(acc,(((1-U[:,1])*H).astype(int),(U[:,0]*W).astype(int)),grid[cell(B)])
    g=acc.copy()                                                   # close pin holes, soften a little
    p=np.pad(g,1);n9=np.stack([p[1+y:H+1+y,1+x:W+1+x] for y in(-1,0,1) for x in(-1,0,1)]);g=np.where(g>0,g,n9.max(0)*.6);p=np.pad(g,1);g=.5*g+.5*np.mean([p[1+y:H+1+y,1+x:W+1+x] for y in(-1,0,1) for x in(-1,0,1)],0);g=g[:,:,None]
    im=im*(1-g)+np.array((.075,.055,.045) if old<.6 else (.17,.15,.14))*g;save(im,f'skin{i}.jpg','-q:v','3')
    if 1:                     # where thanaka goes
        for x in(.041,-.041): q=((B-np.array((x,-.10,ez-.030)))[:,[0,2]]**2).sum(1).argmin();print('cheek',i,U[q].round(4),(1-U[q,1]).round(4))
L=[('young_lightskinned_male_diffuse3.png','m',0,'eyebrow012'),('middleage_lightskinned_male_diffuse2.png','m',.45,'eyebrow009'),('young_lightskinned_female_diffuse3.png','w',0,'eyebrow010'),('old_lightskinned_female_diffuse2.png','w',.7,'eyebrow006'),('old_lightskinned_male_diffuse2.png','m',.8,'eyebrow012')]
if len(sys.argv)>1 and sys.argv[1].isdigit(): one(int(sys.argv[1]),*L[int(sys.argv[1])])
elif len(sys.argv)>1:
    A=np.zeros((2048,2048,4),np.float32)
    def put(n,x,y,s): t=load(n);k=t.shape[0]//s;t=t[:k*s,:k*s].reshape(s,k,s,k,4);a=t[...,3:];c=(t[...,:3]*a).sum((1,3))/np.maximum(a.sum((1,3)),1e-4);A[y:y+s,x:x+s,:3]=c;A[y:y+s,x:x+s,3]=a.mean((1,3))[...,0]
    put('short04_diffuse.png',0,0,1024);put('short02_diffuse.png',1024,0,1024);put('ponytail01_diffuse.png',0,1024,1024);put('eyelashes02.png',1024,1536,512);put('brown_eye.png',1536,1024,512);A=np.round(A*31)/31;A[...,:3]*=A[...,3:]>.02;save(A,'hair_c.png')
