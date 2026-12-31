from kit import *
def one(y):
    b=objs(); rub=mat('hex','#1b1c20',rough=.62,bump=dict(kind='noise',scale=7,strength=.2,dist=.05)); ch=mat('chrome','#eceff2',rough=.2,metal=1,bump=dict(kind='voronoi',scale=6,strength=.35,dist=.03,rand=0)); ring=mat('dring','#dcff2e',rough=.4)
    hx=[(4.5*math.cos(math.radians(a)),4.5*math.sin(math.radians(a))) for a in range(0,360,60)]
    zc=4.5*math.cos(math.radians(30))
    for s in(-1,1):
        o=slab(hx,0,5.2,rub,.55); turn(o,'Z',30); turn(o,'Y',90); move(o,s*(6.4)+(0 if s>0 else -5.2),0,zc)
        o=cyl(2.5,0,.5,m=ring,bev=.1); turn(o,'Y',90); move(o,s*6.15-.25,0,zc)
    prof=[(1.25,-6.2),(1.32,-5),(1.5,-2.5),(1.58,0),(1.5,2.5),(1.32,5),(1.25,6.2)]; o=lathe([(0,-6.2)]+prof+[(0,6.2)],48,ch,deg=80); turn(o,'Y',90); move(o,0,0,zc)
    for s in(-1,1): 
        t=text('10',"SpecialGothicExpandedOne.ttf",2.0,.16,.03,mat('dt','#f4f4f1',rough=.5),0,0,0); move(t,s*9.0,0,2*zc-.06)
    group(new_since(b),0,y)
def build(): one(5.4); one(-5.4); return dict(w=23.4,h=19.4,cy=1.2,m=8.5)
