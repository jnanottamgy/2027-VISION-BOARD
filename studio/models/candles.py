from kit import *
def build():
    F="SpecialGothicExpandedOne.ttf"; wx=mat('wax','#ff2d78',rough=.28,coat=.7,sss=.2,sss_r=(1,.3,.35)); wh=mat('waxw','#fffdf6',rough=.3,coat=.6,sss=.15); w=mat('wick','#3a3027',rough=.9); go=mat('goldw','#f2b632',rough=.28,metal=1); pl=mat('pl','#fdfdfb',rough=.35)
    for i,x in enumerate((-5.6,5.6)):
        a=text('2',F,12.6,.95,.16,wh,x,0,.25,off=.42); b=text('2',F,12.6,.45,.10,wx,x,0,1.12,off=-.10)
        rnd=random.Random(3+i); ray=raycaster(b); k=0
        for _ in range(900):
            px,py=x+rnd.uniform(-5,5),rnd.uniform(-5.4,5.4); z=ray(px,py)
            if z and z>1.5 and all((ray(px+dx,py+dy) or 0)>1.5 for dx,dy in((.28,0),(-.28,0),(0,.28),(0,-.28))): ball(.13,(px,py,z),(1,1,.45),go if k%2 else wh,12); k+=1
            if k>34: break
        tube(smooth_open([(x+.1,4.7,.75),(x+.12,5.6,.8),(x+.32,6.5,.85)],6),.13,w); tube([(x,-4.1,.62),(x,-9.0,.55)],.26,pl); lathe([(0,-1.0),(.02,-1.0),(.26,0),(0,0)],20,pl)
        o=objs()[-1]; turn(o,"X",-90); move(o,x,-9.0,.55)
    return dict(w=22.6,h=17,cy=-1.0,m=3)
