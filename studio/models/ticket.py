from kit import *
def build(i='1'):
    k=int(i); W,H=5.6,10.5; n=26; V=[];F=[]; rnd=random.Random(k*7)
    a,b=rnd.uniform(.10,.22),rnd.uniform(-.1,.1)
    for j in range(n+1):
        for i_ in range(9): x=-W/2+W*i_/8; y=-H/2+H*j/n; V.append((x,y,.16+a*(y/(H/2))**2+b*.4*(x/(W/2))*(y/(H/2))))
    for j in range(n):
        for i_ in range(8): q=j*9+i_; F.append((q,q+1,q+10,q+9))
    o=mesh('t',V,F,tex_mat('t',f'ticket-{k}.png',rough=.45,alpha=True,coat=.15),80); planar_uv(o,-W/2,-H/2,W,H); return dict(w=W,h=H,m=1.6)
