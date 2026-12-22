import json,re,collections,sys
from cells import cells,Z
sys.path.insert(0,'.')
A=json.load(open('all.json'))
N=lambda s:re.sub(r'\s+','',Z(s))
U=collections.defaultdict(lambda:dict(q='',a='',e='',c=[]))
for n,v in A.items():
    if '_理_26_私_' in n:continue
    d=U[v['p'],v['y']];d['q']+=v['q']+'\n';d['a']+=v['a']+'\n';d['e']+=v['e'];d['c']+=cells(v['a'])
if __name__=='__main__':
    print(len(U))
    # 記述の解答文：ため/から/ので で終わるもの、または15字以上
    S=collections.defaultdict(set)
    for k,d in U.items():
        t=re.sub(r'\n\s*','\n',Z(d['a']));
        for l in Z(d['a']).split('\n'):
            for c in re.split(r'\s{4,}',l):
                c=re.sub(r'\s+','',re.sub(r'^\s*(\(例\)|例)\s*','',c.strip()))
                if 12<=len(c)<=60 and re.search('[ぁ-ん]{2}',c) and not re.search('正答|正解|採点|配点|点を|趣旨|内容|順不同|順序|完答|解答|ひらがな|漢字|書か|書い|できて|群|同意|表現',c):S[c].add(k)
    print(len(S)); json.dump({c:len(s) for c,s in S.items()},open('sent.json','w'),ensure_ascii=False)
