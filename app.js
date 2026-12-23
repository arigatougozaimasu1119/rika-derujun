'use strict';
{
const $=s=>document.querySelector(s),app=$('#app'),nav=$('#nav');
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const FIELDS=['物理','化学','生物','地学'],TOTAL=PAPERS.reduce((a,b)=>a+b,0);
TERMS.forEach((t,i)=>{t.r=i+1;t.id=t.a});

/* めざす入試：''＝公立高校、'k'＝高専。県ごとの順は、古い年度で並べて新しい年度で試すと全国の順より当たらなかったので使わない */
const KT=TERMS.slice().sort((a,b)=>b.k-a.k||a.r-b.r),ORD=()=>D.exam==='k'?KT:TERMS;KT.forEach((t,i)=>t.kr=i+1);
const examSel=()=>seg('exam',D.exam,[['','公立高校'],['k','高専']],'めざす入試');
/* カバー率：解答らんに用語が書かれた回数のうち、list の語がしめる割合 */
const cover=list=>list.reduce((a,t)=>a+t.s,0)/ANS;
KIJ.forEach((k,i)=>k.r=i+1);
const TM=new Map(TERMS.map(t=>[t.id,t])),KM=new Map(KIJ.map(k=>[k.id,k]));

/* ---------- 保存 ---------- */
const KEY='rika-derujun-v1';
const blank=()=>({t:{},k:{},days:{},goal:10,method:'auto',kmethod:'auto',field:'',grade:'',sound:true,cur:null,hard:'',fin:'',exam:''});
let D=blank(),canSave=true;
const isObj=o=>!!o&&typeof o==='object'&&!Array.isArray(o);
const read=()=>{const s=JSON.parse(localStorage.getItem(KEY)||'null');return isObj(s)&&isObj(s.t)&&isObj(s.k)&&isObj(s.days)?Object.assign(blank(),s):null};
try{D=read()||D}catch(e){if(!(e instanceof SyntaxError))canSave=false}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(D))}catch(e){canSave=false}};
const dstr=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
const today=()=>dstr(new Date());
const addDay=n=>{const d=new Date();d.setHours(12,0,0,0);d.setDate(d.getDate()+n);return dstr(d)};

/* ---------- 復習のしくみ：正解するたびに 1→3→7→14→30日後 ---------- */
const GAP=[0,1,3,7,14,30];
const rec=(kind,id)=>D[kind][id];
const level=(kind,id)=>{const r=rec(kind,id);return !r?0:r.b>=3?3:r.b>=1?2:1}; // 0未 1黄 2緑 3青
const isDue=(kind,id)=>{const r=rec(kind,id);return !!r&&r.d<=today()};
function mark(kind,id,res,cap){ // res: 2=できた 1=おしい 0=まだ
  const first=!D[kind][id],r=D[kind][id]||(D[kind][id]={b:0,d:today(),o:0,x:0});
  if(res===2){r.o++;if(r.d<=today()||r.b===0){if(!cap||r.b<cap)r.b=Math.min(5,r.b+(first&&kind==='t'?2:1));r.d=addDay(GAP[Math.max(1,r.b)])}}
  else if(res===1){r.x++;r.b=Math.min(r.b,1);r.d=addDay(1)}
  else{r.x++;r.b=0;r.d=today()}
  D.days[today()]=(D.days[today()]||0)+1;save();
}
const doneToday=()=>D.days[today()]||0;
function streak(){let n=0,i=doneToday()?0:-1;while(D.days[addDay(i)]){n++;i--}return n}

/* ---------- 音 ---------- */
let AC=null;
function ping(notes){if(!D.sound)return;try{AC=AC||new (window.AudioContext||window.webkitAudioContext)();AC.resume();notes.forEach(([f,t,l])=>{const o=AC.createOscillator(),g=AC.createGain(),s=AC.currentTime+t;o.type='triangle';o.frequency.value=f;g.gain.setValueAtTime(.0001,s);g.gain.exponentialRampToValueAtTime(.16,s+.015);g.gain.exponentialRampToValueAtTime(.0001,s+l);o.connect(g).connect(AC.destination);o.start(s);o.stop(s+l+.02)})}catch(e){}}
const sOK=()=>ping([[880,0,.15],[1319,.09,.3]]),sNG=()=>ping([[220,0,.25]]),sEND=()=>ping([[659,0,.18],[784,.12,.18],[988,.24,.18],[1319,.36,.5]]);

/* ---------- 出す問題を選ぶ ---------- */
const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const filt=arr=>arr.filter(t=>(!D.field||t.f===D.field)&&(!D.grade||!t.g||t.g===D.grade));
function pick(kind,list,n){ // 復習日がきたもの → まだのもの（出る順） → 弱いもの → 残り
  const due=list.filter(x=>isDue(kind,x.id)),neu=list.filter(x=>!rec(kind,x.id));
  const rest=list.filter(x=>rec(kind,x.id)&&!isDue(kind,x.id)).sort((a,b)=>rec(kind,a.id).b-rec(kind,b.id).b||(rec(kind,a.id).d<rec(kind,b.id).d?-1:1));
  return shuffle(due).concat(neu,rest).slice(0,n).map(x=>x.id);
}
const dueList=kind=>(kind==='t'?TERMS:D.exam==='k'?[]:KIJ).filter(x=>isDue(kind,x.id));
function todaySet(){
  // 復習は5語まで。新しい語が毎日3語は進むようにする
  const N=D.exam==='k'?10:8,nw=ORD().filter(x=>!rec('t',x.id)),dt=shuffle(dueList('t')).slice(0,Math.max(5,N-nw.length));
  let t=dt.concat(nw.slice(0,N-dt.length)).map(x=>x.id);if(t.length<N)t=pick('t',ORD(),N);
  const k=D.exam==='k'?[]:pick('k',KIJ,2);
  return t.map(i=>['t',i]).concat(k.map(i=>['k',i]));
}
function start(items,title,back,pool){
  if(!items.length){toast('出せる問題がありません');return}
  if(D.cur?.st?.done!=null)next(true);
  D.cur={pool,exam:D.exam,q:items,i:0,n:items.length,ok:0,bad:[],title,back:back||'home',st:null};save();go('study');
}

