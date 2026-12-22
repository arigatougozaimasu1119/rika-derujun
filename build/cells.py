import json,re,unicodedata as u,collections
A=json.load(open('all.json'))
Z=lambda s:u.normalize('NFKC',s)
def cells(t):
    out=[]
    for l in t.split('\n'):
        l=Z(l)
        l=re.sub(r'\((例|順不同|完答|正答例|解答例|[0-9]+)\)|(例)\s',' '*3,l)
        for c in re.split(r'\s{3,}|[,、・/。;:「」『』]|または|\s+(?=[①-⑳ア-ンa-zA-Z]\s{2,})',l):
            c=re.sub(r'\s+','',c)
            c=re.sub(r'^(問[0-9]+|\(?[0-9]+\)|[①-⑳]|名称|用語|語句|記号|[ア-ンA-Za-z①-⑳]:)+','',c).strip('()[]〔〕{}〈〉')
            if c: out.append(c)
    return out
if __name__=='__main__':
    C=collections.defaultdict(set)
    for n,v in A.items():
        if '私' in n.split('理_')[1][:6] or '_神_' in n: continue
        for c in cells(v['a']): C[c].add((v['p'],v['y']))
    T={}
    for l in open('/home/claude/englishatlas/rika/build/terms_chugaku.tsv'):
        p=l.rstrip('\n').split('\t')
        for x in [p[3]]+p[4].split(';'):
            if x:T[Z(x)]=p[3]
    app=set()
    for f in 'phys chem bio earth'.split():
        for l in open(f'/home/claude/rk/{f}.txt'):app.add(l.split('|')[0].split('@')[0])
    r=sorted(((len(s),c) for c,s in C.items() if re.search('[ぁ-んァ-ヶ一-龥]{2}|[一-龥]',c)),reverse=True)
    print('アプリにある',' '.join(f'{c}{n}' for n,c in r[:900] if T.get(c,c) in app or c in app)[:3500]);print()
    print('アプリにない',' '.join(f'{c}{n}' for n,c in r[:1500] if T.get(c,c) not in app and c not in app and n>=3)[:9000])
