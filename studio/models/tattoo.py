from kit import *
def build():
    # flash sheet
    W,H=25,12.4; n=40; V=[];F=[]
    for j in range(n+1):
        for i in range(n+1): x=-W/2+W*i/n; y=-H/2+H*j/n; V.append((x,y,.12+.30*max(0,(x+y-13)/6)**2+.05*noise.noise(Vector((x*.2,y*.2,4)))))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    o=mesh('sheet',V,F,tex_mat('flash','flash.png',rough=.75,alpha=True),70); planar_uv(o,-W/2,-H/2,W,H); move(o,0,-6.6,0)
    # coil machine lying on its side, needle to the left
    b=objs(); br=mat('tbrass','#e0a13a',rough=.25,metal=1); st=mat('tst','#e3e7eb',rough=.2,metal=1); blk=mat('tblk','#17181c',rough=.4,coat=.5); cb=mat('coil','#1a45d6',rough=.35,coat=.6,bump=dict(kind='wave',scale=6,strength=.5,dist=.05,stretch=(1,1,1))); pk=mat('coil2','#ff2d78',rough=.35,coat=.6)
    fr=smooth_closed([(2.2,-2.6),(5.4,-2.6),(9.2,-2.5),(9.9,-1.9),(10.0,.6),(9.9,3.0),(9.2,3.7),(8.4,3.4),(8.3,1.4),(8.2,-1.0),(7.4,-1.35),(4.0,-1.35),(3.2,-.9),(2.9,.6),(2.0,1.1),(1.1,.7),(.9,-.9),(1.2,-2.1)],8)
    slab(fr,.55,1.75,br,.22)
    for x,m in((4.55,cb),(6.75,cb)):
        o=lathe([(0,-1.25),(.95,-1.25),(.95,2.0),(0,2.0)],56,m); turn(o,'X',-90); move(o,x,0,1.15)
        for y in(-1.3,2.0): o=lathe([(0,0),(1.12,0),(1.12,.2),(0,.2)],48,pk); turn(o,'X',-90); move(o,x,y,1.15)
        o=lathe([(0,0),(.42,0),(.42,.35),(0,.35)],32,st); turn(o,'X',-90); move(o,x,2.2,1.15)
    slab(rrect(6.4,.42,.1,3,4.4,2.86),.6,1.7,st,.08); slab(rrect(3.2,.16,.05,2,7.9,3.22),.75,1.55,st,.03)
    ribbon(smooth_open([(6.6,3.1,1.15),(5.4,3.6,1.15),(4.6,4.15,1.15)],8),.9,.08,st,flat=False)
    o=lathe([(0,0),(.26,0),(.26,1.9),(.62,1.9),(.62,2.7),(0,2.7)],36,br); turn(o,'X',-90); move(o,4.55,3.9,1.15); 
    ribbon(smooth_open([(9.4,3.4,1.15),(9.2,4.7,1.15),(7.6,5.2,1.15),(5.2,5.15,1.15)],8),.95,.34,br,flat=False)
    # tube, grip and needle run left
    def bar(x0,x1,r0,r1,m,seg=40): o=lathe([(0,0),(r0,0),(r1,x0-x1),(0,x0-x1)],seg,m); turn(o,'Y',-90); return move(o,x0,-1.75,1.15)
    slab(rrect(1.7,1.9,.3,5,1.6,-1.75),.45,1.9,br,.16); bar(2.6,-3.0,.36,.36,st)
    o=lathe([(0,0),(.8,0),(1.05,.25)]+[(1.05+.07*(k%2),.4+k*.17) for k in range(24)]+[(1.0,4.7),(.62,5.0),(0,5.0)],44,blk,deg=25); turn(o,'Y',-90); move(o,-2.9,-1.75,1.15)
    bar(-7.8,-10.4,.36,.30,st); bar(-10.4,-11.6,.30,.13,st); bar(-11.5,-12.5,.05,.03,st,12)
    ribbon(smooth_open([(-2.4,-1.6,1.55),(.5,-.9,1.75),(2.6,1.4,1.85),(3.0,2.75,1.8)],10),.09,.09,st)
    group(new_since(b),1.2,5.2,0)
    for (x,y),c in zip(((-10.1,8.5),(-6.6,8.5),(-3.1,8.5)),('#ff2d4f','#ffc21a','#1a45d6')):
        cap=mat('cap'+c,'#fdfdfb',rough=.3,coat=.5); lathe([(0,0),(1.0,0),(1.28,1.55),(1.55,1.6),(1.55,1.75),(1.14,1.75),(1.1,1.3),(0,1.3)],56,cap,cx=x,cy=y); lathe([(0,1.42),(1.12,1.42)],48,mat('ink'+c,c,rough=.04,coat=1),cx=x,cy=y)
    return dict(w=25.6,h=24,cy=-.6,m=4)
