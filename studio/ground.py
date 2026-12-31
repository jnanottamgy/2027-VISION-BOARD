"""the rubber track surface, as a seamless see-through tile so the ground colour can change under it"""
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
rng=np.random.default_rng(27); S=480; cell=5.6; n=int((S/cell)**2)
# jittered grid -> even granules, wrapped so the tile is seamless
g=int(S/cell); xs,ys=np.meshgrid(np.arange(g),np.arange(g)); P=np.stack([xs,ys],-1).reshape(-1,2)+rng.uniform(-.46,.46,(g*g,2))+.5; P=P%g*(S/g)
sz=rng.uniform(.75,1.25,len(P)); Q=np.concatenate([P+[dx*S,dy*S] for dx in(-1,0,1) for dy in(-1,0,1)]); idx=np.tile(np.arange(len(P)),9)
yy,xx=np.mgrid[0:S,0:S]; d,i=cKDTree(Q).query(np.stack([xx,yy],-1).reshape(-1,2)+.5,k=2)
f1,f2=d[:,0].reshape(S,S),d[:,1].reshape(S,S); own=idx[i[:,0]].reshape(S,S)
h=np.clip((f2-f1)/cell,0,.55)**.7*sz[own]
gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0)
nrm=np.stack([-gx*1.5,-gy*1.5,np.ones_like(h)],-1); nrm/=np.linalg.norm(nrm,axis=-1,keepdims=True)
L=np.array([-.52,-.50,.69]); shade=np.clip((nrm*L).sum(-1),0,None)/L[2]
tone=rng.normal(1,.10,len(P))[own]; pit=np.clip((f2-f1)/2.1,0,1)*.13+.87
r=shade*tone*pit; r=r/r.mean(); r=1+(r-1)*.46
a=np.where(r<1,1-r,(r-1)*.42); a=np.clip(a,0,.6)
im=np.zeros((S,S,4)); im[...,:3]=np.where((r<1)[...,None],np.array([60,4,0]),255); im[...,3]=a*255
Image.fromarray(im.astype(np.uint8)).save('../img/track.webp',quality=15,alpha_quality=25,method=6)
