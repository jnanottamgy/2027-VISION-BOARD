from kit import *
def build():
    gold=mat('gold','#f2b632',rough=.24,metal=1,bump=dict(kind='noise',scale=1.6,strength=.12,dist=.05)); dk=mat('goldd','#c98a14',rough=.5,metal=1); en=mat('enamel','#1a45d6',rough=.12,coat=1)
    R=5.2; lathe([(0,0),(R-.15,0),(R,.12),(R,.62),(R-.1,.74),(R-.45,.76),(R-.55,.62),(R-1.6,.62),(R-1.66,.72),(R-1.8,.72),(R-1.86,.5),(0,.5)],160,gold,'medal')
    lathe([(0,.505),(R-1.88,.505)],120,en,'enamel'); lathe([(R-1.64,.632),(R-.57,.632)],140,mat('enamel2','#0d1430',rough=.15,coat=1),'enamel2')
    text('226',"SpecialGothicExpandedOne.ttf",2.55,.34,.05,gold,0,.42,.48); text('KM',"SpecialGothicExpandedOne.ttf",1.15,.3,.04,gold,0,-1.32,.48)
    s='IRONMAN  2027  JNANOTTAM  '; N=len(s); r=R-1.08
    for i,ch in enumerate(s):
        if ch==' ': continue
        a=math.radians(90+62)-2*math.pi*i/N; o=text(ch,"SpecialGothicExpandedOne.ttf",.84,.2,.03,gold,0,0,.6); o.data.transform(Matrix.Translation((r*math.cos(a),r*math.sin(a),0))@Matrix.Rotation(a-math.pi/2,4,'Z'))
    slab(rrect(5.0,1.7,.3,6,0,R+.62),.12,.6,gold,.12,holes=[rrect(4.2,.8,.2,4,0,R+.72)])
    rb=tex_mat('ribbon','ribbon.png',rough=.6,sheen=.4,bump=dict(kind='wave',scale=5,strength=.15,dist=.02))
    y0=R+.75
    l=[(-1.6,y0,.35),(-1.75,y0+2,.4),(-2.6,y0+6,.3),(-3.8,y0+11,.25),(-4.6,y0+14.2,.25)]; r=[(1.6,y0,.55),(1.75,y0+2,.75),(2.6,y0+6,.6),(3.8,y0+11,.3),(4.6,y0+14.2,.25)]
    def rib(P,flip=False):
        o=ribbon(smooth_open(P,10),3.5,.09,rb,uv=True)
        if flip:
            for l_ in o.data.uv_layers['UV'].data: l_.uv=(1-l_.uv[0],1-l_.uv[1])
        return o
    rib(l); rib(r,True)
    rib([(-4.6,y0+14.0,.3),(-4.9,y0+15.4,.45),(-3.6,y0+16.7,.5),(0,y0+17.3,.45),(3.6,y0+16.7,.5),(4.9,y0+15.4,.45),(4.6,y0+14.0,.34)])
    return dict(w=16.5,h=32,cy=9.6)
