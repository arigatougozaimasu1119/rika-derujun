import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import final as F
import re
T=F.T;app=set()
for f in 'phys chem bio earth'.split():
    for l in open(f'/home/claude/rk/{f}.txt'):
        a,_,k=l.split('|')[0].partition('@');app|={a,k}
I=[i for i,t in enumerate(T) if t['用語'] in app]
Y=lambda s:int(s[-4:])
def run(cut):
    A={i:[(s[:-4],Y(s)) for s in F.ans[i]] for i in range(len(T))};O={i:[(F.docs[s][2],int(F.docs[s][1])) for s in F.occ[i] if F.docs[s][0]=='公立'] for i in I}
    ntr=sum(1 for v in F.docs.values() if v[0]=='公立' and int(v[1])<=cut)
    nat={i:(10*sum(y<=cut for _,y in A[i])+.5*sum(y<=cut for _,y in O[i]))/ntr for i in I}
    res={}
    for w in (0,.1,.25,.5,1):
        tot=0;hit={50:0,100:0,200:0,300:0}
        for p in F.PREFS:
            ny=cut-2014
            sc={i:nat[i]+w*(10*sum(q==p and y<=cut for q,y in A[i])+.5*sum(q==p and y<=cut for q,y in O[i]))/ny for i in I}
            r=sorted(I,key=lambda i:-sc[i]);te={i:sum(q==p and y>cut for q,y in A[i]) for i in A};tot+=sum(te.values())
            for n in hit:hit[n]+=sum(te[i] for i in r[:n])
        res[w]={n:round(100*h/tot,1) for n,h in hit.items()}
    print(cut,'テスト',tot,res)
for c in (2020,2021,2022,2023):run(c)
