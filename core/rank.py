import csv,sys,math,json,statistics as st
from collections import defaultdict
def rank(rows,legacy=False):
    groups=defaultdict(lambda:defaultdict(dict))
    for r in rows:
        g=groups[r['mode']][r['engine']+'@'+r['version']]
        key=(r['source'],r['run'])
        a,b=int(r['matched']),int(r['expected'])
        t,m=float(r['elapsed_ms']),float(r['peak_summed_RSS_MiB'])
        safe,ok=(1,1) if legacy else (int(r['safe']),int(r['ok']))
        if key in g or not 0<=a<=b or b<1 or safe not in (0,1) or ok not in (0,1) or not all(math.isfinite(x) and x>0 for x in [t,m]):raise ValueError('invalid or duplicate trial')
        g[key]=(a*ok,b,t,m,safe,ok)
    if not groups:raise ValueError('empty input')
    out={}
    for mode,tools in groups.items():
        ref=next(iter(tools.values()))
        if len({k[0] for k in ref})<3 or any(d.keys()!=ref.keys() or any(d[k][1]!=ref[k][1] for k in ref) for d in tools.values()):raise ValueError('unmatched or insufficient fixtures')
        valid={};blocked=[]
        for name,d in tools.items():
            a,b,t,m,s,o=zip(*d.values())
            q=sum(a)/sum(b); r=st.mean(o)
            if not all(s) or min(q,r)<.9:blocked.append(name)
            else:valid[name]=(q,r,st.median(t),st.median(m))
        scores=[]
        for name,(q,r,t,m) in valid.items():
            value=50*q+20*r+20*min(x[2] for x in valid.values())/t+10*min(x[3] for x in valid.values())/m
            scores.append((round(value,3),name,q,r,t,m))
        scores.sort(reverse=True)
        decision='blocked' if not scores else 'provisional' if len(scores)==1 else 'retest' if scores[0][0]-scores[1][0]<3 or scores[0][2]<max(x[2] for x in scores) else scores[0][1]
        out[mode]=dict(decision=decision,scores=scores,excluded=blocked,historical=legacy)
    return out
if __name__=='__main__':
    with open(sys.argv[1],encoding='utf-8-sig') as f:print(json.dumps(rank(csv.DictReader(f),'--historical' in sys.argv),indent=2))
