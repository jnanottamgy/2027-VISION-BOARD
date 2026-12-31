from kit import *
def build():
    W,H=9,13; clr=mat('plastic','#eef2f6',rough=.12,trans=.0,coat=1,alpha=.28); slab(rrect(W+.9,H+1.9,.8,8,0,.45),0,.34,mat('hold','#dfe5ea',rough=.25,coat=1),.12,holes=[rrect(1.7,.42,.2,6,0,H/2+.78)])
    decal('badge.png',W,H,.352,0,0,'card',rough=.35,coat=.8)
    st=mat('chr','#e4e8ec',rough=.18,metal=1); y=H/2+.85
    tube([(-.55,y-.1,.55),(-.55,y+1.1,.7),(.55,y+1.1,.7),(.55,y-.1,.55)],.11,st); slab(rrect(1.5,1.5,.3,6,0,y+1.7),.3,.95,st,.15); cyl(.36,.9,1.1,0,y+1.7,mat('riv','#9aa1a9',rough=.3,metal=1),.05,24)
    lan=mat('lan','#111318',rough=.7,sheen=.4,bump=dict(kind='wave',scale=4,strength=.25,dist=.02)); vol=mat('lanl','#dcff2e',rough=.6)
    y0=y+2.2
    P=[(-.35,y0,.55),(-.7,y0+1.2,.6),(-1.55,y0+3.4,.35),(-1.75,y0+7,.2),(-1.75,y0+10,.2),(-1.2,y0+11.5,.3),(0,y0+12.1,.35),(1.2,y0+11.5,.3),(1.75,y0+10,.2),(1.75,y0+7,.2),(1.55,y0+3.4,.4),(.7,y0+1.2,.75),(.35,y0,.72)]
    S=smooth_open(P,10); ribbon(S,1.35,.1,lan); ribbon([(x,y_,z+.06) for x,y_,z in S],.32,.04,vol)
    return dict(w=W+1,h=H+16,cy=7.8,m=3)
