from kit import *
def build():
    pg=mat('pages','#f3efe2',rough=.85,bump=dict(kind='wave',scale=9,strength=.5,dist=.03,stretch=(0,0,3)))
    def bk(x,t,c):
        W,H,T=17,24,2.6; slab(rrect(W,H,.35,4,x,0),0,.22,mat('c'+t,c,rough=.45,coat=.3),.05); slab(rrect(W,H,.35,4,x,0),T-.22,T,mat('c2'+t,c,rough=.45,coat=.3),.05); slab(rrect(W-.7,H-.7,.1,2,x+.1,0),.2,T-.2,pg,.01); slab(rrect(.35,H,.1,3,x-W/2+.17,0),.05,T-.03,mat('sp'+t,c,rough=.45,coat=.3),.05); decal(f'book-{t}.png',W-.05,H-.05,T+.012,x,0,'d'+t,rough=.42,coat=.35)
    bk(-8.8,'ms','#1a45d6'); bk(8.8,'mba','#fdfdfb')
    b=objs(); blk=mat('felt','#16171b',rough=.85,sheen=.7,bump=dict(kind='noise',scale=11,strength=.2,dist=.03)); 
    o=slab(rrect(19.5,19.5,.5,5),4.6,5.15,blk,.14); lathe([(0,4.7),(7.2,4.7),(7.6,2.7),(0,2.7)],64,blk)
    g=mat('tas','#ffc21a',rough=.55,sheen=.7,bump=dict(kind='wave',scale=5,strength=.5,dist=.03)); cyl(.75,5.1,5.55,0,0,blk,.18,32)
    # tassel cord across the board, then hanging off the edge
    cord=smooth_open([(0,0,5.6),(3.2,-1.0,5.35),(6.4,-3.0,5.33),(9.3,-4.7,5.36),(10.3,-5.5,5.05),(10.7,-6.6,4.0)],10); tube(cord,.19,g); cyl(.52,3.0,3.05,10.8,-7.1,g,.01,16)
    ball(.55,(10.8,-7.1,3.75),(1,1.15,.9),g,24)
    for i in range(46):
        a=random.Random(i).uniform(-1,1); q=random.Random(i+99).uniform(0,1); tube(smooth_open([(10.8+a*.35,-7.4,3.7+q*.3),(10.85+a*.75,-9.4,3.1+q*.45),(10.9+a*1.0,-12.1-q*.5,2.85+q*.4)],5),.085,g,res=2)
    group(new_since(b),0,8.2,0,45)
    return dict(w=36,h=35,cy=5.4,m=6)