/* ---------- 画面の切りかえ ---------- */
const VIEWS={home,words,kijutsu,ranking,record,study};
function go(v){if(location.hash==='#'+v)render();else location.hash=v}
function render(){
  let v=location.hash.slice(1);if(!VIEWS[v])v='home';if(v==='study'&&!D.cur)v='home';
  nav.hidden=v==='study';
  nav.querySelectorAll('a').forEach(a=>a.getAttribute('href')==='#'+v?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  VIEWS[v]();
}
// ほかのタブで進めた分をとりこむ（学習中の問題はそのまま）
addEventListener('storage',e=>{if(e.key!==KEY)return;try{const n=read();if(!n)return;const st=location.hash==='#study',c=D.cur;D=n;if(st&&c)D.cur=c;else render()}catch(e){}});
// 開いたまま日付がかわったら、画面を新しくする
let shown=today();document.addEventListener('visibilitychange',()=>{if(!document.hidden&&shown!==today()){shown=today();if(location.hash!=='#study')render()}});
addEventListener('hashchange',()=>{render();scrollTo(0,0)});
function toast(m){document.querySelectorAll('.toast').forEach(e=>e.remove());const e=document.createElement('div');e.className='toast';e.setAttribute('role','status');e.textContent=m;document.body.append(e);setTimeout(()=>e.remove(),2200)}
const act={};
app.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(!b||b.disabled)return;const a=b.dataset.a,v=b.dataset.v;act[a]?.(v,b);
  if(!b.isConnected&&document.activeElement===document.body)[...app.querySelectorAll(`[data-a="${a}"]`)].find(x=>x.dataset.v===v)?.focus({preventScroll:true})});

const counts=(kind,list)=>{const c=[0,0,0,0];list.forEach(x=>c[level(kind,x.id)]++);return c};
const bar=(c,n)=>`<div class="bar" aria-hidden="true"><i class="bB" style="width:${c[3]/n*100}%"></i><i class="bG" style="width:${c[2]/n*100}%"></i><i class="bY" style="width:${c[1]/n*100}%"></i></div>`;
const KEYS='<div class="key"><span><i class="bY"></i>練習中</span><span><i class="bG"></i>もう少し</span><span><i class="bB"></i>覚えた</span></div>';

/* ---------- きょう ---------- */
function tube(f){
  const list=TERMS.filter(t=>t.f===f),ks=KIJ.filter(t=>t.f===f),a=counts('t',list),b=counts('k',ks),c=a.map((x,i)=>x+b[i]),n=list.length+ks.length;
  const H=150,any=c[1]+c[2]+c[3],h=c.map(x=>x/n*H);if(any&&h[1]+h[2]+h[3]<8)h[c[3]?3:c[2]?2:1]+=8;
  let y=188,s='';[[3,'var(--B)'],[2,'var(--G)'],[1,'var(--Y)']].forEach(([i,col])=>{if(h[i]){y-=h[i];s+=`<rect x="8" y="${y}" width="44" height="${h[i]+.5}" fill="${col}"/>`}});
  const id='c'+FIELDS.indexOf(f);
  return `<div class="tb"><svg viewBox="0 0 60 196" role="img" aria-label="${f}：${n}問中 ${c[3]}問覚えた"><defs><clipPath id="${id}"><path d="M8 6V166a22 22 0 0 0 44 0V6z"/></clipPath></defs><g clip-path="url(#${id})"><rect width="60" height="196" fill="#fff"/>${s}${any?'<circle class="bb" cx="24" cy="176" r="3" fill="#fff"/><circle class="bb" style="animation-delay:1.4s" cx="37" cy="180" r="2.2" fill="#fff"/>':''}<rect x="40" y="0" width="12" height="196" fill="#0b2c5c" opacity=".08"/><rect x="14" y="14" width="5" height="140" rx="2.5" fill="#fff" opacity=".75"/></g><path d="M8 6V166a22 22 0 0 0 44 0V6" fill="none" stroke="#bcd4f7" stroke-width="3"/><rect x="2" y="1" width="56" height="7" rx="3.5" fill="#e4eefc"/></svg><span>${f}<small>${c[3]} / ${n}</small></span></div>`;
}
function covBox(){
  if(D.exam==='k')return '';
  const lv=n=>TERMS.filter(t=>level('t',t.id)===n),b=cover(lv(3)),g=cover(lv(2)),c=b+g,nx=TERMS.filter(t=>level('t',t.id)<2).slice(0,50),p=x=>Math.round(x*100);
  return `<div class="cov"><p><b>${p(c)}<small>％</small></b><span>入試で書かされた用語100個のうち、${p(c)}個ぶんに正解ずみ</span></p><div class="bar" role="img" aria-label="覚えた語${p(b)}％、もう少しの語${p(g)}％"><i class="bB" style="width:${b*100}%"></i><i class="bG" style="width:${g*100}%"></i><i class="nx" style="width:${cover(nx)*100}%"></i></div><p class="mute">${nx.length?`うすい青は、次の${nx.length}語に正解するとふえる分です（${p(c+cover(nx))}％まで）。`:`このアプリの用語は全部正解ずみです。残りの${100-p(c)}％は、入れていない言葉（空気、体積など）です。`}点数の予想ではありません。</p></div>`;
}
function home(){
  const dn=dueList('t').length+dueList('k').length,dt=doneToday(),left=Math.max(0,D.goal-dt);
  app.innerHTML=`<header class="hero"><div class="w"><h1>中学理科 出る順</h1><p>47都道府県${TOTAL}回分と高専${KOSEN}回分で数えた、出る順の${TERMS.length}語と定番の記述${KIJ.length}題</p><div class="rack">${FIELDS.map(tube).join('')}</div></div></header>
<div class="w"><div class="today">${D.cur?`<button class="big" data-a="resume">つづきから（${(D.cur.exam||'')!==D.exam?(D.cur.exam==='k'?'高専の問題、':'公立の問題、'):''}あと${D.cur.q.length-D.cur.i}問）</button><button class="sub" data-a="today">新しく10問をはじめる</button>`:`<button class="big" data-a="today">${D.fin===today()?'もう10問やる':'きょうの10問をはじめる'}</button>`}
<p class="mute">${D.exam==='k'?'用語10問を、高専の過去問に多く出た順に出します。高専はマークシート式なので、記述は出しません。':`用語8問と記述2題。復習の日がきた問題を先に出します。`}</p></div>
${examSel()}${covBox()}
<div class="fact"><div><b>${dt}</b><span>きょう解いた数</span></div><div><b>${left?left:'達成'}</b><span>${left?`目標${D.goal}問まで`:`目標${D.goal}問`}</span></div><div><b>${streak()}日</b><span>つづけた日数</span></div></div>
${KEYS}
<div class="two"><button class="sub" data-a="due" ${dn?'':'disabled style="opacity:.5"'}>復習（${dn}問）</button><button class="sub" data-a="weak">苦手だけ</button></div>
<p class="mute">試験管は、解くと黄色、正解すると緑、日をあけて自分の力で答えられると青にかわります。</p>
${canSave?'':'<p class="mute">このブラウザでは記録を保存できません。画面を閉じると消えます。</p>'}</div>`;
}
act.today=()=>start(todaySet(),'きょうの10問');
act.resume=()=>go('study');
act.due=()=>start(shuffle(dueList('t').map(x=>['t',x.id]).concat(dueList('k').map(x=>['k',x.id]))).slice(0,15),'復習');
act.weak=()=>{const w=[];for(const [kind,list] of [['t',TERMS],['k',D.exam==='k'?[]:KIJ]])list.forEach(x=>{const r=rec(kind,x.id);if(r&&r.x&&r.b<3)w.push([kind,x.id,r.x-r.b])});w.sort((a,b)=>b[2]-a[2]);if(!w.length)return toast('苦手はまだありません');start(w.slice(0,10).map(x=>x.slice(0,2)),'苦手')};

