from kit import *
def build():
    W,H=40,14.5; case=mat('case','#15161a',rough=.42,metal=.3,coat=.3); slab(rrect(W,H,1.1,8),0,3.0,case,.35); slab(rrect(W-1.6,H-1.6,.7,8),2.98,3.35,mat('bez','#212329',rough=.5),.12,holes=[rrect(W-3.4,H-3.4,.4,6)])
    slab(rrect(W-3.2,H-3.2,.4,6),2.6,3.04,mat('pan','#0b0506',rough=.09,coat=1),.02)
    bl=mat('bolt','#cfd4da',rough=.25,metal=1)
    for sx in(-1,1):
        for sy in(-1,1): x,y=sx*(W/2-.0),sy*(H/2-3.6); slab(rrect(2.6,2.4,.5,6,x+sx*.9,y),.6,1.5,case,.15); cyl(.55,1.45,1.8,x+sx*1.2,y,bl,.1,6)
    return dict(w=W+4.6,h=H,m=4)
