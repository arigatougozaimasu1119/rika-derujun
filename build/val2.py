exec(open('val.py').read().split('def run')[0])
A={i:[(s[:-4],Y(s)) for s in F.ans[i]] for i in range(len(T))};O={i:[(F.docs[s][2],int(F.docs[s][1])) for s in F.occ[i] if F.docs[s][0]=='公立'] for i in I}
def ev(cut,sc,pp=None):
    tot=0;h={50:0,100:0,200:0,300:0};base=sorted(I,key=lambda i:-sc[i])
    for p in F.PREFS:
        r=base if pp is None else sorted(I,key=lambda i:-pp(i,p))
        te={i:sum(q==p and y>cut for q,y in A[i]) for i in A};tot+=sum(te.values())
        for n in h:h[n]+=sum(te[i] for i in r[:n])
    return tot,h
def avg(name,mk,mp=None):
    S=0;H={50:0,100:0,200:0,300:0}
    for c in (2020,2021,2022,2023):
        sc=mk(c);t,h=ev(c,sc,mp(c,sc) if mp else None);S+=t
        for n in H:H[n]+=h[n]
    print(name,{n:round(100*x/S,1) for n,x in H.items()})
mk=lambda wa,wo,dec=1:lambda c:{i:wa*sum(dec**(c-y) for _,y in A[i] if y<=c)+wo*sum(dec**(c-y) for _,y in O[i] if y<=c) for i in I}
for wa,wo in ((10,.5),(10,0),(10,1),(10,2),(10,.2)):avg(f'答え{wa}登場{wo}',mk(wa,wo))
for d in (.95,.9,.8):avg(f'新しい年を重く{d}',mk(10,.5,d))
for k in (1,2,3,5):
  for f in (.8,.5,.2):
    avg(f'同じ県で{k}年以内に答えに出た語を{f}倍',mk(10,.5),lambda c,sc,k=k,f=f:(lambda i,p:sc[i]*(f if any(q==p and c-k<y<=c for q,y in A[i]) else 1)))