/* ---------- 一問一答 ---------- */
const seg=(name,cur,opts,label)=>`<div class="seg" role="group" aria-label="${label}">${opts.map(([v,t])=>`<button data-a="${name}" data-v="${v}" aria-pressed="${cur===v}">${t}</button>`).join('')}</div>`;
const fieldSeg=()=>seg('field',D.field,[['','全部'],...FIELDS.map(f=>[f,f])],'分野');
act.exam=v=>{D.exam=v;save();render()};act.field=v=>{D.field=v;save();render()};act.grade=v=>{D.grade=v;save();render()};act.method=v=>{D.method=v;save();render()};act.hard=v=>{D.hard=v;save();render()};act.kmethod=v=>{D.kmethod=v;save();render()};
function words(){
  const L=filt(ORD()),size=D.field||D.grade?25:50,st=[];for(let i=0;i<L.length;i+=size)st.push(L.slice(i,i+size));const full=D.exam!=='k'&&!D.field&&!D.grade;
  app.innerHTML=`<div class="w"><h1>用語の一問一答</h1>${fieldSeg()}${seg('grade',D.grade,[['','全学年'],['中1','中1'],['中2','中2'],['中3','中3']],'学年')}
<div class="sec"><h2>答え方</h2>${seg('method',D.method,[['auto','おまかせ'],['4','4択'],['c','カード'],['w','書く']],'答え方')}<p class="mute">${{auto:'はじめは4択、覚えてきたら自分で書きます。',4:'4つから選びます。4択だけでは「もう少し」で止まります。',c:'頭の中で答えてから、答えを見ます。',w:'答えを自分で入力します。ひらがなでも正解です。'}[D.method]}</p></div>
<div class="sec"><h2>${D.exam==='k'?`高専に出た${L.filter(t=>t.k).length}語と、まだ出ていない${L.filter(t=>!t.k).length}語`:`出る順に${L.length}語`}</h2>${examSel()}${KEYS}${full?`<p class="mute">「ここまでで」の％は、これまでの公立入試で用語を書かせた答えを、どれだけカバーするかです。最後まで進んでも88％なのは、残りがこのアプリに入れていない言葉（空気、体積など）だからです。</p>`:''}<div>${st.map((s,i)=>{const c=counts('t',s);return `<button class="st" data-a="stage" data-v="${i}"><b>${i*size+1}〜${i*size+s.length}番${full?` <span class="cv">ここまでで${Math.round(cover(L.slice(0,i*size+s.length))*100)}％</span>`:''}</b>${bar(c,s.length)}<em>10問</em></button>`}).join('')}</div></div></div>`;
  act.stage=i=>start(pick('t',st[i],10).map(x=>['t',x]),`${i*size+1}〜${i*size+st[i].length}番`,'words',st[i].map(x=>x.id));
}

