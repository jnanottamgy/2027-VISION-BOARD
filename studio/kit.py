"""Studio for the 2027 board: units are centimetres, camera looks down, sun from top-left."""
import bpy, bmesh, math, os, sys, random, json
import numpy as np
from mathutils import Vector, Matrix, noise
HERE=os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{HERE}/out',exist_ok=True)
TILT=math.radians(16)
TRACK=(0xC4,0x3A,0x20)

def srgb(c):
    if isinstance(c,str):
        c=c.lstrip('#'); c=''.join(ch*2 for ch in c) if len(c)==3 else c; c=tuple(int(c[i:i+2],16) for i in (0,2,4))
    return tuple(((v/255)/12.92 if v/255<=0.04045 else (((v/255)+0.055)/1.055)**2.4) for v in c)

# ---------- scene
def reset(samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples
    s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.adaptive_min_samples=12; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=10; s.cycles.transmission_bounces=10; s.cycles.transparent_max_bounces=12
    s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.cycles.sample_clamp_indirect=6
    s.render.film_transparent=True
    s.view_settings.view_transform='Khronos PBR Neutral'
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.render.threads_mode='FIXED'; s.render.threads=4
    world(s); sun(s); floor(s); cam(s)
    return s

def sky_image():
    p=os.path.join(HERE,'tex','sky.hdr.npy')
    H,W=512,1024
    if os.path.exists(p): px=np.load(p)
    else:
        rng=np.random.default_rng(7)
        el=(np.arange(H)+.5)/H*math.pi-math.pi/2; az=(np.arange(W)+.5)/W*2*math.pi
        E,A=np.meshgrid(el,az,indexing='ij')
        d=np.stack([np.cos(E)*np.cos(A),np.cos(E)*np.sin(A),np.sin(E)],-1)
        z=np.clip(d[...,2],0,1)[...,None]
        hor=np.array([.92,.95,1.0])*.95; zen=np.array([.20,.42,.86])*.8
        col=hor*(1-z**.55)+zen*z**.55
        # clouds: fbm on the sky dome projected to a plane so they sit overhead
        u=d[...,0]/(np.abs(d[...,2])+.35)*1.7; v=d[...,1]/(np.abs(d[...,2])+.35)*1.7
        f=np.zeros_like(u); amp=.5; fr=1.0
        for o in range(6):
            ph=rng.uniform(0,6.28,(7,)); an=rng.uniform(0,6.28,(7,))
            n=sum(np.sin(fr*(u*math.cos(an[k])+v*math.sin(an[k]))*(1.3+.35*k)+ph[k]+1.6*np.sin(fr*.7*(v*math.cos(an[k])-u*math.sin(an[k]))+ph[(k+2)%7])) for k in range(7))/7
            f+=amp*n; amp*=.55; fr*=1.95
        c=np.clip((f+.02)/.22,0,1); c=c*c*(3-2*c)
        c=(c*(d[...,2]>0))[...,None]
        col=col*(1-c)+np.array([1.0,.98,.96])*1.55*c
        g=np.array(srgb(TRACK))*.95
        col=np.where(d[...,2:3]>0,col,g)
        px=np.concatenate([col,np.ones((H,W,1))],-1).astype(np.float32); np.save(p,px)
    img=bpy.data.images.new('sky',W,H,float_buffer=True); img.colorspace_settings.name='Linear Rec.709'
    img.pixels.foreach_set(px.ravel()); img.update(); return img

def studio_image():
    # what metal and glass see: a bright overhead scrim, a big softbox top-left, darker bands for shape
    H,W=256,512; el=(np.arange(H)+.5)/H*math.pi-math.pi/2; az=(np.arange(W)+.5)/W*2*math.pi-math.pi
    E,A=np.meshgrid(el,az,indexing='ij'); e=np.degrees(E)
    sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    base=np.array([.50,.60,.78])[None,None]*(1-sm(5,55,e))[...,None]+np.array([.60,.66,.74])[None,None]*sm(5,55,e)[...,None]
    base=base*(1-.62*(sm(18,26,e)*(1-sm(38,50,e))))[...,None]
    # azimuth: +x is 0. softbox toward -x,+y (135 deg)
    d=np.abs((np.degrees(A)-135+180)%360-180); box=(1-sm(38,50,d))*sm(44,50,e)*(1-sm(74,79,e)); base=base+box[...,None]*np.array([2.3,2.25,2.15])
    d2=np.abs((np.degrees(A)+40+180)%360-180); strip=(1-sm(20,27,d2))*sm(50,54,e)*(1-sm(66,70,e)); base=base+strip[...,None]*np.array([.75,.8,.9])
    base=np.where((e<0)[...,None],np.array(srgb(TRACK))*.9,base); px=np.concatenate([base,np.ones((H,W,1))],-1).astype(np.float32)
    img=bpy.data.images.new('studio',W,H,float_buffer=True); img.colorspace_settings.name='Linear Rec.709'; img.pixels.foreach_set(px.ravel()); img.update(); return img

SKY=.62
def world(s):
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; K=nt.links.new
    bg=nt.nodes['Background']; t=N('ShaderNodeTexEnvironment'); t.image=sky_image(); K(t.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=SKY
    b2=N('ShaderNodeBackground'); t2=N('ShaderNodeTexEnvironment'); t2.image=studio_image(); K(t2.outputs['Color'],b2.inputs['Color']); b2.inputs['Strength'].default_value=1.0
    lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); K(lp.outputs['Is Glossy Ray'],mx.inputs[0]); K(bg.outputs[0],mx.inputs[1]); K(b2.outputs[0],mx.inputs[2]); K(mx.outputs[0],nt.nodes['World Output'].inputs['Surface'])

SUN_DIR=Vector((.62,-.60,-.86)).normalized()
def sun(s,E=3.35):
    l=bpy.data.lights.new('sun','SUN'); l.energy=E; l.angle=math.radians(1.6); l.color=(1.0,.955,.89)
    o=bpy.data.objects.new('sun',l); o.rotation_euler=SUN_DIR.to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)

