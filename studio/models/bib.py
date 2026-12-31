from kit import *
def steel(): return bpy.data.materials.get('steel') or mat('steel','#d9dce0',rough=.18,metal=1)
def pin(x,y,z,rz=0,s=1):
    b=objs(); st=steel()
    up=[(-1.55,.27,0)]+[(-1.55+3.1*t,.27+.05*math.sin(math.pi*t),0) for t in (.2,.4,.6,.8)]+[(1.5,.24,0)]
    coil=[(1.72+.27*math.cos(math.radians(a)),.27*math.sin(math.radians(a)),0.03+.06*(140-a)/500) for a in range(140,-361+140-20,-20)]
    lo=[(1.45,-.25,.02)]+[(1.45-3.0*t,-.25-.02*math.sin(math.pi*t),0.0) for t in (.25,.5,.75)]+[(-1.6,-.2,0)]
    tube(up+coil+lo,.062,st,res=5,name='pin')
    slab(smooth_closed([(-2.15,.0),(-2.0,.38),(-1.55,.44),(-1.3,.34),(-1.3,-.3),(-1.55,-.4),(-2.0,-.34)],6),-.13,.15,st,.09,name='pinhead')
    return group(new_since(b),x,y,z,rz,s)
def build():
    W,H=24,18; nx,ny=180,136; V=[];F=[]
    def z(x,y):
        a=.16*noise.noise(Vector((x*.13,y*.13,3.1)))+.07*noise.noise(Vector((x*.31+4,y*.27,1.7)))
        r=abs(noise.noise(Vector((x*.20+9,y*.24,5.5)))); c=-.10*math.exp(-r*16)
        r2=abs(noise.noise(Vector((x*.17-3,y*.19+7,8.5)))); c+=-.07*math.exp(-r2*20)
        e=.55*max(0,(x+y-15.5)/6)**2+.42*max(0,(-x-y-15.8)/6)**2
        return .34+a+c+e
    for j in range(ny+1):
        for i in range(nx+1):
            x=-W/2+W*i/nx; y=-H/2+H*j/ny; V.append((x,y,z(x,y)))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    m=tex_mat('bib','bib.png',rough=.62,alpha=True,spec=.35)
    o=mesh('bib',V,F,m,smooth=70); planar_uv(o,-W/2,-H/2,W,H)
    for sx,sy,r in((-1,1,0),(1,1,180),(-1,-1,0),(1,-1,180)):
        px,py=sx*(W/2-1.15),sy*(H/2-1.18); pin(px-sx*.12,py,z(px,py)+.13,r+(7 if sx*sy>0 else -6),.76)
    return dict(w=27,h=20.6)