/* ---------- 記述 ---------- */
const plain=m=>m.replace(/【(.+?)】/g,(_,x)=>x.split('/')[0]),marked=m=>esc(m).replace(/【(.+?)】/g,(_,x)=>`<mark>${x.split('/')[0]}</mark>`),kws=m=>[...m.matchAll(/【(.+?)】/g)].map(x=>x[1].split('/'));
let openK=null;
function kijutsu(){
  const L=KIJ.filter(k=>(!D.field||k.f===D.field)&&(!D.hard||k.hd)),c=counts('k',L);
  app.innerHTML=`<div class="w"><h1>定番の記述問題</h1>${fieldSeg()}${seg('hard',D.hard,[['','すべて'],['1','難関だけ']],'むずかしさ')}
<div class="sec"><h2>練習のしかた</h2>${seg('kmethod',D.kmethod,[['auto','おまかせ'],['a','穴うめ'],['w','自分で書く'],['c','カード']],'練習のしかた')}<p class="mute">${{auto:'はじめは穴うめ、できたら次から自分で書きます。',a:'キーワードを選んで、答えの文を完成させます。',w:'文を入力すると、必要な言葉が入っているか調べます。',c:'頭の中で答えてから、模範解答を見ます。'}[D.kmethod]}</p>
<button class="big" data-a="kgo">5題をはじめる</button>${KEYS}${bar(c,L.length)}</div>
<div class="sec"><h2>${L.length}題の一覧</h2><div>${L.map(k=>`<div class="li"><button data-a="kopen" data-v="${k.id}" aria-expanded="${openK===k.id}"><span class="n">${k.r}</span><span><b>${esc(k.q)}</b><span class="m">${dot('k',k.id)}${k.f}・${esc(k.u)}${k.hd?'・難関':''}</span></span><span class="m">${k.n?`解答に ${k.n}回`:'教科書の定番'}</span></button>${openK===k.id?`<div class="det"><p class="model">${marked(k.m)}</p><p>${esc(k.h)}</p><button class="sub" data-a="kone" data-v="${k.id}">この問題を練習する</button></div>`:''}</div>`).join('')}</div></div></div>`;
  act.kgo=()=>start(pick('k',L,5).map(x=>['k',x]),'記述','kijutsu');
}
act.kopen=v=>{openK=openK===v?null:v;render()};act.kone=v=>start([['k',v]],'記述','kijutsu');
const dot=(kind,id)=>`<i class="dot ${['','bY','bG','bB'][level(kind,id)]}" title="${['まだ','練習中','もう少し','覚えた'][level(kind,id)]}"></i>`;

/* ---------- 学習画面 ---------- */
function study(){
  const S=D.cur,it=S.q[S.i];if(!it)return finish();
  const [kind,id]=it,x=(kind==='t'?TM:KM).get(id);if(!x){S.q.splice(S.i,1);S.n=Math.max(1,S.n-1);save();return study()}
  if(!S.st)S.st=initSt(kind,x);
  app.innerHTML=`<div class="w"><div class="qh"><button class="x" data-a="quit" aria-label="やめる">×</button><div class="bar" role="progressbar" aria-valuemin="0" aria-valuemax="${S.q.length}" aria-valuenow="${S.i}"><i class="bB" style="width:${S.i/S.q.length*100}%"></i></div><b>${S.i+1} / ${S.q.length}</b></div>
<div><span class="tag">${kind==='t'?(S.exam??D.exam)==='k'?`高専の順 ${x.kr}番`:`出る順 ${x.r}番`:'記述'}</span><span class="tag">${x.f}${x.g?'・'+x.g:''}</span><span class="tag">${esc(x.u)}</span></div>
<p class="q" id="q" tabindex="-1">${esc(x.q)}</p>${kind==='t'?term(x,S.st):kij(x,S.st)}</div>`;
  save();
}
function initSt(kind,x){
  if(kind==='t'){let m=D.method;if(m==='auto')m=(rec('t',x.id)?.b||0)>=2?'w':'4';return m==='4'?{m,o:shuffle([x.a,...x.d])}:{m,v:''}}
  let m=D.kmethod;if(m==='auto')m=(rec('k',x.id)?.b||0)>=1?'w':'a';
  return m==='a'?{m,o:shuffle(kws(x.m).map(k=>k[0]).concat(x.d)),f:[]}:{m,v:''};
}
act.quit=()=>{const b=D.cur.back;D.cur.st&&D.cur.st.done!=null&&next(true);if(D.cur.i>=D.cur.q.length)D.cur=null;save();go(b)};
const freq=x=>{const p=x.n?`公立入試は${TOTAL}回のうち ${x.n}回に登場${x.s?`、答えとして ${x.s}回`:''}`:'公立入試では0回',k=`高専は${KOSEN}回のうち ${x.k}回に登場`;return `<p class="mute">${D.exam==='k'?k+'。'+p:p+'。'+k}</p>`};
const nextBtn='<button class="big" data-a="next" id="nx">つぎへ</button>';
const again=()=>{const S=D.cur,[k,i]=S.q[S.i];return S.q.slice(0,S.i).some(b=>b[0]===k&&b[1]===i)?'':'<p class="mute">この問題は、あとでもう1回出します。</p>'};
function result(x,ok,extra){return `<div class="fb ${ok?'ok':'ng'} pop" role="status"><p class="res">${ok?'正解':'答えはこれ'}</p><p class="ans">${esc(x.a)}</p><p>${esc(x.h)}</p>${extra||''}${freq(x)}${ok?'':again()}</div>${nextBtn}`}
function term(x,s){
  if(s.m==='4'){
    const o=`<div class="opts">${s.o.map((v,i)=>`<button class="opt ${s.done==null?'':v===x.a?'ok':v===s.v?'ng':'dim'}" data-a="ans" data-v="${i}" ${s.done==null?'':'disabled'}><span>${i+1}</span>${esc(v)}</button>`).join('')}</div>`;
    if(s.done==null)return o+'<button class="sub" data-a="dunno">わからない</button>';
    const w=!s.done&&s.v&&TM.get(s.v);return o+result(x,s.done,w?`<p><b>${esc(w.a)}</b>は、「${esc(w.q)}」の答えです。</p>`:'');
  }
  if(s.m==='w'){
    if(s.done==null)return `<form data-f="w" class="today"><input type="text" id="inp" autocomplete="off" autocapitalize="off" enterkeyhint="done" aria-label="答え" placeholder="答えを入力" value="${esc(s.v)}"><button class="big">答え合わせ</button></form><button class="sub" data-a="dunno">わからない</button>`;
    return result(x,s.done,s.done?(x.yo&&norm(s.v)===norm(x.yo)&&norm(x.yo)!==norm(x.a)?`<p>漢字でも書けるようにしておこう：<b>${esc(x.a)}</b></p>`:''):s.v?`<p>あなたの答え：${esc(s.v)}</p>${near(s.v,x.a)?'<button class="sub" data-a="fix">書きまちがいなので正解にする</button>':''}`:'');
  }
  if(!s.open)return '<button class="big" data-a="open">答えを見る</button>';
  return `<div class="fb"><p class="ans">${esc(x.a)}</p><p>${esc(x.h)}</p>${freq(x)}</div><div class="rate r2"><button class="bY" data-a="self" data-v="0">まだ</button><button class="bB" data-a="self" data-v="2">わかった</button></div>`;
}
const norm=s=>s.normalize('NFKC').replace(/[ァ-ヶ]/g,c=>String.fromCharCode(c.charCodeAt(0)-96)).replace(/[\s。、，．・,.「」()\-ー－]/g,'').toLowerCase().replace(/溶/g,'と');
const near=(v,a)=>{v=norm(v);a=[...norm(a)];return a.filter(c=>v.includes(c)).length>=a.length/2};
const bi=t=>{const r=[];for(let i=0;i<t.length-1;i++)r.push(t.slice(i,i+2));return r};
// 単語をならべただけ・問題文の丸写しのときは「書けた」をすすめない
function weakText(v,x){const t=norm(v),q=norm(x.q),b=bi(t);
  if(t.length<6)return '短すぎます。文の形で書きましょう。';
  if(!/[ぁ-ん]$/.test(t)&&/[ぁ-ん]$/.test(norm(plain(x.m))))return '「〜から。」「〜ため。」のように、文の形で終えましょう。';
  if(b.filter(p=>q.includes(p)).length/b.length>.8)return '問題文とほとんど同じです。理由を自分の言葉で足しましょう。';return ''}
