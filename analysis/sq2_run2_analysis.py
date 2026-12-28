import json, sys, statistics as st
from math import comb
def mcn(b,c):
    n=b+c
    if n==0: return 1.0
    k=min(b,c); p=2*sum(comb(n,i) for i in range(k+1))/2**n
    return min(1.0,p)
def holm(ps):
    o=sorted(range(len(ps)),key=lambda i:ps[i]); m=len(ps); adj=[0]*m; run=0
    for r,i in enumerate(o):
        run=max(run,min(1,(m-r)*ps[i])); adj[i]=run
    return adj
load=lambda p:{(x['person'],x['cell_m'],x['variant']):x for x in map(json.loads,open(p))}
t=load(sys.argv[1]); r1=load(sys.argv[2])
cells=[250.0,500.0,1000.0]
print('PRIMARY original vs control (thinking)')
ps=[];rows=[]
for c in cells:
    keys=[k for k in t if k[1]==c and k[2]=='original']
    b=sum(t[k]['hit'] and not t[(k[0],c,'control')]['hit'] for k in keys)
    cc=sum(not t[k]['hit'] and t[(k[0],c,'control')]['hit'] for k in keys)
    ps.append(mcn(b,cc)); rows.append((c,b,cc))
for (c,b,cc),p,a in zip(rows,ps,holm(ps)): print(f'{c:.0f}: orig-only {b} ctrl-only {cc} p={p:.4f} holm={a:.4f}')
print('totals: orig hits',sum(t[k]['hit'] for k in t if k[2]=='original'),'ctrl hits',sum(t[k]['hit'] for k in t if k[2]=='control'),'of',sum(1 for k in t if k[2]=='original'))
print('SECONDARY thinking vs run-1 Qwen3 (original)')
for c in cells:
    keys=[k for k in t if k[1]==c and k[2]=='original']
    a=sum(t[k]['hit'] for k in keys); b0=sum(r1[k]['hit'] for k in keys)
    b=sum(t[k]['hit'] and not r1[k]['hit'] for k in keys); cc=sum(not t[k]['hit'] and r1[k]['hit'] for k in keys)
    print(f'{c:.0f}: think {a}/39 run1 {b0}/39 think-only {b} run1-only {cc} p={mcn(b,cc):.4f}; base {sum(t[k]["baseline_hit"] for k in keys)}')
for v in ['original','control']:
  for c in cells:
    keys=[k for k in t if k[1]==c and k[2]==v]
    assert all(t[k]['baseline_hit']==r1[k]['baseline_hit'] for k in keys)
print('baseline identical to run 1: OK')
tt=[x['think_tokens'] for x in t.values()]; forced=[x for x in t.values() if not x['think_closed']]
print('forced',len(forced),'/',len(t), f'{100*len(forced)/len(t):.1f}%','forced hits',sum(x['hit'] for x in forced))
print('think tokens median',st.median(tt),'mean',round(st.mean(tt)),'min',min(tt),'max',max(tt),'q1,q3',st.quantiles(tt,n=4))
lat=[x['latency_s'] for x in t.values()]; print('latency mean',round(st.mean(lat)),'median',round(st.median(lat)),'total h',round(sum(lat)/3600,1))
h=[x['think_tokens'] for x in t.values() if x['hit']]; m=[x['think_tokens'] for x in t.values() if not x['hit']]
print('think median hit',st.median(h),'miss',st.median(m))
print('run1 qwen totals orig',sum(r1[k]['hit'] for k in t if k[2]=='original'),'ctrl',sum(r1[k]['hit'] for k in t if k[2]=='control'))
print('parsed',sum(x['pred'] is not None and len(x['pred'])==2 for x in t.values()))
