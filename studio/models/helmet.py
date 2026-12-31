from kit import *
def build():
    A,B,C=10.2,14.4,13.0; n=2.25
    def surf(sc,nu=140,nv=70,m=None,name='shell'):
        V=[];F=[]
        for j in range(nv+1):
            ph=math.pi/2*j/nv
            for i in range(nu):
                t=2*math.pi*i/nu; c,s=math.cos(t),math.sin(t); cp,sp=math.cos(ph),math.sin(ph)
                r=abs(cp)**(2/2.6); x=math.copysign(abs(c)**(2/n),c)*r; y=math.copysign(abs(s)**(2/n),s)*r; z=sp**(2/2.3)
                yy=y*B*(1+.03*y); taper=1-.10*max(0,y)-.16*max(0,-y)**2; V.append((x*A*taper*sc,yy*sc,1.2+z*C*(1+.05*y)*sc))
        for j in range(nv):
            for i in range(nu): a=j*nu+i; b=j*nu+(i+1)%nu; F.append((a,b,b+nu,a+nu))
        o=mesh(name,V,F,m); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-3); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    shellm=tex_mat('shell','helmet.png',rough=.16,coat=1); eps=mat('eps','#15161a',rough=.9,bump=dict(kind='voronoi',scale=3,strength=.5,dist=.08))
    o=surf(1,m=shellm); o.data.materials.append(eps)
    mod(o,'SOLIDIFY',thickness=1.5,offset=-1,material_offset_rim=1,material_offset=1); bpy.context.view_layer.update(); o=bake(o)
    def tear(cx,cy,w,l,rot,k=.62):
        P=[]
        for i in range(48):
            t=2*math.pi*i/48; c,s=math.cos(t),math.sin(t); ww=w/2*(1-(1-k)*(.5-.5*s)); x=math.copysign(abs(c)**.75,c)*ww; y=math.copysign(abs(s)**.85,s)*l/2
            a=math.radians(rot); P.append((cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a)))
        return P
    V=[(0,9.2,2.5,5.6,0),(0,1.8,2.2,6.6,0),(0,-6.6,1.9,7.0,0)]
    for s in(-1,1): V+=[(s*3.55,7.4,2.0,7.2,s*7),(s*3.75,-1.0,2.05,7.4,s*-2),(s*3.1,-9.0,1.6,5.8,s*-11),(s*6.75,4.2,1.5,7.2,s*10),(s*6.55,-4.6,1.45,6.6,s*-9)]
    cs=[slab(tear(*v),-2,24,eps,.0,name='v') for v in V]
    bpy.ops.object.select_all(action='DESELECT')
    for c in cs: c.select_set(True)
    bpy.context.view_layer.objects.active=cs[0]; bpy.ops.object.join(); c=bpy.context.object
    o=boolean(o,c); shade(o,38); planar_uv(o,-11,-15,22,30)
    bevel(o,.11,3,48)
    surf(.80,90,40,eps,'inner'); 
    pad=mat('pad','#1a45d6',rough=.95,sheen=.6)
    for y in(5.6,-2.2): ribbon([(x,y+.015*x*x*(1 if y>0 else -1),1.2+C*.80*(1-abs(x/8.6)**2.3)**(1/2.3)*.985+.1) for x in np.linspace(-6.6,6.6,40)],1.5,.35,pad)
    st=mat('strap','#141518',rough=.8,bump=dict(kind='wave',scale=2.2,strength=.3,dist=.03))
    for s in(-1,1):
        ribbon(smooth_open([(s*8.8,3.8,2.2),(s*10.4,2.4,1.1),(s*11.2,-.6,.35),(s*11.0,-3.6,.2)],8),1.3,.12,st); ribbon(smooth_open([(s*8.6,-5.0,2.2),(s*10.1,-4.8,.9),(s*11.0,-3.6,.32)],8),1.2,.12,st)
        ribbon(smooth_open([(s*11.0,-3.4,.32),(s*11.35,-6.0,.16),(s*10.6,-8.6,.16)],8),1.2,.12,st); slab(rrect(1.9,1.9,.35,6,s*11.0,-3.7),.1,.75,mat('buckle','#0c0d0f',rough=.35),.15)
        slab(rrect(1.7,2.3,.4,6,s*10.5,-9.4),.05,.7,mat('buckle2','#0c0d0f',rough=.35),.15)
    return dict(w=25.5,h=33,cy=2.6,m=12)