let tAns=0,tQ=0;
addEventListener('keydown',e=>{if(e.key==='Enter'&&e.repeat)e.preventDefault()},true);
function answer(ok,v){tAns=Date.now();const S=D.cur;if(S.st.done!=null)return;S.st.v=v;S.st.done=ok;ok?sOK():sNG();study();$('#nx')?.focus({preventScroll:true});$('#nx')?.scrollIntoView({block:'nearest'})}
act.ans=i=>{const S=D.cur,x=TM.get(S.q[S.i][1]),v=S.st.o[i];answer(v===x.a,v)};
act.dunno=()=>answer(false,'');
act.fix=()=>{D.cur.st.done=true;D.cur.st.fixed=1;next()};
act.open=()=>{D.cur.st.open=1;study()};
act.self=v=>{D.cur.st.done=+v===2;D.cur.st.r=+v;+v===2?sOK():sNG();next()};
function next(stay){
  const S=D.cur;if(!S||!S.st||S.st.done==null)return;
  const [kind,id]=S.q[S.i],s=S.st,res=s.r!=null?s.r:s.done?2:0;
  mark(kind,id,res,kind==='k'&&s.m==='a'?1:s.m==='4'?2:0);
  if(res===2&&!S.bad.some(b=>b[1]===id&&b[0]===kind))S.ok++;
  if(res<2&&!S.bad.some(b=>b[1]===id&&b[0]===kind))S.bad.push([kind,id]);
  // まちがえた問題は、少しあとにもう1回だけ出す
  const seen=S.q.slice(0,S.i).some(b=>b[1]===id&&b[0]===kind);
  if(res===0&&!seen)S.q.splice(Math.min(S.q.length,S.i+4),0,[kind,id]);
  S.i++;S.st=null;tQ=Date.now();save();if(!stay){study();scrollTo(0,0);$('#q')?.focus({preventScroll:true})}
}
act.next=()=>{if(Date.now()-tAns>350)next()};

