"""render a queue: each line is  object  pixels-per-cm  samples"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/models']
import shoot
Q=[l.split() for l in open(sys.argv[1]) if l.strip()]
for n,p,s in Q:
    try: shoot.run(n,float(p),int(s),False)
    except Exception as e: print('FAILED',n,repr(e),flush=True)
print('ALL DONE',flush=True)
