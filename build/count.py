#!/usr/bin/env python3
"""理科用語・定番記述の出題回数を過去問テキストから数える。
使い方: python3 count.py koukou|chugaku
"""
import csv, glob, json, os, re, sys, unicodedata, collections

HERE = os.path.dirname(os.path.abspath(__file__))
MODE = sys.argv[1]
JP = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')

# 短くて誤検出しやすい語は、前後の文字を条件にした正規表現で数える
SPECIAL = {
    'えら': r'えら(?=呼吸|で|と肺|や|を|が|、|。)',
    'けん': r'(?<![ぁ-ん一-龥])けん(?=[にでをがはと、。(])|腱',
    'さび': r'(?<![ぁ-ん])さび(?!し)',
    '塩': r'(?<![食岩一-龥])塩(?![化酸素分水基一-龥])',
    '酸': r'(?<![一-龥ァ-ヶ])酸(?![一-龥ァ-ヶ])',
    '核': r'(?<![原子結])核(?![分融心酸])',
    '胚': r'胚(?![珠乳])',
    '胃': r'胃(?!液)',
    'がく': r'(?<![ぁ-ん])がく(?=[はがをとの、。や片])',
    'かげ': r'(?<![ぁ-ん])かげ|影(?!響)',
    'てこ': r'(?<![ぁ-ん])てこ',
    '発生': r'発生(?=という|の過程|のしかた|のようす)|受精卵[^。]{0,40}過程を発生',
    '肺': r'肺',
    'ヘルツ': r'ヘルツ|(?<=[0-9])Hz(?![A-Za-z0-9〇])|[\[〔(（]Hz[\]〕)）]|何Hz',
    'パスカル': r'(?<!ヘクト)パスカル|(?<=[0-9])Pa(?![A-Za-z])|[\[〔(（]Pa[\]〕)）]|何Pa',
    'ミリアンペア': r'ミリアンペア|(?<=[0-9])mA(?![A-Za-z])|[\[〔(（]mA[\]〕)）]|何mA',
    '像': r'(?<![想画映肖偶銅])像',
    '鏡': r'(?<![眼])鏡',
    '炭': r'(?<![一-龥])炭(?![一-龥])',
    'ろう': r'(?<![ぁ-ん])ろう(?![そとかどばくや])',
    'やく': r'(?<![ぁ-ん])やく(?=[にのがはを、。でと])',
    'がけ': r'(?<![ぁ-ん心])がけ',
    'ほね': r'(?<![ぁ-ん])ほね',
    'す': r'(?<![ぁ-ん])す(?=[はがをにの、])',
    'カキ': r'(?<![ァ-ヶ])カキ(?![ァ-ヶ])',
    '鉄': r'鉄',
    '銅': r'銅',
}


def norm(t):
    t = unicodedata.normalize('NFKC', t)
    return re.sub(r'\s+', '', t)


