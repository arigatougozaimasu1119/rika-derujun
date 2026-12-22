#!/usr/bin/env python3
"""問題文（*.txt）と出題回数DBを合わせて app/data.js を作る。使い方: python3 build.py [DBフォルダ]"""
import json,re,sys,os,csv
H=os.path.dirname(os.path.abspath(__file__))
R=sys.argv[1] if len(sys.argv)>1 else f'{H}/..'
db={};rows=json.load(open(f'{R}/koukou-nyushi/yougo_derujun.json'))
for x in rows:
    for k in [x['用語']]+x['別表記'].split(';'):
        if k: db.setdefault(k,x)
Y=[str(y) for y in range(2014,2027)]
FN=dict(phys='物理',chem='化学',bio='生物',earth='地学')
grade={}
if os.path.exists(f'{H}/fix_grade.txt'):
    for l in open(f'{H}/fix_grade.txt'):
        p=l.rstrip('\n').split('\t')
        if len(p)>=2 and re.fullmatch('中[123]',p[1]): grade[p[0]]=p[1]
alt=json.load(open(f'{H}/alt.json')) if os.path.exists(f'{H}/alt.json') else {}
basic=set(open(f'{H}/basic.txt').read().split()) if os.path.exists(f'{H}/basic.txt') else set()
NGALT=set('直列につな 並列につな 素焼き 光沢 飽和 合力 分力 酢酸オルセイン 力がつり合 平行四辺形 優性 劣性 質量パーセント 発熱量'.split())
Y0=dict(l.rstrip('\n').split('\t') for l in open(f'{H}/yomi.tsv'))
T=[];seen=set();err=[]
for f,fn in FN.items():
    for i,l in enumerate(open(f'{H}/{f}.txt')):
        p=l.rstrip('\n').split('|')
        if len(p) not in(4,6): err.append((f,i+1,'列数'));continue
        a,_,k=p[0].partition('@');k=k or a
        d=p[2].split(',')
        if len(set(d+[a]))!=4: err.append((f,a,'選択肢'))
        if a in seen: err.append((f,a,'重複'))
        if a in p[1] : err.append((f,a,'問いに答え'))
        seen.add(a);x=db.get(k)
        if not x and k!='-': err.append((f,a,'DBなし'))
        al=[v for v in ((x['別表記'].split(';')+[x['用語']]) if x and k==a else []) if v and v!=a and v not in d]
        al=[v for v in al if v not in NGALT]+alt.get(a,[])
        n=x['出題資料数'] if x else 0;s=x['正答表に出た資料数'] if x else 0
        T.append(dict(a=a,q=p[1],d=d,h=p[3],f=fn,g=grade.get(a) or (p[4] if len(p)==6 else x['学年']),u=p[5] if len(p)==6 else x['単元'],n=n,s=s,y=[x[y] for y in Y] if x else [0]*13,al=sorted(set(al)),b=int(a in basic),yo=Y0.get(a,'')))
for t in T:
    t['sc']=t['n']+4*t['s']
    if t['b']: t['sc']=max(t['sc'],70)
T.sort(key=lambda t:(-t['sc'],-t['s'],-t['n'],t['a']))
kdb=list(csv.DictReader(open(f'{R}/build/kijutsu_chugaku.tsv',encoding='utf-8'),delimiter='\t'))
kc={x['問い']:x for x in json.load(open(f'{R}/koukou-nyushi/kijutsu_teiban.json'))}
K=[];nn=0
for i,l in enumerate(open(f'{H}/kij.txt')):
    p=l.rstrip('\n').split('|')
    if len(p)!=5: err.append(('kij',i+1,'列数'));continue
    if p[0][0]=='n':
        nn+=1;fn,u=p[0][1:].split(':');o=dict(id=f'n{nn}',f=fn,u=u,n=None,hd=0)
    else:
        b=kdb[int(p[0])-1];c=kc[b['問い']];o=dict(id='k'+p[0],f=b['分野'],u=b['単元'],n=c['検出資料数(キーワード一致)'],hd=int(b['難度']=='難関'))
    ks=re.findall('【(.+?)】',p[2]);first=[k.split('/')[0] for k in ks];d=p[3].split(',')
    if not ks: err.append(('kij',i+1,'キーワードなし'))
    if len(set(first+d))!=len(first)+len(d): err.append(('kij',i+1,'選択語重複',first+d))
    for w in d:
        if any(w in k.split('/') for k in ks): err.append(('kij',i+1,'だまし語が正解',w))
    K.append(dict(o,q=p[1],m=p[2],d=d,h=p[4]))
# 記述は検出回数順。未集計の新規は基本の並びのまん中以降に置く
A=sorted([k for k in K if k['n'] is not None],key=lambda k:-k['n']);N=[k for k in K if k['n'] is None]
K=A+N
for e in err: print('ERR',e)
yd=json.load(open(f'{R}/koukou-nyushi/summary.json'))
from collections import Counter
cov=Counter(r['年度'] for r in csv.DictReader(open(f'{R}/koukou-nyushi/coverage.csv',encoding='utf-8-sig')) if r['集計に使用']=='はい')
json_=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
with open(f'{H}/../data.js','w') as w:
    w.write('const PAPERS='+json_([cov[y] for y in Y])+';\nconst TERMS=[\n'+',\n'.join(json_({k:v for k,v in t.items() if k!='sc' and not(k in('al','b','yo') and not v)}) for t in T)+'\n];\nconst KIJ=[\n'+',\n'.join(json_(k) for k in K)+'\n];\n')
print(len(T),len(K),sum(cov.values()),os.path.getsize(f'{H}/../data.js'),Counter(t['g'] for t in T),'err',len(err))
if '-v' in sys.argv: print(' '.join(f"{i+1}{t['a']}[{t['s']},{t['n']}]" for i,t in enumerate(T)))
