from kit import *
def build():
    W,H=31,21.4; al=mat('alu','#c9ced6',rough=.36,metal=.85); blk=mat('blk','#0a0b0e',rough=.18,coat=1); key=mat('key','#17191e',rough=.55); vk=mat('vkey','#dcff2e',rough=.5)
    g=.35
    slab(rrect(W,H,1.3),0,1.35,al,.3).data.transform(Matrix.Translation((0,-H/2-g,0)))
    b=objs(); slab(rrect(W,H,1.3),0,.95,al,.25); slab(rrect(W-.5,H-.5,1.1),.93,1.02,blk,.04); decal('laptop.png',W-1.5,(W-1.5)*1500/2400,1.03,0,.55,'screen',rough=.12,emit=1.0,coat=.6); cyl(.12,1.02,1.04,0,H/2-.55,mat('camd','#223',rough=.1),.005,16)
    group(new_since(b),0,H/2+g)
    slab(rrect(24,1.0,.4),.2,1.15,mat('hinge','#5b6069',rough=.4,metal=.8),.3)
    kw,kh=28,11.4; x0,y0=-kw/2,-1.4-g; u=kw/15; r=kh/5.55
    slab(rrect(kw+.5,kh+.45,.5,6,0,y0-kh/2),1.33,1.36,mat('well','#a9afb8',rough=.5,metal=.8),.01)
    def k(cx,row,w=1,m=key,hh=1): slab(rrect(w*u-.24,r*hh-.24,.2,3,x0+cx*u,y0-(row+.55)*r),1.35,1.56,m,.06,seg=2)
    for i in range(13): k(i+.5,.5)
    k(14,.5,2); k(.75,1.5,1.5); [k(2+i,1.5) for i in range(12)]; k(14.25,1.5,1.5); k(.875,2.5,1.75); [k(2.25+i,2.5) for i in range(11)]; k(13.875,2.5,2.25,vk); k(1.125,3.5,2.25); [k(2.75+i,3.5) for i in range(10)]; k(13.625,3.5,2.75)
    x=0
    for w in(1.25,1.25,1.25,6.25,1.25,1.25,1.25,1.25): k(x+w/2,4.5,w); x+=w
    for i in range(15): slab(rrect(u-.24,r*.42,.14,3,x0+(i+.5)*u,y0-.27*r),1.35,1.52,key,.05,seg=2)
    decal('keys.png',kw,kh,1.566,0,y0-kh/2,'legends',rough=.6)
    slab(rrect(11.5,6.0,.5,6,0,-H-g+3.75),1.345,1.375,mat('pad','#b9bec7',rough=.28,metal=.7,coat=.4),.02)
    return dict(w=W,h=2*H+1)
