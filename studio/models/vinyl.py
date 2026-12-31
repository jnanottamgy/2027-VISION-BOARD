from kit import *
def groove_mat(n,r=.24,col='#0b0b0d'):
    m=mat(n,col,rough=r,spec=.7,aniso=.92); nt=m.node_tree; tg=nt.nodes.new('ShaderNodeTangent'); tg.direction_type='RADIAL'; tg.axis='Z'; nt.links.new(tg.outputs[0],nt.nodes['Principled BSDF'].inputs['Tangent']); return m
def build():
    S=31.4; x=-7.2; slab(rrect(S,S,.12,2,x,0),.0,.42,mat('card','#0d1a5e',rough=.5),.05); decal('sleeve.png',S-.02,S-.02,.432,x,0,'art',rough=.32,coat=.45); 
    b=objs(); R=15; rim=mat('rim','#0a0a0c',rough=.12,spec=.7); gap=mat('gap','#141417',rough=.10,spec=.9)
    lathe([(5.0,.12),(5.0,.34),(R-.5,.34),(R-.12,.31),(R,.22),(R-.12,.12)],220,rim,'disc',deg=30)
    bands=[14.35,12.55,10.95,9.25,7.65,6.05]
    for i in range(5):
        a,bb=bands[i]-.13,bands[i+1]+.05; lathe([(bb,.345),(bb+.03,.352),(a-.03,.352),(a,.345)],220,groove_mat(f'g{i}',.20+.035*(i%2)),f'band{i}',deg=20)
    o=lathe([(.38,.36),(5.0,.36)],160,tex_mat('lab','label.png',rough=.55)); planar_uv(o,-5,-5,10,10); lathe([(.36,.1),(.36,.37),(.44,.37)],40,mat('hole','#c43a20',rough=.9))
    o=lathe([(0,.05),(.37,.05)],32,mat('holef','#5a1408',rough=1)); group(new_since(b),12.6,0,.06)
    # sleeve mouth sits over the record
    slab([(x+S/2-.0,-S/2+.05),(x+S/2+.03,-S/2+.05),(x+S/2+.03,S/2-.05),(x+S/2-.0,S/2-.05)],.38,.6,mat('lip','#0a1240',rough=.6),.0)
    return dict(w=51,h=31.6,cx=2.3,m=3)
