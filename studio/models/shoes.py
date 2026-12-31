from kit import *
OUT=[(0,-14.3),(2.7,-13.4),(3.95,-10.8),(3.85,-6.8),(3.95,-2),(4.8,2.6),(5.25,6.2),(4.6,9.9),(2.5,13.1),(-.5,14.4),(-3.0,13.2),(-4.6,10.0),(-5.0,6.2),(-4.2,2.0),(-3.35,-2.5),(-3.4,-6.8),(-3.75,-10.8),(-2.7,-13.4)]
def interp(y,T):
    T=sorted(T); 
    ys=[t[0] for t in T]; vs=[t[1] for t in T]
    return float(np.interp(y,ys,vs))
def smoothT(T,n=8):
    P=smooth_open(sorted(T),n); return P
def shoe():
    b=objs(); ol=smooth_closed(OUT,10)
    rub=mat('rubber','#141517',rough=.55); foam=mat('foam','#ffffff',rough=.55,sss=.15,bump=dict(kind='noise',scale=14,strength=.12,dist=.05))
    def rz(y): return 1.35*max(0,(y-6)/8.4)**2+.5*max(0,(-10.5-y)/3.8)**2
    def ring(sc,z,dy=0): return [(x*sc,(y)*(1-(1-sc)*.45)+dy,z+rz(y)) for x,y in ol]
    loft([ring(.93,0),ring(.97,.12),ring(.985,.45)],rub,'outsole')
    loft([ring(.985,.45),ring(1.045,.95),ring(1.075,1.7),ring(1.055,2.45),ring(1.01,2.95),ring(.95,3.1)],foam,'midsole')
    # groove line on the foam
    tube([(x*1.079,y*1.035,1.75+rz(y)) for x,y in ol],.07,mat('line','#1a45d6',rough=.5),closed=True,name='foamline')
    # upper as a swept superellipse section
    L=[p for p in ol]; ys=np.linspace(-13.9,13.95,150)
    def edges(y):
        xs=[]
        for i in range(len(L)):
            (x0,y0),(x1,y1)=L[i],L[(i+1)%len(L)]
            if (y0-y)*(y1-y)<=0 and abs(y1-y0)>1e-9: xs.append(x0+(x1-x0)*(y-y0)/(y1-y0))
        return (min(xs),max(xs)) if len(xs)>1 else (0,0)
    HT=smooth_open([(-13.95,2.6),(-13.4,5.0),(-12.4,6.5),(-10,6.6),(-7,6.3),(-4,6.6),(-1.6,6.5),(2,5.1),(5.5,3.9),(9,3.1),(11.6,2.5),(13.2,1.6),(13.98,.35)],10)
    hx=[p[0] for p in HT]; hy=[p[1] for p in HT]
    rings=[]; N=64
    for y in ys:
        xl,xr=edges(y); cx=(xl+xr)/2; w=max((xr-xl)/2-.12,.05); h=float(np.interp(y,hx,hy)); z0=2.75+rz(y); n=2.35 if y>-1 else 2.7
        R=[]
        for k in range(N+1):
            t=math.pi*k/N; c,s=math.cos(t),math.sin(t); R.append((cx+w*math.copysign(abs(c)**(2/n),c),y,z0+h*abs(s)**(2/n)))
        rings.append(R)
    up=tex_mat('upper','shoe.png',rough=.75,sheen=.25,bump=dict(kind='voronoi',scale=4.5,strength=.35,dist=.04))
    o=loft(rings,up,'upper',cap=True,closed=True,deg=80); ray=raycaster(o)
    # opening
    cxo,cyo,a,bb=.02,-7.5,2.42,5.15
    dark=mat('lining','#101114',rough=.9,sheen=.5)
    def el(sc,z,n=2.25): return [(p[0],p[1],z) for p in superell(a*sc,bb*sc,n,64,cxo,cyo)]
    cut=loft([el(.86,4.6),el(.95,5.4),el(1.0,7),el(1.02,16)],dark,'cut')
    edge=[(p[0],p[1],(ray(p[0],p[1]) or 8)) for p in superell(a,bb,2.25,72,cxo,cyo)]
    planar_uv(o,-6,-15,12,30); o=boolean(o,cut); shade(o,60)
    if not o.data.uv_layers: planar_uv(o,-6,-15,12,30)
    planar_uv(o,-6,-15,12,30)
    tube([(x,y,z-.05) for x,y,z in edge],.44,mat('collar','#17181c',rough=.85,sheen=.6,bump=dict(kind='noise',scale=9,strength=.25,dist=.04)),closed=True,name='collar')
    # insole print
    slab(superell(a*.86,bb*.86,2.25,48,cxo,cyo),4.55,4.75,mat('insole','#1a45d6',rough=.9),.05)
    # tongue
    tg=mat('tongue','#f4f4f1',rough=.8,sheen=.3,bump=dict(kind='voronoi',scale=6,strength=.3,dist=.03)); R=[]
    for i in range(30):
        t=i/29; y=6.2-11.0*t; zc=(ray(0,max(y,-2.2)) or 9)+.10+(1.9*max(0,(t-.72)/.28)**1.3); w=1.05+.95*t; 
        if t>.93: w*=math.sqrt(max(0,1-((t-.93)/.075)**2))*.45+.55
        R.append([(x*w,y,zc-.42*abs(x)**2.2*w*.55+(.32 if s else 0)) for x,s in ((-1,0),(-1,1),(-.5,1),(0,1),(.5,1),(1,1),(1,0))])
    loft(R,tg,'tongue',deg=60)
    # laces
    lc=mat('lace','#111214',rough=.8,bump=dict(kind='wave',scale=3,strength=.4,dist=.03)); ey=mat('eyelet','#1a45d6',rough=.4)
    rows=[5.3,3.95,2.6,1.25,-.1,-1.45]; X=lambda i:1.42+.1*i
    def zat(x,y): return (ray(x,y) or 8)
    for i,y in enumerate(rows):
        for s in(-1,1): 
            x=s*X(i); z=zat(x,y); cyl(.27,z-.1,z+.17,x,y,ey,.05,24)
    def lace(p,q,lift): 
        pts=[]
        for k in range(13):
            t=k/12; x=p[0]+(q[0]-p[0])*t; y=p[1]+(q[1]-p[1])*t; pts.append((x,y,max(zat(x,y),zat(0,y)-.1*0)+.42+lift*math.sin(math.pi*t)))
        ribbon(pts,.56,.16,lc)
    lace((-X(0),rows[0]),(X(0),rows[0]),.05)
    for i in range(5):
        lace((-X(i),rows[i]),(X(i+1),rows[i+1]),.12); lace((X(i),rows[i]),(-X(i+1),rows[i+1]),.24)
    ky=-2.05; kz=zat(0,-1.8)+1.0
    for s in(-1,1):
        lace((s*X(5),rows[5]),(0,ky),.1)
        P=smooth_open([(0,ky,kz),(s*1.5,ky+.9,kz+.55),(s*3.2,ky+1.5,kz-.1),(s*4.35,ky+.8,kz-1.6),(s*3.9,ky-.5,kz-1.5),(s*2.1,ky-.55,kz+.15),(0,ky-.05,kz+.12)],8); ribbon(P,.5,.15,lc)
        P=smooth_open([(0,ky,kz+.1),(s*.9,ky-1.2,kz+.45),(s*2.4,ky-2.1,kz-.1),(s*3.5,ky-3.5,kz-1.6),(s*4.0,ky-4.4,kz-2.6)],8); ribbon(P,.46,.14,lc)
    ball(.52,(0,ky,kz+.15),(1,.8,.6),lc,24)
    # heel pull tab
    P=smooth_open([(0,-12.2,8.6),(0,-13.0,9.6),(0,-14.1,9.3),(0,-14.5,7.6)],8); ribbon(P,1.5,.18,mat('tab','#dcff2e',rough=.7))
    return new_since(b)
def build():
    r=shoe(); l=[]
    for o in r:
        n=o.copy(); n.data=o.data.copy(); link(n); n.data.transform(Matrix.Scale(-1,4,(1,0,0))); n.data.flip_normals(); l.append(n)
    group(r,6.1,0); group(l,-6.1,0)
    return dict(w=23.5,h=32,cy=2,m=9.5)