def load_slots():
    """[(資料ID, 年度, グループ(都道府県/学校), 全文, 正答部分, 取得方式)]"""
    slots = []
    if MODE == 'koukou':
        for jf in sorted(glob.glob(f'{HERE}/work/txt/*.json')):
            meta = json.load(open(jf))
            pref, year = meta['key'].split('|')
            raw = open(jf[:-5] + '.txt', encoding='utf-8').read()
            parts = re.split(r'\n=====PART (\S) (\S+)\n', raw)
            allt, anst = [], []
            bodies = [(parts[i], parts[i + 2]) for i in range(1, len(parts), 3)]
            big = max((len(JP.findall(b)) for _, b in bodies), default=0)
            for kind, body in bodies:
                allt.append(body)
                n = len(JP.findall(body))
                # 正答表: ファイル名で判定できたもの、または問題冊子より明らかに短く「正答」「配点」等を含むもの
                if kind == 'a' or (big >= 3000 and n < 0.45 * big and re.search(r'正\s*答|配\s*点|解\s*答\s*例|採点', body)):
                    anst.append(body)
            modes = sorted({p.get('mode', '') for p in meta['parts'] if p.get('ok')})
            slots.append((meta['key'], year, pref, norm(''.join(allt)), norm(''.join(anst)), '+'.join(modes), meta))
    else:
        mode = dict(l.split() for l in open(f'{HERE}/work/jr/mode.tsv') if len(l.split()) == 2)
        urls = dict(l.rstrip('\n').split('\t') for l in open(f'{HERE}/work/jr/urls_all.tsv'))
        seen_body = set()
        for tf in sorted(glob.glob(f'{HERE}/work/jr/*.txt')):
            b = os.path.basename(tf)[:-4]
            if b not in urls:
                continue
            m = re.match(r'([a-zA-Z]+)_(?:(20\d\d)|r(\d))', b)
            year = m.group(2) or str(2018 + int(m.group(3)))
            body = norm(open(tf, encoding='utf-8', errors='ignore').read())
            h = hash(body[:3000])
            if h in seen_body:
                continue  # 同じ問題が別URLで重複公開されている場合は1回だけ数える
            seen_body.add(h)
            slots.append((b, year, m.group(1), body, '', mode.get(b, 'text'), {'url': urls[b]}))
    return slots


