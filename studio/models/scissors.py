from kit import *
def build():
    steel=mat('blade','#dfe3e8',rough=.2,metal=1,aniso=.5); hd=mat('handle','#1a45d6',rough=.32,coat=.8); soft=mat('soft','#dcff2e',rough=.6)
    # strip: a run of clips, two already cut loose
    st=tex_mat('strip','strip.png',rough=.3,coat=.5,spec=.6); H=8.4; fw=4.62
    def piece(i0,i1,x,y,rz,ph):
        n=40; L=(i1-i0)*fw; o=ribbon([(-L/2+L*t/n,0,.32+.16*math.sin(ph+t/n*4.5)) for t in range(n+1)],H,.05,st,uv=True)
        for q in o.data.uv_layers['UV'].data: q.uv=((i0+q.uv[0]*(i1-i0))/6,q.uv[1])
        group([o],x,y,0,rz)
    piece(0,4,-6.6,5.2,0,.4); piece(4,5,6.6,5.4,3,1.2); piece(5,6,12.2,5.0,-4,2)
    b=objs()
    def half(s,z):
        bl=[(-.15,-1.2),(.95,-1.0),(1.02,2.2),(.72,7.0),(.02,11.3),(-.22,11.2),(-.3,5)]; bl=[(x*s,y) for x,y in bl][::(1 if s>0 else -1)]
        slab(bl,z,z+.3,steel,.06); 
        arm=smooth_open([(.2*s,-.6,z+.3),(-.5*s,-2.4,z+.42),(-1.6*s,-4.3,.75),(-2.3*s,-5.6,.75)],8); tube(arm,.62,hd,radii=[1-.12*math.sin(i/len(arm)*3.14) for i in range(len(arm))])
        o=[(x*s*1.12,y) for x,y in smooth_closed([(-2.9,-4.7),(-4.6,-5.9),(-5.15,-8.4),(-4.3,-10.9),(-2.6,-11.9),(-1.1,-10.9),(-.75,-8.4),(-1.35,-5.7)],8)]; cx=sum(p[0] for p in o)/len(o); cy=sum(p[1] for p in o)/len(o)
        inn=[(cx+(x-cx)*.66,cy+(y-cy)*.74) for x,y in o]
        if s<0: o=o[::-1]; inn=inn[::-1]
        slab(o,.15,1.35,hd,.5,holes=[inn]); tube([(x,y,.75) for x,y in inn],.24,soft,closed=True)
    for s,z,rz in((1,.75,-13),(-1,1.08,13)):
        c=objs(); half(s,z); group(new_since(c),0,0,0,rz)
    cyl(.72,.7,1.62,0,0,mat('pivot','#f2f4f6',rough=.15,metal=1),.12); slab(rrect(.9,.16,.05,3),1.6,1.66,mat('slot','#555a62',rough=.4,metal=1),.01)
    group(new_since(b),3.05,-1.6,0,0)
    return dict(w=31.5,h=24.5,cx=-.8,cy=-1.6)
