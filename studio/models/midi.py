from kit import *
def build():
    W,H=36,20; body=mat('body','#f6f5f1',rough=.38,coat=.25); dk=mat('dk','#15161a',rough=.5); slab(rrect(W,H,1.3,10),0,2.1,body,.45)
    kw=33.4/15; y0=-H/2+.75; kl=9.2; slab(rrect(33.7,kl+.5,.3,4,0,y0+kl/2),2.06,2.12,dk,.01); wk=mat('wk','#fffefb',rough=.22,coat=.8); bk=mat('bk','#101114',rough=.28,coat=.6); hit={4:'#dcff2e',8:'#ff2d78',11:'#1a45d6'}
    for i in range(15): slab(rrect(kw-.13,kl,.22,4,-33.4/2+(i+.5)*kw,y0+kl/2),2.0,2.72,(mat('hk%d'%i,hit[i],rough=.25,coat=.8) if i in hit else wk),.13)
    for i in range(14):
        if i%7 in(0,1,3,4,5): slab(rrect(1.28,5.6,.18,4,-33.4/2+(i+1)*kw,y0+kl-2.75),2.6,3.55,bk,.2)
    cols=['#ff2d78','#ff7a2e','#ffc21a','#dcff2e','#17c98a','#19b7f0','#2f5bff','#a04bff']
    for k in range(8): slab(rrect(2.75,2.75,.42,6,4.2+(k%4)*3.45,3.3+(1-k//4)*3.4),2.05,2.62,mat('pad%d'%k,cols[k],rough=.5,emit=cols[k],emit_s=.35),.2)
    kn=mat('kn','#1b1c21',rough=.45); ind=mat('ind','#ffffff',rough=.4)
    for k in range(8):
        x,y=-6.9+(k%4)*2.62,3.4+(1-k//4)*3.3; lathe([(0,3.75),(.82,3.75),(.92,3.62),(1.0,2.1),(0,2.1)],40,kn,cx=x,cy=y); a=math.radians([140,60,100,20,200,90,45,120][k]); tube([(x+.25*math.cos(a),y+.25*math.sin(a),3.77),(x+.78*math.cos(a),y+.78*math.sin(a),3.77)],.075,ind)
    slab(rrect(5.4,2.6,.35,6,-13.0,6.75),2.05,2.18,mat('oled','#07080c',rough=.08,coat=1),.05); o=text('1 of 5',"SpecialGothicExpandedOne.ttf",1.22,.03,.004,mat('ol','#dcff2e',emit='#dcff2e',emit_s=1.0),-13.0,6.75,2.18)
    lathe([(0,3.5),(.75,3.45),(1.05,3.2),(.8,2.6),(.6,2.1)],40,kn,cx=-11.6,cy=3.5); 
    for j,c in enumerate(('#ff2d78','#17c98a')): cyl(.55,2.05,2.4,-14.9,4.25-j*1.5,mat('b%d'%j,c,rough=.4,emit=c,emit_s=.3),.1,28)
    return dict(w=W,h=H+1,cy=.5,m=4)
