from kit import *
def build():
    W,H=7.6,15.9; slab(rrect(W,H,1.25,16),0,.86,mat('ti','#c8c4bd',rough=.3,metal=1),.2); slab(rrect(W-.22,H-.22,1.16,16),.82,.9,mat('pg','#050608',rough=.05,coat=1),.05)
    o=mesh('scr',[(x,y,.905) for x,y in rrect(W-.62,H-.62,.95,14)],[tuple(range(60))],tex_mat('scr','phone.png',rough=.08,emit=1.0,coat=.5)); planar_uv(o,-(W-.62)/2,-(H-.62)/2,W-.62,H-.62)
    slab(rrect(1.9,.52,.26,8,0,H/2-.95),.90,.915,mat('isl','#050608',rough=.1),.003)
    bt=mat('btn','#b9b5ae',rough=.3,metal=1); slab(rrect(.22,1.7,.1,3,W/2+.03,2.4),.25,.6,bt,.05); slab(rrect(.22,1.0,.1,3,-W/2-.03,3.6),.25,.6,bt,.05); slab(rrect(.22,1.0,.1,3,-W/2-.03,2.2),.25,.6,bt,.05)
    return dict(w=W,h=H)