/* 記述の1題 */
function kij(x,s){
  const K=kws(x.m);
  if(s.m==='a'){
    let i=0;const full=s.f.length===K.length;
    const txt=esc(x.m).replace(/【(.+?)】/g,()=>{const j=i++,v=s.f[j]!=null?s.o[s.f[j]]:'';return `<button class="hole ${s.chk?(v===K[j][0]?'ok':'ng'):j===s.f.length?'cur':''}" data-a="unhole" data-v="${j}" aria-label="空らん${j+1}${v?'：'+esc(v):''}">${esc(v)||j+1}</button>`});
    let h=`<p class="ana">${txt}</p>`;
    if(s.done!=null)return h+`<div class="fb ${s.done?'ok':'ng'}" role="status"><p class="res">${s.done?'正解':'答えの文'}</p>${s.done?'':`<p class="model">${marked(x.m)}</p>`}<p>${esc(x.h)}</p>${s.done?'':again()}</div>${nextBtn}`;
    h+=`<div class="chips">${s.o.map((v,j)=>`<button data-a="chip" data-v="${j}" ${s.f.includes(j)||full?'disabled':''}>${esc(v)}</button>`).join('')}</div>`;
    return h+(full?'<button class="big" data-a="acheck">答え合わせ</button>':'<button class="sub" data-a="adunno">わからない</button>');
  }
  if(s.m==='c'&&!s.open)return '<button class="big" data-a="open">模範解答を見る</button>';
  if(s.m==='w'&&!s.open)return `<form data-f="k" class="today"><textarea id="inp" aria-label="答えの文" placeholder="理由なら「〜から。」、目的なら「〜ため。」で終わる文にする">${esc(s.v)}</textarea><p class="mute">入れたい言葉は${K.length}つ</p><button class="big">答え合わせ</button></form><div class="two"><button class="sub" data-a="hint">ヒント（穴うめで答える）</button><button class="sub" data-a="open">模範解答を見る</button></div>`;
  const n=s.m==='w'?s.hit.filter(Boolean).length:null,wk=s.m==='w'&&s.v?weakText(s.v,x):'',sug=n==null?-1:n===K.length?(wk?1:2):n?1:0;
  return `${s.m==='w'&&s.v?`<div><p class="mute">あなたの答え</p><p>${esc(s.v)}</p></div>`:''}<div class="fb"><p class="mute">模範解答</p><p class="model">${marked(x.m)}</p><p>${esc(x.h)}</p></div>
${s.m==='w'?`<div><p class="mute">入れたい言葉（緑は入っていた言葉。ちがうときは押して直せます）</p><div class="kw">${K.map((k,i)=>`<button data-a="hit" data-v="${i}" aria-pressed="${!!s.hit[i]}">${s.hit[i]?'○':'×'} ${esc(k[0])}</button>`).join('')}</div>${wk?`<p style="margin-top:8px"><b>${wk}</b></p>`:''}</div>`:''}
<div class="rate"><button class="bY ${sug===0?'rec':''}" data-a="self" data-v="0">まだ</button><button class="bG ${sug===1?'rec':''}" data-a="self" data-v="1">おしい</button><button class="bB ${sug===2?'rec':''}" data-a="self" data-v="2">書けた</button></div>${s.m==='w'?'<p class="mute">言葉の有無だけを見ています。意味が通っているかは、模範解答とくらべて自分で決めてください。</p>':''}`;
}
act.hint=()=>{const S=D.cur,x=KM.get(S.q[S.i][1]);S.st={m:'a',o:shuffle(kws(x.m).map(k=>k[0]).concat(x.d)),f:[]};study()};
act.chip=j=>{const s=D.cur.st;s.f.push(+j);study()};
act.unhole=j=>{const s=D.cur.st;if(s.done!=null||s.f[j]==null)return;s.f=s.f.slice(0,+j);study()};
function acheck(give){tAns=Date.now();const S=D.cur,s=S.st,K=kws(KM.get(S.q[S.i][1]).m);s.chk=1;s.done=!give&&K.every((k,i)=>s.o[s.f[i]]===k[0]);s.done?sOK():sNG();study();$('#nx')?.focus({preventScroll:true});$('#nx')?.scrollIntoView({block:'nearest'})}
act.acheck=()=>acheck();act.adunno=()=>acheck(true);
act.hit=i=>{const s=D.cur.st;s.hit[i]=!s.hit[i];study()};
const _open=act.open;act.open=()=>{if(Date.now()-tQ<350)return;const S=D.cur,s=S.st;if(S.q[S.i][0]==='k'&&s.m==='w'){s.v='';s.hit=kws(KM.get(S.q[S.i][1]).m).map(()=>false)}_open()};
app.addEventListener('submit',e=>{e.preventDefault();const S=D.cur,s=S.st,v=$('#inp').value.trim();if(!v)return toast('答えを入力してください');
  if(e.target.dataset.f==='w'){const x=TM.get(S.q[S.i][1]);answer([x.a,x.yo||x.a,...(x.al||[])].some(a=>norm(a)===norm(v)),v)}
  else{s.v=v;const t=norm(v);s.hit=kws(KM.get(S.q[S.i][1]).m).map(k=>k.some(w=>t.includes(norm(w))));s.open=1;study()}});
app.addEventListener('input',e=>{if(e.target.id==='inp'&&D.cur?.st){D.cur.st.v=e.target.value;save()}});
addEventListener('keydown',e=>{if(location.hash!=='#study'||!D.cur?.st||e.isComposing||/INPUT|TEXTAREA/.test(e.target.tagName))return;const s=D.cur.st;
  if(s.m==='4'&&s.done==null&&/^[1-4]$/.test(e.key))act.ans(+e.key-1);
  else if(e.key==='Enter'&&e.target.tagName!=='BUTTON'&&s.done!=null)act.next()});
