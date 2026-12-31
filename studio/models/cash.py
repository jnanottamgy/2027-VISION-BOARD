from kit import *
def bundle(x,y,rz,seed):
    rnd=random.Random(seed); b=objs(); W,H,T=15,6.6,1.55; n=22; edge=mat('edge','#c9ccbb',rough=.8); edge2=mat('edge2','#aeb3a3',rough=.8); top=tex_mat('note','note.png',rough=.7)
    for i in range(n):
        z=T*i/n; o=slab(rrect(W-.05,H-.05,.12,2),z,z+T/n*.86,(edge if i%3 else edge2),.0); o.data.transform(Matrix.Translation((rnd.uniform(-.09,.09),rnd.uniform(-.07,.07),0))@Matrix.Rotation(math.radians(rnd.uniform(-.35,.35)),4,'Z'))
    V=[];F=[];nx,ny=40,12
    for j in range(ny+1):
        for i in range(nx+1): x_,y_=-W/2+W*i/nx,-H/2+H*j/ny; V.append((x_,y_,T+.02+.035*noise.noise(Vector((x_*.3+seed,y_*.4,0)))))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    o=mesh('top',V,F,top,60); planar_uv(o,-W/2,-H/2,W,H)
    bw=5.9; slab(rrect(bw,H+.16,.1,3),-.0,T+.10,mat('band','#fdfdfb',rough=.7),.06); decal('band.png',bw-.04,H+.02,T+.112,0,0,'bandt',rough=.7)
    group(new_since(b),x,y,0,rz)
def build(): bundle(0,3.9,0,3); bundle(0,-3.9,0,11); return dict(w=15.4,h=14.8,m=3.2)
