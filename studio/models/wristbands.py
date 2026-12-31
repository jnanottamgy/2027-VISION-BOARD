from kit import *
def build():
    for i,(t,c,ph) in enumerate((('parties','#fdfdfb',0),('concerts','#111318',1.4),('people','#dcff2e',2.6))):
        y=4.6-i*4.6; n=60; L=23; o=ribbon([(-L/2+L*k/n,y+.05*math.sin(k*.1+ph),.2+.14*(1+math.sin(ph+k/n*7))) for k in range(n+1)],2.5,.09,tex_mat(t,f'wrist-{t}.png',rough=.75,sheen=.4,bump=dict(kind='wave',scale=7,strength=.2,dist=.02)),uv=True)
        lk=mat('lock'+t,c,rough=.3,coat=.6); o=slab(rrect(1.25,3.0,.3,6,L/2-3.0,y),.12,.98,lk,.24); 
        o=slab(rrect(.3,2.0,.12,4,L/2-3.0,y),.95,1.02,mat('ls'+t,'#7b828c',rough=.5),.02)
    return dict(w=24,h=13,m=2.6)