def floor(s):
    bpy.ops.mesh.primitive_plane_add(size=900,location=(0,0,0)); f=bpy.context.object; f.name='FLOOR'
    f.data.materials.append(mat('floor',TRACK,rough=.95,spec=.1)); return f

def cam(s):
    c=bpy.data.cameras.new('cam'); c.type='ORTHO'; c.clip_end=2000
    o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); s.camera=o
    o.rotation_euler=(TILT,0,0)

def aim(cx,cy,w,h,ppc):
    """frame w x h cm (in the image plane) centred on floor point cx,cy"""
    s=bpy.context.scene; o=s.camera; D=600
    o.location=(cx,cy-math.sin(TILT)*D,math.cos(TILT)*D)
    s.render.resolution_x=int(round(w*ppc)); s.render.resolution_y=int(round(h*ppc)); s.render.resolution_percentage=100
    o.data.ortho_scale=max(w,h)

def objs(): return [o for o in bpy.context.scene.objects if o.type in('MESH','CURVE','FONT') and o.name!='FLOOR']

def shoot(name,w,h,cx=0,cy=0,ppc=24,samples=48,shadow=True,beauty=False):
    s=bpy.context.scene; f=bpy.data.objects['FLOOR']; aim(cx,cy,w,h,ppc); s.cycles.samples=samples
    if beauty:
        f.is_shadow_catcher=False; f.visible_camera=True; s.render.filepath=f'{HERE}/out/{name}.beauty.png'; bpy.ops.render.render(write_still=True); return
    f.is_shadow_catcher=False; f.visible_camera=False
    s.render.filepath=f'{HERE}/out/{name}.obj.png'; bpy.ops.render.render(write_still=True)
    if shadow:
        f.visible_camera=True; f.is_shadow_catcher=True
        for o in objs(): o.visible_camera=False
        pc=ppc*.42; aim(cx,cy,w,h,pc); s.cycles.samples=40
        s.render.filepath=f'{HERE}/out/{name}.shd.png'; bpy.ops.render.render(write_still=True)
        for o in objs(): o.visible_camera=True
        f.is_shadow_catcher=False
    json.dump(dict(w=w,h=h,cx=cx,cy=cy,ppc=ppc),open(f'{HERE}/out/{name}.json','w'))