def main():
    tfile = 'terms_chugaku.tsv' if MODE == 'koukou' else 'terms_shogaku.tsv'
    kfile = 'kijutsu_chugaku.tsv' if MODE == 'koukou' else 'kijutsu_shogaku.tsv'
    terms = list(csv.DictReader(open(f'{HERE}/{tfile}', encoding='utf-8'), delimiter='\t'))
    kij = list(csv.DictReader(open(f'{HERE}/{kfile}', encoding='utf-8'), delimiter='\t'))
    slots = load_slots()
    MINJP = 3000 if MODE == 'koukou' else 1500
    good = [s for s in slots if len(JP.findall(s[3])) >= MINJP]
    years = sorted({s[1] for s in good})
    # 見出し語と別表記を長い順に並べ、長い語を先に数えて伏せ字にする（「全反射」を「反射」に数えない）
    variants = []
    for i, t in enumerate(terms):
        for v in [t['用語']] + [x for x in t['別表記'].split(';') if x]:
            variants.append((norm(v), i))
    variants.sort(key=lambda x: -len(x[0]))
    spec = {i: re.compile(SPECIAL[t['用語']]) for i, t in enumerate(terms) if t['用語'] in SPECIAL}
    occ = [collections.Counter() for _ in terms]      # 資料ID -> 出現回数
    ans = [set() for _ in terms]
    for sid, year, grp, text, atext, mode, meta in good:
        for which, src in (('all', text), ('ans', atext)):
            work = src
            for v, i in variants:
                if i in spec or not v:
                    continue
                n = work.count(v)
                if n:
                    work = work.replace(v, '\x00' * len(v))
                    if which == 'all':
                        occ[i][sid] += n
                    else:
                        ans[i].add(sid)
            for i, rx in spec.items():
                n = len(rx.findall(work))
                if n:
                    if which == 'all':
                        occ[i][sid] += n
                    else:
                        ans[i].add(sid)
    info = {s[0]: s for s in good}
    N = len(good)
    nyear = collections.Counter(s[1] for s in good)
    out = f'{HERE}/out/{MODE}'
    os.makedirs(out, exist_ok=True)
    unit = '都道府県数' if MODE == 'koukou' else '学校数'
    rows = []
    for i, t in enumerate(terms):
        sids = occ[i]
        by = collections.Counter(info[s][1] for s in sids)
        rows.append({'用語': t['用語'], '別表記': t['別表記'], '由来': t.get('由来', ''), '分野': t['分野'], '学年': t['学年'], '単元': t['単元'], '説明': t['説明'],
                     '出題資料数': len(sids), **{y: by.get(y, 0) for y in years}, unit: len({info[s][2] for s in sids}),
                     '延べ出現回数': sum(sids.values()), '出題率%': round(100 * len(sids) / N, 1),
                     **({'正答表に出た資料数': len(ans[i])} if MODE == 'koukou' else {})})
    rows.sort(key=lambda r: (-r['出題資料数'], -r['延べ出現回数'], r['用語']))
    for n, r in enumerate(rows, 1):
        r['順位'] = n
        p = r['出題率%']
        r['ランク'] = 'S' if p >= 40 else 'A' if p >= 20 else 'B' if p >= 8 else 'C' if r['出題資料数'] > 0 else '未出'
    cols = ['順位', 'ランク', '用語', '別表記', '分野', '学年', '単元', '説明', '出題資料数'] + years + [unit, '延べ出現回数', '出題率%'] + (['正答表に出た資料数'] if MODE == 'koukou' else []) + ['由来']
    with open(f'{out}/yougo_derujun.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    json.dump(rows, open(f'{out}/yougo_derujun.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # 定番記述
    krows = []
    for k in kij:
        rx = re.compile(norm(k['検出パターン']).replace('\\x00', ''))
        hit = [s[0] for s in good if rx.search(s[3])]
        by = collections.Counter(info[s][1] for s in hit)
        krows.append({'分野': k['分野'], '単元': k['単元'], '難度': k.get('難度', '基本'), '問い': k['問い'], '模範解答': k['模範解答'], '出題資料数': len(hit),
                      **{y: by.get(y, 0) for y in years}, unit: len({info[s][2] for s in hit}), '出題率%': round(100 * len(hit) / N, 1), '検出パターン': k['検出パターン']})
    if MODE == 'koukou':
        krows.sort(key=lambda r: -r['出題資料数'])
    for n, r in enumerate(krows, 1):
        r['順位'] = n
    kcols = ['順位', '分野', '単元', '難度', '問い', '模範解答', '出題資料数'] + years + [unit, '出題率%', '検出パターン']
    if MODE == 'koukou':
        for r in krows:
            r['検出資料数(キーワード一致)'] = r.pop('出題資料数')
        kcols[kcols.index('出題資料数')] = '検出資料数(キーワード一致)'
    if MODE == 'chugaku':
        # 学校公開の問題冊子には模範解答が無いため、回数は参考値。順位は付けず元の並び（分野順）のままにする
        for r in krows:
            r['問題文での検出数(参考)'] = r.pop('出題資料数'); r.pop('出題率%'); r.pop('順位')
            for y in years: r.pop(y)
            r.pop(unit)
        kcols = ['分野', '単元', '難度', '問い', '模範解答', '問題文での検出数(参考)', '検出パターン']
    with open(f'{out}/kijutsu_teiban.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, kcols); w.writeheader(); w.writerows(krows)
    json.dump(krows, open(f'{out}/kijutsu_teiban.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # 収録範囲
    with open(f'{out}/coverage.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['資料ID', '年度', '都道府県' if MODE == 'koukou' else '学校', '集計に使用', '日本語文字数', '取得方式', '出典URL'])
        for s in slots:
            meta = s[6]
            url = meta.get('url') or meta.get('year_url', '')
            w.writerow([s[0], s[1], s[2], 'はい' if s[0] in info else 'いいえ（文字数不足）', len(JP.findall(s[3])), s[5], url])
    json.dump({'正答表を分離できた資料数': sum(1 for s_ in good if s_[4]), '資料数': N, '年度別': dict(nyear), '用語数': len(terms), '記述数': len(kij)}, open(f'{out}/summary.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(MODE, 'slots', len(slots), 'good', N, dict(nyear))
    for r in rows[:25]:
        print(r['順位'], r['用語'], r['出題資料数'], r['延べ出現回数'])
    print('zero', sum(1 for r in rows if r['出題資料数'] == 0))
    nans = sum(1 for s_ in good if s_[4])
    print('正答表を分離できた資料', nans)


main()
