import json,re,csv,collections,sys
sys.argv=['x','koukou']
src=open('/home/claude/englishatlas/rika/build/count.py').read();ns={'__file__':'/home/claude/englishatlas/rika/build/count.py'}
exec(src.split('def load_slots')[0],ns);SP=ns['SPECIAL'];norm=ns['norm']
from cnt import U
from cells import cells,Z
docs={}  # id:(kind,year,pref,text)
for (p,y),d in U.items():docs[f'{p}{y}']=('公立',y,p,norm(d['q']+d['a']))
docs['鳥取県2018']=('公立','2018','鳥取県',norm(open('tottori2018.txt').read()))
import glob,os
for f in glob.glob('ocr/*_k.txt'):
    b=os.path.basename(f);docs['高専'+b[:5]]=('高専',b[:4],'高専',norm(open(f).read()))
for i in (1,2,3,4):docs[f'私立{i}']=('私立','2026','私立',norm(open(f'ocr/私立{i}.txt').read()))
print(collections.Counter(v[0] for v in docs.values()),min(len(v[3]) for v in docs.values()))
T=list(csv.DictReader(open('/home/claude/englishatlas/rika/build/terms_chugaku.tsv'),delimiter='\t'))
for a,al,f,g,u in [('合力','','物理','中3','力'),('分力','','物理','中3','力'),('放射能','','物理','中2','電流'),('クローン','','生物','中3','生殖'),('イオンへのなりやすさ','イオンになりやす','化学','中3','電池')]:
    if not any(t['用語']==a for t in T):T.append({'用語':a,'別表記':al,'分野':f,'学年':g,'単元':u,'説明':'','由来':'追加'})
X={'合力':['合力'],'分力':['分力']}
V=[]
for i,t in enumerate(T):
    for v in [t['用語']]+[x for x in t['別表記'].split(';') if x]:
        if t['用語'] in('力の合成','力の分解') and v in('合力','分力'):continue
        V.append((norm(v),i))
V.sort(key=lambda x:-len(x[0]));spec={i:re.compile(SP[t['用語']]) for i,t in enumerate(T) if t['用語'] in SP}
occ=[set() for _ in T]
for sid,(k,y,p,tx) in docs.items():
    w=tx
    for v,i in V:
        if i in spec or not v:continue
        if v in w:w=w.replace(v,'\x00');occ[i].add(sid)
    for i,rx in spec.items():
        if rx.search(w):occ[i].add(sid)
# 答えとして書かれた回数（解答欄にその語だけが書かれている）
NG=set('Pa hPa Hz mA A V W J N Ω Wh kWh Nm m/s km/h pa hz 直列につな 並列につな 素焼き 光沢 飽和 質量パーセント'.split())
m={}
for i,t in enumerate(T):
    for v in [t['用語']]+[x for x in t['別表記'].split(';') if x]:
        if v not in NG and not re.fullmatch('[A-Za-z/Ω]{1,3}',v) or v in('DNA','pH','PET'):m.setdefault(norm(v),i)
SUF='神経 組織 植物 動物 生殖 分裂 化石 前線 実験 反応 回路 気団 器官 抗力 直線運動 子葉類 類 係数 系 の法則 形質 エネルギー 置換法 法 物質 イオン 時間 現象 酵素 岩 プレート 誘導 電流 炎 発電 電池 抵抗'.split()
st=collections.defaultdict(set)
for i,t in enumerate(T):
    a=norm(t['用語'])
    for s in SUF:
        if a.endswith(s) and len(a)-len(s)>=2:
            b=a[:-len(s)]
            if b not in m and b not in ('運動','水素','酸化','還元','燃料','温度','火山','太陽','電気','化学','銅','鉄','硫酸','塩化','二酸化','マグネシウム','ナトリウム','地球','天体'):st[b].add(i)
st={b:next(iter(s)) for b,s in st.items() if len(s)==1}
ans=[set() for _ in T];oth=collections.defaultdict(set)
for (p,y),d in U.items():
    for c in cells(d['a']):
        c=norm(c);c=re.sub(r'\((光の)?\)','',c)
        i=m.get(c,st.get(c))
        if i is None and '(' in c:i=m.get(re.sub(r'\(.*?\)','',c),m.get(c.replace('(','').replace(')','')))
        if i is not None:ans[i].add(f'{p}{y}')
        elif re.fullmatch('[ァ-ヶー一-龥ぁ-んA-Za-z]{2,12}',c):oth[c].add(f'{p}{y}')
R={}
for i,t in enumerate(T):
    ans[i]&=occ[i] if t['用語'] in('発生','作用','質量') else ans[i]
    kb=[s for s in occ[i] if docs[s][0]=='公立'];by=collections.Counter(docs[s][1] for s in kb);ay=collections.Counter(docs[s][1] for s in occ[i] if 0)
    ab=collections.Counter(s[-4:] for s in ans[i])
    R[t['用語']]=dict(t,公立=len(kb),高専=sum(docs[s][0]=='高専' for s in occ[i]),私立=sum(docs[s][0]=='私立' for s in occ[i]),答え=len(ans[i]),年度別=[by.get(str(y),0) for y in range(2015,2027)],答え年度別=[ab.get(str(y),0) for y in range(2015,2027)],都道府県数=len({docs[s][2] for s in kb}),答え5年=sum(ab.get(str(y),0) for y in range(2022,2027)))
PREFS='北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()
for i,t in enumerate(T):
    kb=[docs[s][2] for s in occ[i] if docs[s][0]=='公立'];R[t['用語']]['県登場']=[kb.count(p) for p in PREFS]
    ap=[s[:-4] for s in ans[i]];R[t['用語']]['県答え']=[ap.count(p) for p in PREFS]
yc=collections.Counter(v[1] for v in docs.values() if v[0]=='公立')
H=json.load(open('kij_hits.json'))
PY=[sum(v[0]=='公立' and v[2]==p for v in docs.values()) for p in PREFS]
json.dump(dict(県=PREFS,県年数=PY,資料={'公立':sum(v[0]=='公立' for v in docs.values()),'高専':sum(v[0]=='高専' for v in docs.values()),'私立':4,'解答欄':len(U)},年度=[yc[str(y)] for y in range(2015,2027)],用語=R,記述={k:len(v) for k,v in H.items()},記述5年={k:sum(int(x[1])>=2022 for x in v) for k,v in H.items()}),open('kaisu.json','w'),ensure_ascii=False)
if __name__=='__main__':
    app=set()
    for f in 'phys chem bio earth'.split():
        for l in open(f'/home/claude/rk/{f}.txt'):
            a,_,k=l.split('|')[0].partition('@');app.add(k if k and k!='-' else a);app.add(a)
    r=sorted(R.values(),key=lambda x:-x['答え'])
    print(' '.join(f"{x['用語']}{x['答え']}/{x['公立']}/{x['高専']}" for x in r[:150]))
    print('無い用語',' '.join(f"{x['用語']}{x['答え']}/{x['公立']}" for x in r if x['用語'] not in app and x['答え']>=2))
    print('その他',' '.join(f'{c}{len(s)}' for c,s in sorted(oth.items(),key=lambda x:-len(x[1])) if len(s)>=3)[:2500])
    print('答え0の収録語',' '.join(x['用語'] for x in r if x['用語'] in app and x['答え']==0))