# ---------- materials
def mat(name,color=(255,255,255),rough=.5,metal=0,spec=.5,coat=0,coat_rough=.05,trans=0,ior=1.45,sheen=0,emit=None,emit_s=0,alpha=1,sss=0,sss_r=(1,.4,.2),film=0,aniso=0,bump=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*srgb(color),1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['Specular IOR Level'].default_value=spec; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=coat_rough
    I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Sheen Weight'].default_value=sheen; I['Alpha'].default_value=alpha
    I['Anisotropic'].default_value=aniso
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=sss_r; I['Subsurface Scale'].default_value=.5
    if film: I['Thin Film Thickness'].default_value=film
    if emit is not None: I['Emission Color'].default_value=(*srgb(emit),1); I['Emission Strength'].default_value=emit_s
    if bump: add_bump(m,**bump)
    return m

def add_bump(m,kind='noise',scale=2.0,strength=.3,dist=.05,detail=4,stretch=None,rand=1):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector'])
    if stretch: mp.inputs['Scale'].default_value=stretch
    if kind=='noise': t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; out=t.outputs[0]
    elif kind=='voronoi': t=nt.nodes.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value=scale; t.inputs['Randomness'].default_value=rand; out=t.outputs['Distance']
    elif kind=='wave': t=nt.nodes.new('ShaderNodeTexWave'); t.inputs['Scale'].default_value=scale; out=t.outputs[0]
    elif kind=='rings': t=nt.nodes.new('ShaderNodeTexWave'); t.wave_type='RINGS'; t.rings_direction='Z'; t.inputs['Scale'].default_value=scale; out=t.outputs[0]
    nt.links.new(mp.outputs[0],t.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
    nt.links.new(out,bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return m

def image(path):
    p=path if os.path.isabs(path) else f'{HERE}/tex/{path}'
    return bpy.data.images.load(p,check_existing=True)

def tex_mat(name,path,rough=.5,emit=0,coat=0,metal=0,alpha=False,spec=.5,sheen=0,bump=None,**k):
    m=mat(name,(255,255,255),rough=rough,coat=coat,metal=metal,spec=spec,sheen=sheen,**k); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=image(path); t.interpolation='Cubic'; t.extension='EXTEND'
    nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    if emit:
        nt.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
        b.inputs['Base Color'].default_value=(0,0,0,1)
        for l in list(nt.links):
            if l.to_socket==b.inputs['Base Color']: nt.links.remove(l)
    if alpha: nt.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
    if bump: add_bump(m,**bump)
    return m

# ---------- geometry
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,verts,faces,m=None,smooth=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.validate(); me.update()
    o=link(bpy.data.objects.new(name,me))
    if m: me.materials.append(m)
    if smooth is not None: shade(o,smooth)
    return o
def shade(o,deg=35):
    me=o.data
    if not len(me.polygons): return o
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(deg)); me.update(); return o
def bake(o):
    """apply modifiers / convert curve to mesh"""
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
    n=bpy.data.objects.new(o.name,me); n.matrix_world=o.matrix_world.copy(); link(n)
    old=o.data; bpy.data.objects.remove(o); return n
def apply_xf(o):
    o.data.transform(o.matrix_basis); o.matrix_basis=Matrix(); return o
def at(o,x=0,y=0,z=0,rz=0,rx=0,ry=0,s=1):
    o.location=(x,y,z); o.rotation_euler=(math.radians(rx),math.radians(ry),math.radians(rz)); o.scale=(s,s,s) if not isinstance(s,tuple) else s; return o
def mod(o,kind,**k):
    m=o.modifiers.new(kind,kind)
    for a,v in k.items(): setattr(m,a,v)
    return o
def bevel(o,w=.1,seg=3,deg=30): return mod(o,'BEVEL',width=w,segments=seg,limit_method='ANGLE',angle_limit=math.radians(deg))

def rrect(w,h,r,seg=10,cx=0,cy=0):
    r=min(r,w/2-1e-4,h/2-1e-4); P=[]
    for (sx,sy,a0) in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(seg+1):
            a=math.radians(a0+90*i/seg); P.append((cx+sx*(w/2-r)+r*math.cos(a),cy+sy*(h/2-r)+r*math.sin(a)))
    return P
def circle(r,seg=64,cx=0,cy=0,ry=None): return [(cx+r*math.cos(2*math.pi*i/seg),cy+(ry or r)*math.sin(2*math.pi*i/seg)) for i in range(seg)]
def superell(a,b,n=3,seg=72,cx=0,cy=0):
    P=[]
    for i in range(seg):
        t=2*math.pi*i/seg; c,s=math.cos(t),math.sin(t)
        P.append((cx+a*math.copysign(abs(c)**(2/n),c),cy+b*math.copysign(abs(s)**(2/n),s)))
    return P
def smooth_closed(pts,seg=12):
    """catmull-rom through closed control points"""
    n=len(pts); P=[]
    for i in range(n):
        p0,p1,p2,p3=[np.array(pts[(i+k-1)%n],float) for k in range(4)]
        for j in range(seg):
            t=j/seg; P.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
    return P
def smooth_open(pts,seg=12):
    n=len(pts); P=[]
    for i in range(n-1):
        p0=np.array(pts[max(i-1,0)],float); p1=np.array(pts[i],float); p2=np.array(pts[i+1],float); p3=np.array(pts[min(i+2,n-1)],float)
        for j in range(seg):
            t=j/seg; P.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
    P.append(tuple(pts[-1])); return P

def slab(outline,z0,z1,m=None,bev=.08,holes=(),name='slab',seg=3,deg=40):
    """extruded outline with rounded edges, true outer size kept"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.resolution_u=1
    d=z1-z0; b=min(bev,d/2-1e-3); cu.extrude=d/2-b; cu.bevel_depth=b; cu.bevel_resolution=seg; cu.offset=-b
    for ol in (outline,*holes):
        sp=cu.splines.new('POLY'); sp.points.add(len(ol)-1); sp.use_cyclic_u=True
        for i,p in enumerate(ol): sp.points[i].co=(p[0],p[1],0,1)
    o=link(bpy.data.objects.new(name,cu)); o.location=(0,0,(z0+z1)/2); bpy.context.view_layer.update(); o=bake(o); apply_xf(o)
    o.data.materials.clear()
    if m: o.data.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return shade(o,deg)

def tube(pts,r,m=None,closed=False,res=6,name='tube',radii=None,spline='POLY'):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=closed
    for i,p in enumerate(pts): sp.points[i].co=(p[0],p[1],p[2] if len(p)>2 else 0,1); sp.points[i].radius=radii[i] if radii else 1
    o=link(bpy.data.objects.new(name,cu)); bpy.context.view_layer.update(); o=bake(o); o.data.materials.clear()
    if m: o.data.materials.append(m)
    return shade(o,50)

def ribbon(pts,w,t,m=None,closed=False,up=(0,0,1),name='ribbon',flat=True,uv=False):
    """flat band following pts. flat=True lies on the floor, False stands on edge"""
    P=[np.array(p,float) for p in pts]; n=len(P); V=[];F=[]; up=np.array(up,float); L=[0]
    for i in range(n):
        a=P[(i-1)%n] if (closed or i>0) else P[i]; b=P[(i+1)%n] if (closed or i<n-1) else P[i]
        T=b-a; T/=np.linalg.norm(T)+1e-9; S=np.cross(up,T); S/=np.linalg.norm(S)+1e-9; N=np.cross(T,S)
        if not flat: S,N=N,-S
        for (u,v) in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)): V.append(P[i]+S*w*u+N*t*v)
        if i: L.append(L[-1]+np.linalg.norm(P[i]-P[i-1]))
    rng=range(n if closed else n-1)
    for i in rng:
        j=(i+1)%n
        for k in range(4): F.append((i*4+k,i*4+(k+1)%4,j*4+(k+1)%4,j*4+k))
    if not closed: F.append((3,2,1,0)); F.append(tuple((n-1)*4+k for k in range(4)))
    o=mesh(name,V,F,m)
    if uv:
        ul=o.data.uv_layers.new(name='UV').data; tot=L[-1]
        for p in o.data.polygons:
            for li in p.loop_indices:
                vi=o.data.loops[li].vertex_index; ul[li].uv=(L[vi//4]/tot,0.0 if vi%4 in(0,3) else 1.0)
    bmn(o); return shade(o,40)
def bmn(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()

def lathe(prof,seg=128,m=None,name='lathe',deg=35,cx=0,cy=0):
    V=[];F=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for (r,z) in prof: V.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): F.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
    o=mesh(name,V,F,m); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return shade(o,deg)

def loft(rings,m=None,name='loft',cap=True,closed=True,deg=60):
    n=len(rings[0]); V=[p for r in rings for p in r]; F=[]
    for i in range(len(rings)-1):
        for k in range(n if closed else n-1):
            k2=(k+1)%n; F.append((i*n+k,i*n+k2,(i+1)*n+k2,(i+1)*n+k))
    if cap: F.append(tuple(reversed(range(n)))); F.append(tuple((len(rings)-1)*n+k for k in range(n)))
    o=mesh(name,V,F,m); bmn(o); return shade(o,deg)

def ball(r,loc=(0,0,0),scale=(1,1,1),m=None,seg=48,name='ball'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc); o=bpy.context.object; o.scale=scale; o.name=name
    if m: o.data.materials.append(m)
    return shade(o,60)
def cyl(r,z0,z1,cx=0,cy=0,m=None,bev=.05,seg=64,name='cyl'): return slab(circle(r,seg,cx,cy),z0,z1,m,bev,name=name)
def rod(a,b,r,m=None,seg=32,name='rod'): return tube([a,b],r,m,res=max(4,seg//8),name=name)

def planar_uv(o,x0,y0,w,h,rot=0):
    me=o.data
    for l in [l.name for l in me.uv_layers if l.name!='UV']: me.uv_layers.remove(me.uv_layers[l])
    lay=me.uv_layers.get('UV') or me.uv_layers.new(name='UV'); lay.active=True; lay.active_render=True; ul=lay.data
    for li,l in enumerate(me.loops):
        v=me.vertices[l.vertex_index].co; u,vv=(v.x-x0)/w,(v.y-y0)/h
        if rot==90: u,vv=vv,1-u
        ul[li].uv=(u,vv)
    return o
def decal(path,w,h,z,cx=0,cy=0,name='decal',rough=.45,alpha=True,**k):
    o=mesh(name,[(cx-w/2,cy-h/2,z),(cx+w/2,cy-h/2,z),(cx+w/2,cy+h/2,z),(cx-w/2,cy+h/2,z)],[(0,1,2,3)],tex_mat(name,path,rough=rough,alpha=alpha,**k))
    planar_uv(o,cx-w/2,cy-h/2,w,h); return o
def text(s,font,size,depth=.1,bev=.02,m=None,x=0,y=0,z=0,align='CENTER',name='text',res=6,track=1,off=None):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=s; cu.font=bpy.data.fonts.load(f'{HERE}/fonts/{font}',check_existing=True); cu.size=size
    cu.extrude=max(depth/2-bev,0); cu.bevel_depth=bev; cu.bevel_resolution=3; cu.align_x=align; cu.align_y='CENTER'; cu.resolution_u=res; cu.space_character=track; cu.offset=-bev*.5 if off is None else off
    o=link(bpy.data.objects.new(name,cu)); bpy.context.view_layer.update(); o=bake(o); o.data.materials.clear()
    if m: o.data.materials.append(m)
    o.data.transform(Matrix.Translation((x,y,z+depth/2))); return shade(o,35)
def boolean(o,cutter,op='DIFFERENCE',solver='EXACT',remove=True):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cutter; m.operation=op; m.solver=solver
    try: m.material_mode='TRANSFER'
    except Exception: pass
    bpy.context.view_layer.update(); n=bake(o)
    if remove: bpy.data.objects.remove(cutter)
    return n
def group(os_,x=0,y=0,z=0,rz=0,s=1):
    bpy.context.view_layer.update()
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(s,4)
    for o in os_: o.matrix_world=M@o.matrix_world
    bpy.context.view_layer.update(); return os_
def new_since(before): return [o for o in objs() if o not in before]
def raycaster(o):
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get(); t=BVHTree.FromObject(o,dg); inv=o.matrix_world.inverted(); mw=o.matrix_world.copy()
    def f(x,y,zt=200):
        h=t.ray_cast(inv@Vector((x,y,zt)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
        return (mw@h[0]).z if h[0] else None
    return f
def turn(o,axis,deg): o.data.transform(Matrix.Rotation(math.radians(deg),4,axis)); return o
def move(o,x=0,y=0,z=0): o.data.transform(Matrix.Translation((x,y,z))); return o

def party_env():
    """coloured panels for the mirror ball to pick up"""
    w=bpy.context.scene.world; nt=w.node_tree; H,W=128,256; rng=np.random.default_rng(12); px=np.zeros((H,W,4),np.float32); px[...,3]=1; px[...,:3]=(.20,.24,.34)
    pal=[(1.5,1.5,1.55),(1.5,1.5,1.55),(1.2,.10,.38),(.06,.20,1.25),(.95,1.25,.06),(.10,.85,1.3),(1.4,.55,.08),(.02,.03,.06),(.02,.03,.06),(.55,.6,.7)]
    for r in range(11):
        for c in range(22):
            k=pal[rng.integers(len(pal))]; y0=int(r*H/11); x0=int(c*W/22); px[y0:y0+int(H/11)-rng.integers(0,4),x0:x0+int(W/22)-rng.integers(0,4),:3]=k
    img=bpy.data.images.new('party',W,H,float_buffer=True); img.colorspace_settings.name='Linear Rec.709'; img.pixels.foreach_set(px.ravel()); img.update()
    for n in nt.nodes:
        if n.type=='TEX_ENVIRONMENT' and n.image.name.startswith('studio'): n.image=img; n.interpolation='Closest'
    bpy.data.objects['FLOOR'].visible_glossy=False
