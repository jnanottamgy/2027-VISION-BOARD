from kit import *
def build():
    brass=mat('brass','#e0a13a',rough=.27,metal=1,bump=dict(kind='voronoi',scale=1.15,strength=.32,dist=.14)); ins=mat('brassin','#d99a34',rough=.33,metal=1,bump=dict(kind='voronoi',scale=.9,strength=.22,dist=.12))
    zc=2.55
    out=smooth_open([(0,0),(3.4,.05),(5.6,.7),(7.4,2.4),(8.1,4.6),(7.95,6.5),(7.7,7.6)],8); inn=smooth_open([(7.2,7.6),(7.45,6.4),(7.55,4.6),(6.9,2.7),(5.2,1.25),(3.2,.6),(0,.5)],8)
    lathe([(r,z+zc) for r,z in out]+[(7.62,7.78+zc),(7.3,7.78+zc),(7.2,7.6+zc)],160,brass,'bowl',60); lathe([(r,z+zc) for r,z in inn],160,ins,'bowlin',60)
    for r in(1.1,1.5,3.0,3.3): lathe([(r-.05,.56+zc+(.12 if r>2 else 0)),(r,.62+zc+(.12 if r>2 else 0)),(r+.05,.56+zc+(.12 if r>2 else 0))],96,mat('ln','#8a5a14',rough=.5,metal=1))
    # square brocade cushion, dented where the bowl sits
    silk=tex_mat('silk','cushion.png',rough=.5,sheen=.9,bump=dict(kind='noise',scale=3,strength=.12,dist=.05)); A=11.4; n=120; V=[];F=[]
    def hz(x,y):
        u,v=abs(x)/A,abs(y)/A; e=max(0,(1-u**3.2)*(1-v**3.2))**.42; r=math.hypot(x,y); d=1.5*math.exp(-(r/6.4)**6)
        th=math.atan2(y,x); w=.10*math.cos(th*26)*math.exp(-((r-8.2)/1.7)**2)+.12*noise.noise(Vector((x*.35,y*.35,2)))
        return .9+3.1*e-d+w*e
    for j in range(n+1):
        for i in range(n+1):
            x=-A+2*A*i/n; y=-A+2*A*j/n; k=1-.085*(1-abs(y/A)**2)*abs(x/A)**6; k2=1-.085*(1-abs(x/A)**2)*abs(y/A)**6; V.append((x*k,y*k2,hz(x,y)))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    o=mesh('cushion',V,F,silk,80); planar_uv(o,-A,-A,2*A,2*A); o2=mesh('under',[(x,y,1.8-z) for x,y,z in V],[tuple(reversed(f)) for f in F],mat('silk2','#102a86',rough=.6,sheen=.6),80)
    rim=[V[i] for i in range(n+1)]+[V[(j)*(n+1)+n] for j in range(1,n+1)]+[V[n*(n+1)+i] for i in range(n-1,-1,-1)]+[V[j*(n+1)] for j in range(n-1,0,-1)]
    tube([(x,y,.9) for x,y,z in rim],.24,mat('pipe','#f2b632',rough=.4,metal=.6),closed=True)
    b=objs(); wood=mat('wood','#8a4a22',rough=.42,coat=.35,bump=dict(kind='noise',scale=.8,strength=.3,dist=.05,stretch=(1,8,8))); su=mat('suede','#f1e3c8',rough=1,sheen=.7,bump=dict(kind='noise',scale=9,strength=.3,dist=.05))
    o=lathe([(0,0),(.75,.05),(.95,.3),(.9,4),(.78,8.2),(0,8.2)],48,wood,deg=50); o2=lathe([(0,8.0),(1.15,8.0),(1.32,8.3),(1.38,12),(1.3,16.3),(1.0,16.75),(0,16.8)],48,su,deg=50); o3=lathe([(.95,1.2),(1.0,1.3),(.95,1.4)],48,brass)
    for q in(o,o2,o3): turn(q,'X',-90); move(q,14.6,-8.4,1.38)
    return dict(w=28.5,h=24,cx=2.2,cy=.6,m=9.5)
