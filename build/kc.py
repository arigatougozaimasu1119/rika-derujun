import re,csv,json,collections
from cnt import U,N
from cells import Z
BAD=re.compile('正答|正解|採点|配点|備考|問題番号|点を|趣旨|順不同|順序|完答|解答|ひらがな|漢字|書かれ|できて|群|同意|表現|各.点|部分点')
PR=sorted({k[0] for k in U},key=len,reverse=True);PRS='|'.join(re.sub('[都府県]$','',p) if p!='北海道' else p for p in PR)
LAB=re.compile(r'\d?問\d+|公(?:'+PRS+r')(?:特|前|後|A|B)?|理由(?=[ぁ-ん一-龥ァ-ヶ])|(?<=[ぁ-ん一-龥])理由$|両解|全解|完解|各\d')
def flow(t):
    s=''
    for l in Z(t).split('\n'):
        cs=[LAB.sub('',re.sub(r'\s+','',c)) for c in re.split(r'\s{3,}',l)]
        cs=[c for c in cs if len(c)>1 and re.search('[ぁ-んァ-ヶ一-龥]',c) and not BAD.search(c) and not re.match(r'(公立|理科|理由|名称|記号|解|答)+$',c)]
        if not cs:continue
        SL=lambda c:len(c)>=9 and len(re.findall('[ぁ-ん]',c))>=3
        x='\n'.join(cs);last=s.rsplit('\n',1)[-1]
        s+=x if s and SL(last) and not re.search(r'(。|から|ため)$',last) and re.search('[ぁ-ん]',cs[0]) and not re.match(r'(\(例|\(\d|[①-⑳]|例)',x) else '\n'+x
    return re.sub(r'\((例|正答例)\d?\)','',s)
F={k:flow(d['a']) for k,d in U.items()}
if __name__=='__main__':
    P=[]
    for i,r in enumerate(csv.DictReader(open('/home/claude/englishatlas/rika/build/kijutsu_chugaku.tsv'),delimiter='\t')):P.append((f'k{i+1}',r['問い'],r['検出パターン']))
    KQ=[l.split('|') for l in open('/home/claude/rk/kij.txt')];NQ=[p for p in KQ if p[0][0]=='n']
    for l in open('pat_n.txt'):
        a,b=l.rstrip('\n').split('\t');P.append((f'n{a}',NQ[int(a)-1][1],b))
    OV={'k14': '(銅|マグネシウム|鉄|金属|すべて|全て|全部).{0,14}(酸素と)?.{0,4}(反応した|結びついた|化合した|酸化した)から|一定量.{0,20}酸素.{0,14}(限|決ま|一定)|酸素.{0,14}(限界|限度)', 'k46': '(限られた|特定の|決まった|ある).{0,8}環境.{0,16}(す|生|棲|住)', 'k42': '(食べる|えさ|エサ|食物|捕食).{0,30}(減|増|ふえ|不足)', 'k38': '染色体.{0,20}(複製|2倍|同じ数|数.{0,8}同じ)', 'k79': '(斜面).{0,18}(力).{0,20}(一定|はたらき続け|変わら)', 'k81': '慣性.{2,30}(から|ため|続け|保)', 'k88': '振動数.{0,10}(多|大き|ふえ|増)|(振動する回数).{0,8}多', 'k93': '亜鉛.{0,24}(電子).{0,12}(失|放出|はな)|亜鉛.{0,10}イオン.{0,10}(とけ|溶け|なっ)', 'k96': '(鉄).{0,16}(酸素|酸化).{0,24}(熱|発熱)', 'k98': '(えもの|獲物).{0,14}(距離)|立体的に.{0,10}(見|広)', 'k97': '(広い)?(範囲|視野).{0,10}(広|見わた|見渡).{0,24}|(敵|肉食動物).{0,14}(見つけ|発見|気づ)', 'k100': '葉緑体.{0,20}(ない|ある|ふくま|含ま).{0,20}|(光合成).{0,10}(葉緑体|緑色の部分)で', 'k102': '(隆起|海面が下).{0,30}(侵食|浸食|しん食|風化)|(沈降).{0,20}(堆積)', 'k68': '(自転).{0,14}(公転).{0,14}(同じ|等し|一致)|(公転).{0,14}(自転).{0,14}(同じ|等し|一致)', 'k99': '(顕性|優性).{0,14}(形質|遺伝子).{0,14}(現れ|あらわれ|だけ|もつ)', 'k105': '放射冷却|(雲が(ない|少)).{0,24}(熱|冷)', 'k106': '飽和水蒸気量.{0,10}(大き|増|ふえ).{0,10}', 'k23': '立体的に(観察|見)', 'k13': '(酸素).{0,8}(と)?(結びつい|化合し|反応し|結合し).{0,10}(分|から|ため)', 'k87': '(像|スクリーン).{0,20}(遠|はなれ|離れ).{0,20}(大き)', 'k86': '(1つ|一つ|同じ|同一)の?物体に.{0,24}(2つ|二つ|別|異なる)', 'k36': '脳に.{0,6}(伝わる前|伝わらず|届く前)|(脊髄|せきずい|せき髄)(から|で).{0,14}(直接|命令)|脳を(通ら|経由し|通さ)'}
    OV.update({'k55': '飽和水蒸気量.{0,12}(小さ|減|少な)', 'k97': '(広い範囲|見える範囲|視野|見わた|見渡).{0,16}(広|見|早|はや)|(敵|肉食動物).{0,14}(見つけ|発見|気づ)', 'k21': '視野が広(く|い).{0,14}(観察|見つけ|探|さが|から)', 'k23': '立体的に観察', 'k13': '(鉄|銅|マグネシウム|金属).{0,8}酸素が(結びつ|化合|反応)|結びついた酸素|化合した酸素|酸素の質量(だけ|分)'})
    P=[(i,q,OV.get(i,p)) for i,q,p in P]
    print(len(P));R={};cov=collections.defaultdict(list)
    for i,q,p in P:
        rx=re.compile(N(p) if False else p);h=[];ex=[]
        for k,s in F.items():
            m=rx.search(s)
            if m:h.append(k);ex.append(s[max(0,m.start()-14):m.end()+14].replace('\n','｜'))
        for k,s in F.items():
            for m in rx.finditer(s):cov[k].append((m.start(),m.end()))
        R[i]=h;len(h) and print(i,len(h),q[:34],'||',' / '.join(ex[::max(1,len(ex)//3)][:4])[:230])
    json.dump(R,open('kij_hits.json','w'))
    un=collections.Counter();
    out=[]
    for k,s in F.items():
        for m in re.finditer(r'[^\n。]{12,90}(から|ため|ので|こと|する|した|なる|できる|せる|いる)(?=[\n。]|$)',s):
            if not any(a<m.end() and b>m.start() for a,b in cov[k]):out.append((k[0],k[1],m.group()))
    json.dump(out,open('unc.json','w'),ensure_ascii=False);print('未カバー',len(out));print(' '.join(f'{i}:{len(h)}' for i,h in R.items()))
