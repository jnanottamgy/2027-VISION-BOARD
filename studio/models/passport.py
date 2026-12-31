from kit import *
def build():
    pp=mat('ppg','#f1ecdf',rough=.8)
    for i,(y,z) in enumerate(((3.35,.0),(-3.35,.0))):
        W,H=19,8.14; V=[];F=[];n=30
        for j in range(n+1):
            for k in (0,1): x=-W/2+W*j/n; V.append((x,(-H/2 if k==0 else H/2),.10+.22*max(0,(x-2)/8)**2))
        for j in range(n): F.append((j*2,j*2+2,j*2+3,j*2+1))
        o=mesh('bp',V,F,tex_mat(f'bp{i}',f'pass-{i+1}.png',rough=.5),80); planar_uv(o,-W/2,-H/2,W,H); move(o,6.9,y*1.27,z)
    x=-8.2; nav=mat('nav','#16235c',rough=.55,bump=dict(kind='noise',scale=22,strength=.25,dist=.02)); slab(rrect(11.2,15.9,.9,8,x,0),.15,.28,nav,.05); slab(rrect(10.9,15.6,.8,8,x,0),.27,.78,pp,.02); slab(rrect(11.2,15.9,.9,8,x,0),.76,.94,nav,.07); decal('passport.png',11.0,15.65,.95,x,0,'pc',rough=.42)
    return dict(w=30.5,h=17,cx=1.2,m=3)
