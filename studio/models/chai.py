from kit import *
def glass(x,y):
    b=objs(); g=mat('glass','#ffffff',rough=.02,trans=1,ior=1.48,spec=.5); N=96; H=7.6
    def ring(r,z,fl): return [((r*(1+fl*.055*math.cos(12*2*math.pi*i/N)))*math.cos(2*math.pi*i/N),(r*(1+fl*.055*math.cos(12*2*math.pi*i/N)))*math.sin(2*math.pi*i/N),z) for i in range(N)]
    O=[(2.15,0,.6),(2.3,.15,1),(2.42,.8,1),(2.72,3.0,1),(2.95,4.5,.9),(3.05,4.9,0),(3.1,5.1,0),(3.28,7.4,0),(3.26,7.6,0)]; I=[(3.02,7.6,0),(3.0,7.4,0),(2.78,5.0,0),(2.46,3.0,0),(2.1,1.0,0),(1.6,.8,0),(.02,.8,0)]
    loft([ring(*o) for o in O]+[ring(*o) for o in I],g,'gl',cap=True,deg=30)
    t=mat('teab','#a8642c',rough=.35,sss=.4,sss_r=(1,.5,.2)); lathe([(0,.84),(1.58,.84),(2.06,1.04),(2.42,3.0),(2.72,5.0),(2.88,6.35),(0,6.35)],72,t,deg=50)
    o=lathe([(0,6.37),(2.6,6.37),(2.84,6.42)],72,tex_mat('teat','tea.png',rough=.22,coat=.4)); planar_uv(o,-2.9,-2.9,5.8,5.8); group(new_since(b),x,y,.55)
def build():
    st=mat('tray','#dfe3e8',rough=.24,metal=1,aniso=.6,bump=dict(kind='noise',scale=.5,strength=.05,dist=.05)); lathe([(0,.25),(11.4,.25),(12.0,.4),(12.5,1.2),(12.75,1.75),(13.1,1.85),(13.25,1.7),(13.2,1.5),(12.9,1.2),(12.3,.1),(11.6,0),(0,0)],180,st,'tray')
    for r in(9.9,10.3): lathe([(r-.09,.25),(r,.34),(r+.09,.25)],140,st)
    for x,y in((-5.2,4.6),(5.2,4.6),(-5.2,-4.6),(5.2,-4.6)): glass(x,y)
    for i,(y,z) in enumerate(((0.0,.27),)):
        for k in range(3):
            w,h=5.6,3.5; P=[(x*(1+.018*math.cos(j*2.1)),yy*(1+.03*math.cos(j*2.1))) for j,(x,yy) in enumerate(rrect(w,h,.5,10))]; o=slab(P,z+k*.62,z+k*.62+.58,tex_mat('bis','biscuit.png',rough=.85,bump=dict(kind='noise',scale=5,strength=.3,dist=.05)),.12); planar_uv(o,-w/2,-h/2,w,h); move(o,k*.18-.18,y+(.12 if k==1 else 0),0)
    return dict(w=26.6,h=27,cy=.6,m=8.5)
