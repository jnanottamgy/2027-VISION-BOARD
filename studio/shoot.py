import sys,importlib,time,os
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.join(os.path.dirname(os.path.abspath(__file__)),'models')]
import kit
def run(name,ppc,samples,beauty,arg=None):
    t=time.time(); kit.reset(samples); mod=importlib.import_module(name.split(':')[0]); d=mod.build(*( [name.split(':')[1]] if ':' in name else []))
    n=name.replace(':','-'); m=d.get('m',4.5)
    # room for the shadow on the right and below
    w,h=d['w']+m*1.5,d['h']+m*1.5; cx,cy=d.get('cx',0)+m*.25,d.get('cy',0)-m*.25
    kit.shoot(n,w,h,cx,cy,ppc,samples,beauty=beauty); print(f'== {n} {time.time()-t:.1f}s polys',sum(len(o.data.polygons) for o in kit.objs()),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]; ppc=float(a[0]); smp=int(a[1]); bt=a[2]=='b'
    for n in a[3:]: run(n,ppc,smp,bt)
