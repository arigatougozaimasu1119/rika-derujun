#!/usr/bin/env python3
"""問題文（*.txt）と出題回数DBを合わせて app/data.js を作る。使い方: python3 build.py [DBフォルダ]"""
import json,re,sys,os,csv
H=os.path.dirname(os.path.abspath(__file__))
R=sys.argv[1] if len(sys.argv)>1 else f'{H}/..'
db={};rows=json.load(open(f'{R}/koukou-nyushi/yougo_derujun.json'))
for x in rows:
    for k in [x['用語']]+x['別表記'].split(';'):
        if k: db.setdefault(k,x)
C=json.load(open(sys.argv[2] if len(sys.argv)>2 else f'{H}/../kaisu/kaisu.json'));CT=C['用語']
FN=dict(phys='物理',chem='化学',bio='生物',earth='地学')
grade={}
if os.path.exists(f'{H}/fix_grade.txt'):
    for l in open(f'{H}/fix_grade.txt'):
        p=l.rstrip('\n').split('\t')
        if len(p)>=2 and re.fullmatch('中[123]',p[1]): grade[p[0]]=p[1]
alt=json.load(open(f'{H}/alt.json')) if os.path.exists(f'{H}/alt.json') else {}
basic=set(open(f'{H}/basic.txt').read().split()) if os.path.exists(f'{H}/basic.txt') else set()
B36='0123456789abcdefghijklmnopqrstuvwxyz'
NGALT=set('Pa hPa Hz Wh 花びら デオキシリボ核酸 直列につな 並列につな 素焼き 光沢 飽和 合力 分力 酢酸オルセイン 力がつり合 平行四辺形 優性 劣性 質量パーセント 発熱量'.split())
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
        c=CT.get(x['用語'] if x and k==a or (x and a not in CT) else a) or CT.get(k);n=c['公立'] if c else 0;s=c['答え'] if c else 0;x=x or c
        T.append(dict(a=a,q=p[1],d=d,h=p[3],f=fn,g=grade.get(a) or (p[4] if len(p)==6 else x['学年']),u=p[5] if len(p)==6 else x['単元'],n=n,s=s,k=c['高専'] if c else 0,s5=c['答え5年'] if c else 0,y=c['年度別'] if c else [0]*12,al=sorted(set(al)),b=int(a in basic),yo=Y0.get(a,'')))
for t in T:
    t['sc']=t['s']
T.sort(key=lambda t:(-t['sc'],-t['s'],-t['n'],t['a']))
kdb=list(csv.DictReader(open(f'{R}/build/kijutsu_chugaku.tsv',encoding='utf-8'),delimiter='\t'))
kc={x['問い']:x for x in json.load(open(f'{R}/koukou-nyushi/kijutsu_teiban.json'))}
K=[];nn=0
for i,l in enumerate(open(f'{H}/kij.txt')):
    p=l.rstrip('\n').split('|')
    if len(p)!=5: err.append(('kij',i+1,'列数'));continue
    if p[0][0]=='n':
        nn+=1;fn,u=p[0][1:].split(':');o=dict(id=f'n{nn}',f=fn,u=u,hd=0)
    else:
        b=kdb[int(p[0])-1];c=kc[b['問い']];o=dict(id='k'+p[0],f=b['分野'],u=b['単元'],hd=int(b['難度']=='難関'))
    ks=re.findall('【(.+?)】',p[2]);first=[k.split('/')[0] for k in ks];d=p[3].split(',')
    if not ks: err.append(('kij',i+1,'キーワードなし'))
    if len(set(first+d))!=len(first)+len(d): err.append(('kij',i+1,'選択語重複',first+d))
    for w in d:
        if any(w in k.split('/') for k in ks): err.append(('kij',i+1,'だまし語が正解',w))
    o['n']=C['記述'].get(o['id'],0);K.append(dict(o,q=p[1],m=p[2],d=d,h=p[4]))
K.sort(key=lambda k:-k['n'])
for e in err: print('ERR',e)
from collections import Counter
json_=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
with open(f'{H}/../data.js','w') as w:
    w.write('const PAPERS='+json_(C['年度'])+',ANS='+str(sum(t['答え'] for t in CT.values()))+',KOSEN='+str(C['資料']['高専'])+';\nconst TERMS=[\n'+',\n'.join(json_({k:v for k,v in t.items() if k!='sc' and not(k=='b' or (k in('al','yo') and not v))}) for t in T)+'\n];\nconst KIJ=[\n'+',\n'.join(json_(k) for k in K)+'\n];\n')
print(len(T),len(K),C['資料'],os.path.getsize(f'{H}/../data.js'),Counter(t['g'] for t in T),'err',len(err))
if '-v' in sys.argv: print(' '.join(f"{i+1}{t['a']}[{t['s']},{t['n']}]" for i,t in enumerate(T)))
