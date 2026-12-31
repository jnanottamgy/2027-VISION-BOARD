from kit import *
def build():
    slab(rrect(27,27,2.2),0,.9,mat('under','#b9bec4',rough=.4,metal=.6),.2)
    g=mat('glass','#0e1013',rough=.06,coat=1,spec=.6); slab(rrect(30,30,3.0,14),.9,1.9,g,.22)
    st=mat('elec','#e6e9ec',rough=.22,metal=1)
    for sx in(-1,1):
        for sy in(-1,1): slab(superell(3.4,4.7,2.6,56,sx*8.6,sy*6.4-3.4),1.86,1.98,st,.05)
    decal('scale.png',18.4,7.02,1.925,0,9.6,'lcd',rough=.1,emit=1.25,coat=1)
    return dict(w=30,h=30)