function finish(){
  const S=D.cur,day=S.title==='きょうの10問';D.cur=null;if(day)D.fin=today();save();sEND();
  const line=([k,id])=>{const x=(k==='t'?TM:KM).get(id);return `<div class="li" style="padding:10px 0"><b>${esc(k==='t'?x.a:x.q)}</b><span class="m">${esc(k==='t'?x.q:plain(x.m))}</span></div>`};
  const left=Math.max(0,D.goal-doneToday()),tm=addDay(1),nx=(D.exam==='k'?['t']:['t','k']).reduce((a,k)=>a+Object.values(D[k]).filter(r=>r.d<=tm).length,0);nav.hidden=false;
  app.innerHTML=`<header class="hero"><div class="w"><h1>${S.n}問中${S.ok}問、1回で正解</h1><p>${day?'きょうの分は完了です。':''}${left?`目標まで、あと${left}問。`:`目標${D.goal}問を達成、${streak()}日目。`}${nx?`あしたの復習は${nx}問です。`:''}</p><div class="rack">${FIELDS.map(tube).join('')}</div></div></header><div class="w">
${S.bad.length?`<div><h2>もう一度見ておく問題</h2>${S.bad.map(line).join('')}</div>`:'<p>まちがいなしです。復習の日になったら、また出します。</p>'}
<button class="big" data-a="more">つづけて別の問題をやる</button><div class="two">${S.bad.length?`<button class="sub" data-a="retry">この${S.bad.length}問をもう一度</button>`:''}<button class="sub" data-a="bk">${S.back==='home'?'きょうの画面へ':'もどる'}</button></div></div>`;
  scrollTo(0,0);
  act.retry=()=>start(shuffle(S.bad),S.title,S.back);
  act.more=()=>S.back==='kijutsu'?start(pick('k',KIJ.filter(k=>(!D.field||k.f===D.field)&&(!D.hard||k.hd)),5).map(x=>['k',x]),'記述','kijutsu'):S.back==='words'&&S.n>0?start(pick('t',S.pool?S.pool.map(i=>TM.get(i)).filter(Boolean):filt(ORD()),10).map(x=>['t',x]),S.title,'words',S.pool):act.today();
  act.bk=()=>go(S.back);
}

/* ---------- 出る順表 ---------- */
let RK={q:'',s:'all',open:null,n:60};
const r5=t=>t.s5;
function rows(){const L=rows0();const q=norm(RK.q);if(!q)return L;const nm=t=>[t.a,t.yo||'',...(t.al||[])].some(w=>norm(w).includes(q)),A=L.filter(nm);return A.concat(L.filter(t=>!nm(t)&&norm(t.q+t.u).includes(q)))}
function rows0(){
  let L=filt(TERMS);if(RK.s==='5')L=L.slice().sort((a,b)=>r5(b)-r5(a)||a.r-b.r);if(RK.s==='n')L=L.slice().sort((a,b)=>b.n-a.n||a.r-b.r);if(RK.s==='k')L=L.slice().sort((a,b)=>b.k-a.k||a.r-b.r);
  L.forEach((t,i)=>t.pos=i+1);return L;
}
function rowHTML(t){
  const v=RK.s==='5'?`5年で答え ${r5(t)}回`:RK.s==='n'?`登場 ${t.n}回`:RK.s==='k'?`高専 ${t.k}回`:`答え ${t.s}回`,o=RK.open===t.id;
  return `<div class="li"><button data-a="ropen" data-v="${esc(t.id)}" aria-expanded="${o}"><span class="n">${t.pos}</span><span><b>${esc(t.a)}</b><span class="m">${dot('t',t.id)}${t.f}・${t.g}・${esc(t.u)}</span></span><span class="m">${v}</span></button>${o?`<div class="det"><p>${esc(t.q)}</p><p class="mute">${esc(t.h)}</p>${t.n?`<div class="yr" role="img" aria-label="年度ごとに、その語が出た過去問の割合">${t.y.map((c,i)=>`<div>${''}<i style="height:${c/PAPERS[i]*66}px"></i>${15+i}</div>`).join('')}</div><p class="mute">年度（20○○）ごとに、集めた過去問のうち何割に出たか。いちばん高い棒で ${Math.round(Math.max(...t.y.map((c,i)=>c/PAPERS[i]))*100)}％。</p>`:''}<p class="mute">登場 ${t.n}回・答え ${t.s}回（公立${TOTAL}回）、高専 ${t.k}回（${KOSEN}回）</p></div>`:''}</div>`;
}
const listHTML=()=>{const L=rows();return L.length?L.slice(0,RK.n).map(rowHTML).join('')+(L.length>RK.n?`<p style="padding:14px 0"><button class="sub" data-a="rmore">つぎの60語を表示（のこり${L.length-RK.n}語）</button></p>`:''):'<p style="padding:14px 0">見つかりませんでした。</p>'};
function ranking(){
  if(!RK.set)RK.s=D.exam==='k'?'k':'all';
  app.innerHTML=`<div class="w"><h1>出る順の表</h1><input type="search" id="rq" placeholder="用語をさがす（ひらがなでもよい）" aria-label="さがす" value="${esc(RK.q)}">${fieldSeg()}${seg('grade',D.grade,[['','全学年'],['中1','中1'],['中2','中2'],['中3','中3']],'学年')}
${seg('rs',RK.s,[['all','出る順（答えの回数）'],['5','直近5年の答え'],['n','登場の回数'],['k','高専に出た順']],'ならべかた')}<div id="list">${listHTML()}</div></div>`;
  $('#rq').addEventListener('input',e=>{RK.q=e.target.value;RK.n=60;$('#list').innerHTML=listHTML()});
}
act.rs=v=>{RK.s=v;RK.set=1;RK.n=60;render()};act.ropen=v=>{RK.open=RK.open===v?null:v;$('#list').innerHTML=listHTML()};act.rmore=()=>{RK.n+=60;$('#list').innerHTML=listHTML()};
addEventListener('claude:export',e=>{if($('#list'))e.detail.setRows('#list',rows().map(t=>({順位:t.pos,用語:t.a,問い:t.q,ポイント:t.h,分野:t.f,学年:t.g,単元:t.u,登場回数:t.n,答えの回数:t.s,高専の回数:t.k})))});

