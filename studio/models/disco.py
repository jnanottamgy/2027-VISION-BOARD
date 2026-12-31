from kit import *
def build():
    R=9; b=objs(); core=mat('core','#2a2d33',rough=.6); mir=mat('mir','#f7f9fc',rough=.035,metal=1); ball(R-.12,(0,0,0),(1,1,1),core,64); rnd=random.Random(5); V=[];F=[]; rows=25
    for r in range(rows):
        ph=math.pi*(r+.5)/rows-math.pi/2; c=math.cos(ph); n=max(5,round(2*math.pi*R*c/1.14)); dp=math.pi/rows*.93/2; da=math.pi/n*.92
        for k in range(n):
            a=2*math.pi*k/n+r*.37; N=Vector((math.cos(a)*c,math.sin(a)*c,math.sin(ph))); T=Vector((-math.sin(a),math.cos(a),0)); B=N.cross(T); N2=(N+T*rnd.gauss(0,.035)+B*rnd.gauss(0,.035)).normalized(); T2=(T-N2*T.dot(N2)).normalized(); B2=N2.cross(T2); P=N*R; h=R*dp; w=R*c*math.sin(da) if c>.12 else R*c*math.sin(da); i=len(V)
            V+=[P-T2*w-B2*h,P+T2*w-B2*h,P+T2*w+B2*h,P-T2*w+B2*h]; F.append((i,i+1,i+2,i+3))
    o=mesh('tiles',V,F,mir); 
    ch=mat('cap','#dfe3e8',rough=.2,metal=1); lathe([(0,R-.35),(1.5,R-.35),(1.5,R+.35),(1.3,R+.55),(0,R+.55)],48,ch); o=tube([(.75*math.cos(t),0,.75*math.sin(t)+R+1.1) for t in np.linspace(0,2*math.pi,28)[:-1]],.13,ch,closed=True)
    party_env()
    M=Matrix.Translation((0,0,R))@Matrix.Rotation(math.radians(-24),4,'Y')@Matrix.Rotation(math.radians(-34),4,'X')
    for q in new_since(b): q.matrix_world=M@q.matrix_world
    return dict(w=20,h=22,cy=3.2,m=16)