/* ---------- 記録 ---------- */
function record(){
  const c=counts('t',TERMS),k=counts('k',KIJ),wd=new Date().getDay(),cells=[];
  for(let i=-(28+wd);i<=6-wd;i++){const d=addDay(i),n=D.days[d]||0;cells.push(`<div class="${n?(n>=D.goal?'d3':n>=D.goal/2?'d2':'d1'):''} ${i===0?'now':''}" ${i>0?'style="opacity:.35"':''} title="${d}：${n}問">${+d.slice(8)}</div>`)}
  app.innerHTML=`<div class="w"><h1>記録</h1><div class="fact"><div><b>${c[3]+k[3]}</b><span>覚えた数</span></div><div><b>${Object.values(D.days).reduce((a,b)=>a+b,0)}</b><span>解いた数の合計</span></div><div><b>${streak()}日</b><span>つづけた日数</span></div></div>
<div class="sec"><h2>用語 ${TERMS.length}語</h2>${bar(c,TERMS.length)}<h2>記述 ${KIJ.length}題</h2>${bar(k,KIJ.length)}${KEYS}</div>
<div class="sec"><h2>この5週間</h2><div class="cal">${'日月火水木金土'.split('').map(x=>`<div style="background:none;aspect-ratio:auto">${x}</div>`).join('')}${cells.join('')}</div></div>
<div class="sec"><h2>1日の目標</h2>${seg('goal',String(D.goal),[['10','10問'],['20','20問'],['30','30問'],['50','50問']],'1日の目標')}<h2>効果音</h2>${seg('sound',D.sound?'1':'0',[['1','あり'],['0','なし']],'効果音')}</div>
<div class="sec"><h2>記録のひっこし</h2><p class="mute">記録はこのブラウザの中だけに残ります。ほかの機械で続けるときは、文字をコピーして、むこうの画面で読みこんでください。</p><div class="row"><button class="sub" data-a="copy">記録をコピー</button></div><textarea id="bkup" aria-label="記録の文字" placeholder="コピーした文字をここにはる" style="font-size:16px;min-height:84px"></textarea><div class="row"><button class="sub" data-a="load">読みこむ</button><button class="sub" data-a="reset">記録を全部消す</button></div></div>
<div><details><summary>「出る順」の決め方</summary><p>公立高校入試の理科 ${TOTAL}回分（2015〜2026年度、47都道府県。1つの都道府県の1年分で1回）を、プログラムで数えました。</p><p>解答らんにその語だけが書かれていた回数（答えとして書かされた回数）の多い順です。同じ回数なら、問題や解答に多く登場した語を先にしています。</p><p>ほかの並べ方も、古い年度の過去問で並べて新しい年度の答えをどれだけ当てられるかで比べました。いちばん当たったのがこの順です。その試しでは、上位100語で新しい年度の答えの44％、200語で64％、300語で76％に当たりました。都道府県ごとの順は、全国の順より当たらなかったので使っていません。</p><p>カバー率は、解答らんに用語が書かれていた回数のうち、正解できた語（緑と青）がしめる割合です。文で答える問題、計算、記号で選ぶ問題はふくみません。得点の予想ではありません。</p><p>宮城県の2015〜2017年度だけは、問題が手に入らず入っていません。鳥取県の2018年度は画像から読み取ったので、数えもれがあるかもしれません。</p><p>高専は、国立高専の理科 ${KOSEN}回分（2007〜2026年度の本試験と、2021〜2026年度の追試験）です。マークシート式で「書く答え」がないため、出てきた回だけを別に数えました。古い年度は画像から読み取ったので、少なめに出ています。</p></details><details><summary>記述の回数</summary><p>公立高校入試の解答らんに、同じ意味の言い回しがあった回を数えました。言い回しが近い別の問題がまざることや、数えもれがあるので、目安として見てください。0回だった問題は「教科書の定番」と書いています。</p></details><details><summary>問題文について</summary><p>問題文・選択肢・模範解答は、このアプリのために新しく書いたものです。過去問の文章はのせていません。</p></details></div></div>`;
}
act.goal=v=>{D.goal=+v;save();render()};act.sound=v=>{D.sound=v==='1';save();render();sOK()};
act.copy=()=>{const s=JSON.stringify({t:D.t,k:D.k,days:D.days,goal:D.goal});$('#bkup').value=s;navigator.clipboard?.writeText(s).then(()=>toast('コピーしました'),()=>{$('#bkup').select();toast('下の文字を選んでコピーしてください')})};
act.load=()=>{try{const o=JSON.parse($('#bkup').value);if(!isObj(o)||!isObj(o.t)||!isObj(o.k)||!isObj(o.days))throw 0;
  const ok=r=>r&&Number.isInteger(r.b)&&r.b>=0&&r.b<=5&&/^\d{4}-\d\d-\d\d$/.test(r.d),cl=(s,m)=>Object.fromEntries(Object.entries(s).filter(([i,r])=>m.has(i)&&ok(r)).map(([i,r])=>[i,{b:r.b,d:r.d,o:+r.o||0,x:+r.x||0}]));
  D.t=cl(o.t,TM);D.k=cl(o.k,KM);D.days=Object.fromEntries(Object.entries(o.days).filter(([d,n])=>/^\d{4}-\d\d-\d\d$/.test(d)&&+n>0).map(([d,n])=>[d,+n]));if([10,20,30,50].includes(o.goal))D.goal=o.goal;D.cur=null;save();render();toast('読みこみました')}catch(e){toast('記録の文字を読みとれませんでした')}};
let armed=0;act.reset=(v,b)=>{if(Date.now()-armed>4000){armed=Date.now();b.textContent='本当に消すなら、もう一度おす';return}armed=0;const keep={goal:D.goal,sound:D.sound};D=Object.assign(blank(),keep);save();render();toast('記録を消しました')};
render();
}
