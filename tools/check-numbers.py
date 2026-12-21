# -*- coding: utf-8 -*-
"""画面に書いてある数が、データの数と合っているかを点検する。

この種のずれを何度も出している（入口の「読解45本」「聴解57問」「文型457」、
新人コースの「語彙662語」「文型117項目」、漢字画面の説明文「612字」など）。
教材を足すたびに手で直していると、必ずどこかが残る。ここで一度に点検する。

    python3 tools/check-numbers.py

出るのは「データではこう、画面ではこう」という対応だけ。直すのは手で行う。
"""
import json, io, os, re, glob, sys, collections

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
def L(p): return json.load(io.open(R + p, encoding='utf-8'))

# ---------- データの数を出す ----------
kan = L('kanji-data.json')['kanji']
KC = collections.Counter()
for x in kan:
    KC[x['level']] += 1
    for a in x.get('also', []): KC[a] += 1
KTOTAL = len(kan)

vidx = L('vocab.json')
VTOTAL = sum(f['count'] for f in vidx['files'])
VC = {f['level']: f['count'] for f in vidx['files']}

# 週に割り当てられている文型を レベルごとに数える（コースが教える数）
def _sched():
    import glob as _g
    lv = {}
    for f in _g.glob(R + 'bunpo/grammar-*.json'):
        for g in json.load(io.open(f, encoding='utf-8'))['grammar']:
            lv[g['id']] = g['level']
    W = json.load(io.open(R + 'bunpo/weeks.json', encoding='utf-8'))['courses']
    out = {}
    for c in W:
        ids = set()
        for _w, v in W[c]['weeks'].items():
            ids.update(v)
        out[c] = collections.Counter(lv.get(i, '?') for i in ids)
    return out


SCHED = _sched()

# 語彙も同じ。コースが教えるのは **週に割り当てた語**であって、データの総数ではない
def _schedv():
    import glob as _g
    lv = {}
    for f in _g.glob(R + 'vocab-*.json'):
        if f.endswith('/vocab.json'):
            continue
        try:
            d = json.load(io.open(f, encoding='utf-8'))
        except Exception:
            continue
        for w in d.get('words', []):
            lv.setdefault(w['word'], w['level'])
    KW = json.load(io.open(R + 'kanji-weeks.json', encoding='utf-8'))['courses']
    out = {}
    for c in KW:
        ids = set()
        for _w, xs in KW[c].get('vocab', {}).items():
            ids.update(xs)
        out[c] = collections.Counter(lv.get(i, '?') for i in ids)
    return out


SCHEDV = _schedv()
GC = collections.Counter()
for f in glob.glob(R + 'bunpo/grammar-*.json'):
    for g in L(os.path.relpath(f, R))['grammar']:
        GC[g['level']] += 1
        for a in g.get('also', []): GC[a] += 1
GTOTAL = sum(1 for f in glob.glob(R + 'bunpo/grammar-*.json')
             for g in L(os.path.relpath(f, R))['grammar'])

DB = DQ = 0
for f in sorted(glob.glob(R + 'dokkai/reading-*.json')):
    j = L(os.path.relpath(f, R))
    ps = j['passages'] if isinstance(j, dict) and 'passages' in j else j
    DB += len(ps); DQ += sum(len(p.get('questions', [])) for p in ps)

ch = io.open(R + 'choukai/index.html', encoding='utf-8').read()
CD = json.loads(re.search(r'DATA\s*=\s*(\[[\s\S]*?\n\]);', ch).group(1))
CTOTAL = sum(len(p['items']) for p in CD)
CJLPT = sum(len(p['items']) for p in CD[3:])      # 4つ目からが JLPT形式

n3 = io.open(R + 'n3.html', encoding='utf-8').read()
# 書き方が 2通り混ざっている（"t": "q" と "t":"q"）ので、空白を見ないで数える
NQ = len(re.findall(r'"t"\s*:\s*"q"', n3))

teg = L('tegaki-data.json')
TCHARS = len(teg['chars'])

print('■ データの数')
print('  漢字 %d字  %s' % (KTOTAL, dict(KC)))
print('  語彙 %d語  %s' % (VTOTAL, VC))
print('  文型 %d項目  %s' % (GTOTAL, dict(GC)))
print('  読解 %d本・%d問' % (DB, DQ))
print('  聴解 %d問（うちJLPT形式 %d問）' % (CTOTAL, CJLPT))
print('  100日コース %d問' % NQ)
print('  手書き %d字' % TCHARS)
# 紙の教材は12点。2026-10-12 に 答え入りの8点を ドライブへ移したので、
# **リポジトリのファイル数だけでは数えられない**。移した分を足して数える
# （教材が12点あることは変わらない。置き場所が分かれただけ）。
import importlib.util as _ilu
_sp = _ilu.spec_from_file_location('ao', R + 'tools/check-answers-out.py')
_ao = _ilu.module_from_spec(_sp); _sp.loader.exec_module(_ao)
KAIGO_HERE = len(glob.glob(R + 'kaigo/*.pdf'))
KAIGO_DRIVE = len([f for f in _ao.OUT if f.startswith('kaigo/')])
KAIGO = KAIGO_HERE + KAIGO_DRIVE
print('  紙の教材 %d点（この場所 %d点 ＋ ドライブ %d点）' % (KAIGO, KAIGO_HERE, KAIGO_DRIVE))

# ---------- 画面に書いてある数と突き合わせる ----------
# (ファイル, 探す形, あるべき数, 何の数か)
# 画面の「札ごとの字数」は、**also（こちらでも出す札）を足した数**です。
# N2で絞ると、介護の札が本体で also:N2 の47字も出るので 320+47=367字。
# 一度ここを取りちがえて、正しかった注記（N2 367字）を 320字に直してしまいました。
# 正は kanji.json の level_totals（split-data.py が数えたもの）。
KLV = L('kanji.json')['level_totals']
KTOT = KTOTAL                      # 字の実体の数（重なりを 1つと数える）
# **「参考」は どのコースでも 教えない字**（2026-12-21・SPEC 2.6-z117）。
# 語彙に 出てくるのに 札が 無かった654字。画面では「学ぶのは◯字」と 分けて 出し、
# 「覚えた率」の 分母にも 入れない。ここでも 分けて 数える。
KLEARN = sum(1 for x in kan if x.get('level') != '参考')
KSANKO = KTOTAL - KLEARN
KCOURSE = KLV['N5'] + KLV['N4'] + KLV['N3']
VTOT = sum(VC.values())

CHECKS = [
    ('index.html', r'const GTOTAL = (\d+)',        GTOTAL, '文型の合計'),
    ('kaigo/index.html', r'全(\d+)点・印刷して使います', KAIGO, '紙の教材の点数（紙メニュー）'),
    ('index.html', r'文の形。(\d+)文型',             GTOTAL, '文型の合計（説明文）'),
    ('index.html', r'DTOTAL = (\d+)',              DB,     '読解の本数'),
    ('index.html', r'CTOTAL = (\d+)',              CTOTAL, '聴解の問数'),
    ('index.html', r'VTOTAL = (\d+)',              VTOTAL, '語彙の控え'),
    ('index.html', r'読んだ文章 0 / (\d+) 本',      DB,     '読解の本数（表示）'),
    ('index.html', r'答えた問題 0 / (\d+) 問',      CTOTAL, '聴解の問数（表示）'),
    ('index.html', r'読んで答える。(\d+)本・(\d+)問', (DB, DQ), '読解の説明'),
    ('index.html', r'即時応答など\）。(\d+)問',      CTOTAL, '聴解の説明'),
    ('index.html', r'5形式(\d+)問',                CJLPT,  'JLPT形式の問数'),
    ('index.html', r'第1〜14週・([\d,]+)問',        NQ,     '100日コースの問数'),
    ('index.html', r'収録 ([\d,]+)字',              TCHARS, '手書きの字数'),
    # **2026-12-08（z101）で 期の 区切りが 変わった。**
    # N5・N4は 第1〜6週の「復習」に まとめ、N3は 第7〜28週（22週）。
    # 画面の 文言も 書き直したので、見る所も 合わせた。
    ('shinjin/index.html', r"n:'(\d+)項目を6週で'",  GC['N4'], '新人コース N4文型'),
    ('shinjin/index.html', r"n:'([\d,]+)語を6週で", SCHEDV['shinjin']['N5'] + SCHEDV['shinjin']['N4'],
                                       '新人コース N5・N4語彙'),
    ('shinjin/index.html', r'N4の語彙(\d+)語・文型(\d+)項目',
                                       (SCHEDV['shinjin']['N4'], SCHED['shinjin']['N4']), '新人コース 第2期のねらい'),
    ('shinjin/index.html', r"n:'(\d+)字を6週で一周'", KC['N5'] + KC['N4'], '新人コース N5・N4漢字'),
    ('shinjin/index.html', r"n:'(\d+)字を22週で（第28週まで）'",   KC['N3'], '新人コース N3漢字'),
    # 入口メニューの説明文と、漢字画面の注記。ここは **見ていなかったので**
    # 「漢字1,066字と言葉6,272語」のまま 古くなっていた（語彙は6,309語だった）。
    ('index.html', r'漢字([\d,]+)字（学ぶのは([\d,]+)字）と言葉([\d,]+)語',
                                       (KTOT, KLEARN, VTOT), '入口メニューの説明文'),
    ('kanji.html', r'上記データセットの分類（累計([\d,]+)字）',
                                       KCOURSE, '漢字画面 累計'),
    ('kanji.html', r'N5 ([\d,]+)字・N4 ([\d,]+)字・N3 ([\d,]+)字・N2 ([\d,]+)字・介護 ([\d,]+)字'
                   r'・記録 ([\d,]+)字',
                                       (KLV['N5'], KLV['N4'], KLV['N3'], KLV['N2'],
                                        KLV['介護'], KLV['記録']), '漢字画面 レベルの内訳'),
    # 仕様書の1枚目の表。ここも見ていなかったので「4,558語」のまま古くなっていた。
    ('SPEC.md', r'\| 収録漢字 \| \*\*([\d,]+)字\*\*.*?の \*\*([\d,]+)字\*\*',
                                       (KTOTAL, KCOURSE), '仕様書 収録漢字'),
    ('SPEC.md', r'\| 収録語彙 \| \*\*([\d,]+)語\*\*', VTOT, '仕様書 収録語彙'),
    # 「用例」の行は 2026-09-29 の整備で表から消えた。代わりに
    # 新しく入った行（文型・読解・聴解・手書き）を見る
    ('SPEC.md', r'\| 収録文型・文法 \| \*\*([\d,]+)項目\*\*', GTOTAL, '仕様書 文型'),
    ('SPEC.md', r'\| 読解 \| \*\*([\d,]+)本・設問([\d,]+)問\*\*', (DB, DQ), '仕様書 読解'),
    ('SPEC.md', r'\| 聴解 \| \*\*([\d,]+)問\*\*', CTOTAL, '仕様書 聴解'),
    ('SPEC.md', r'手書き漢字検索\*\*（([\d,]+)字）', TCHARS, '仕様書 手書き'),
    ('kanji.html', r'重なる([\d,]+)字は、どちらで絞っても出ます。字の実体は([\d,]+)字',
                                       (sum(1 for x in kan if x.get('also')), KTOTAL),
                                       '漢字画面 重なりの数'),
    ('kanji.html', r'「参考」([\d,]+)字', KSANKO, '漢字画面 参考の字数'),
    ('index.html', r'学ぶのは([\d,]+)字', KLEARN, '入口メニュー 学ぶ字数'),
    # **「コースが教える数」は、データの総数ではなく 週に割り当てた数。**
    # N3の文型は 244項目あるが、新人コースが教えるのは 割り当てた 153項目。
    # データの総数と比べていたので、項目を足した日に 鳴った（2026-10-30）。
    ('shinjin/index.html', r"n:'(\d+)項目を22週で（第28週まで）'", SCHED['shinjin']['N3'],
                                       '新人コース N3文型'),
]

bad = []
print('\n■ 画面の数')
for f, pat, want, what in CHECKS:
    s = io.open(R + f, encoding='utf-8').read()
    m = re.search(pat, s)
    if not m:
        bad.append('%s：%s が 見つからない（書き方が変わった？）' % (f, what)); continue
    got = tuple(int(g.replace(',', '')) for g in m.groups())
    wants = want if isinstance(want, tuple) else (want,)
    ok = got == wants
    print('  %-20s %-22s 画面 %s ／ データ %s  %s'
          % (f, what, '・'.join(map(str, got)), '・'.join(map(str, wants)), 'OK' if ok else '←ちがう'))
    if not ok:
        bad.append('%s：%s が 画面 %s ／ データ %s'
                   % (f, what, '・'.join(map(str, got)), '・'.join(map(str, wants))))

# ---- 新人コースの週割りの形 ----
# N3の新しい分は 第13〜28週だけ。第29・30週は 模試の弱点直しと直前確認なので、
# 新しい漢字・語彙・文型を置かない（2.6-z14）。画面の文がここに依っている。
print('\n■ 週割りの形（新人コース）')
kw = json.load(io.open(R + 'kanji-weeks.json', encoding='utf-8'))['courses']['shinjin']
gw = json.load(io.open(R + 'bunpo/weeks.json', encoding='utf-8'))['courses']['shinjin']
for what, box in [('漢字', kw['kanji']), ('語彙', kw['vocab']), ('文型', gw['weeks'])]:
    empty = [w for w in range(13, 29) if not box.get(str(w))]
    extra = [w for w in (29, 30) if box.get(str(w))]
    tot = sum(len(box.get(str(w), [])) for w in range(1, 31))
    ok = not empty and not extra
    print('  %-4s 第13〜28週すべてに分がある：%s ／ 第29・30週は空：%s ／ 合計 %d'
          % (what, 'はい' if not empty else '第' + str(empty) + '週が空',
             'はい' if not extra else '第' + str(extra) + '週に分がある', tot))
    if not ok:
        bad.append('週割り %s：第13〜28週の空 %s ／ 第29・30週の残り %s' % (what, empty, extra))

# ---- 例文の形 ----
# 例文は **JLPT形式の練習問題を作るのに使う**（語のところを空欄にする）。
# そのため「その語が 例文の中に ちょうど1回 出る」必要がある。
# 出てこない（活用形で書いた）と、**その語は問題に出なくなる**。エラーは出ない。
# 実際に「申し出る／治す／楽しむ／回す」を 活用形のまま書いて 4件出した。
# 活用形で書くときは ["文", "文中の形", "その読み"] の形にする。
print('\n■ 例文の形（語が 例文に ちょうど1回 出るか）')
SENT = L('sentences.json')['sentences']
ng = []
for w in L('vocab-data.json')['words']:
    v = SENT.get(w['word'])
    if v is None:
        continue
    s_, sur = (v, w['word']) if isinstance(v, str) else (v[0], v[1])
    if s_.count(sur) != 1:
        ng.append('%s（%d回）：%s' % (w['word'], s_.count(sur), s_))
print('  例文のある語 %d ／ 形がおかしい %d' % (len(SENT), len(ng)))
for x in ng[:10]:
    print('    ', x)
if ng:
    bad.append('例文の形：%d語で 語が 例文に ちょうど1回 出ていない' % len(ng))

# ---- 使用説明書の 文型の表と、実習生へ配る案内文 ----
# ここは **検査が見ていなかった**。「合計466項目」「漢字1,066字」「言葉4,558語」が
# そのまま残り、持ち主に「書き直さなくていいですか」と聞かれるまで気づかなかった
# （2026-11-03）。案内文は **実習生にそのまま渡す文**なので、古いと直接困る。
print('\n■ 使用説明書の 文型の表と 案内文')
_man = io.open(R + 'MANUAL.md', encoding='utf-8').read()
# **★の問の数も 見張る。**使用説明書に「462問（402＋60）」と 手で書いてあり、
# N3文型を 91項目 足したあとも 直っていなかった（2026-11-03c）。
# 画面（bunpo/index.html）が ★を 作る条件と 同じ数え方にする：
#   並べ替えのうち **部品がちょうど4つ**のもの ＋ star.json の手書き
_g4 = 0
for _f in json.load(io.open(R + 'bunpo/grammar.json', encoding='utf-8'))['files']:
    for _x in json.load(io.open(R + 'bunpo/' + _f['file'], encoding='utf-8'))['grammar']:
        for _q in (_x.get('quiz') or []):
            if _q.get('type') == 'order' and len(_q.get('segments') or []) == 4:
                _g4 += 1
_hand = len(json.load(io.open(R + 'bunpo/star.json', encoding='utf-8'))['items'])

# **「形」の表は 行ごとに 見る。**合計だけを 見張っていたので、
# 合計は 合ったまま **7行 ぜんぶが ずれていた**（熟語 3,174→実際 3,147 など）。
# 辻褄合わせの「そのほか 25」まで 書いてあった（2026-11-06）。
# 画面の `wordForm()` と 同じ決め方で 数える。
_KJ = '\u4e00-\u9fff'


def _form(word, cat):
    t = re.sub(r'[（(].*?[）)]', '', str(word or '').split(';')[0]).strip()
    if re.search(r'[～〜]', t):
        return '語形成（～回・高～）'
    if cat == '声かけ' or re.search(r'[。！？]', t):
        return '声かけの言葉'
    if re.fullmatch('[' + _KJ + ']{2,}', t):
        return '熟語（漢字2字以上）'
    if re.fullmatch('[' + _KJ + ']', t):
        return '漢字1字'
    if re.search('[' + _KJ + ']', t):
        return '動詞・形容詞（漢字＋かな）'
    if re.search(r'[ァ-ヴ]', t):
        return 'カタカナ語'
    return 'かなの言葉'


_vw = json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))['words']
_fc = {}
for _w in _vw:
    _k = _form(_w['word'], _w.get('category'))
    _fc[_k] = _fc.get(_k, 0) + 1

for pat, want, what in (
        # 「| **合計** |」は 使用説明書に3つある（語彙の形・語彙のレベル・文型）。
        # 広い書き方だと いちばん上に当たるので、**後ろの文字で見分ける**
        (r'\| \*\*合計\*\* \| \*\*([\d,]+)\*\* \| N2 83項目', GTOTAL, '文型の表の合計'),
        (r'\| \*\*合計\*\* \| \*\*([\d,]+)\*\* \| \|', VTOTAL, '語彙の形の表の合計'),
        (r'\| \*\*合計\*\* \| \*\*([\d,]+)\*\* \| \*\*[\d,]+（', VTOTAL, '語彙のレベルの表の合計'),
        (r'・漢字([\d,]+)字（Kanji', KTOTAL, '案内文の漢字'),
        (r'・言葉([\d,]+)語＋介護', VTOTAL, '案内文の言葉'),
        (r'\*\*([\d,]+)問\*\*あります（文型データの並べ替えから', _g4 + _hand, '★の問の合計'),
        (r'文型データの並べ替えから([\d,]+)問', _g4, '★の並べ替えから作る数'),
        (r'を手で書いた([\d,]+)問', _hand, '★の手書きの数'),
        (r'このタブには\*\*([\d,]+)語\*\*が入っています', VTOTAL, '語彙タブの案内文')) + tuple(
        (r'\| \*\*' + re.escape(_k) + r'\*\* \| ([\d,]+) \|', _v, '形の表「%s」' % _k)
        for _k, _v in sorted(_fc.items())):
    m = re.search(pat, _man)
    if not m:
        bad.append('使用説明書：%s が 見つからない（書き方が変わった？）' % what)
        print('  %-14s 見つからない' % what)
        continue
    got = int(m.group(1).replace(',', ''))
    ok = got == want
    print('  %-14s 説明書 %d ／ データ %d  %s' % (what, got, want, 'OK' if ok else '←ちがう'))
    if not ok:
        bad.append('使用説明書：%s が 説明書 %d ／ データ %d' % (what, got, want))

# ---- 使用説明書に書いた「範囲表の合計」 ----
# ここは配り方を変えると必ずずれる。実際に 1,862語・267項目のまま古くなっていた。
print('\n■ 使用説明書の 範囲表の合計')
man = io.open(R + 'MANUAL.md', encoding='utf-8').read()
tot = {'漢字': sum(len(v) for v in kw['kanji'].values()),
       '語彙': sum(len(v) for v in kw['vocab'].values()),
       '文型': sum(len(v) for v in gw['weeks'].values())}
# **行を しぼってから 探す。**この形の 文は 説明書に いくつも ある。
# 2026-12-21 に N2コースの 説明を 足したら、そちらが 先に 当たって
# 「説明書 320 ／ データ 620」と 鳴った（SPEC 2.6-z120）。
# 見たいのは **新人コースの 範囲表（週ごとの学習範囲表.pdf）の 行**だけ。
_line = next((ln for ln in man.split('\n')
              if '週ごとの学習範囲表.pdf' in ln and '合計は' in ln), '')
m = re.search(r'漢字([\d,]+)字・語彙([\d,]+)語・文型([\d,]+)項目', _line)
if not m:
    bad.append('使用説明書：範囲表の合計が 見つからない（書き方が変わった？）')
    print('  見つからない')
else:
    got = [int(x.replace(',', '')) for x in m.groups()]
    for (what, want), g in zip(tot.items(), got):
        ok = want == g
        print('  %-4s 説明書 %d ／ データ %d  %s' % (what, g, want, 'OK' if ok else '←ちがう'))
        if not ok:
            bad.append('使用説明書 範囲表の%s：説明書 %d ／ データ %d' % (what, g, want))

# ---- 文型の目次（bunpo/grammar.json）の数 ----
# level_totals と total は 画面の分母に そのまま使われる。項目を足したのに
# ここを直さないと、学習状況が いつまでも 古い分母で出る。
# 実際に total が 461（本当は 464）・N4 が 117（本当は 121）のまま 残っていた。
print('\n■ 文型の目次（bunpo/grammar.json）の数')
gi = L('bunpo/grammar.json')
real, perlv = 0, {}
for f in gi['files']:
    for it in L('bunpo/' + f['file'])['grammar']:
        real += 1
        for lv in {it['level']} | set(it.get('also') or []):
            perlv[lv] = perlv.get(lv, 0) + 1
    if f['count'] != len(L('bunpo/' + f['file'])['grammar']):
        bad.append('文型 %s：目次 %d ／ データ %d'
                   % (f['file'], f['count'], len(L('bunpo/' + f['file'])['grammar'])))
print('  total       目次 %d ／ データ %d  %s'
      % (gi['total'], real, 'OK' if gi['total'] == real else '←ちがう'))
if gi['total'] != real:
    bad.append('文型 total：目次 %d ／ データ %d' % (gi['total'], real))
for lv, n in sorted(perlv.items()):
    g = gi['level_totals'].get(lv)
    print('  %-4s        目次 %s ／ データ %d  %s' % (lv, g, n, 'OK' if g == n else '←ちがう'))
    if g != n:
        bad.append('文型 level_totals %s：目次 %s ／ データ %d' % (lv, g, n))


# ---- 学習区分の表と データが そろっているか ----
# 表（tools/学習区分.csv）を直したあと --apply を忘れると、
# **表と画面が食い違ったまま**になる。ここで必ず気づけるようにする。
print('\n■ 学習区分（tools/学習区分.csv とデータ）')
import importlib.util
sp = importlib.util.spec_from_file_location('vs', R + 'tools/vocab-study.py')
vs = importlib.util.module_from_spec(sp)
sp.loader.exec_module(vs)
fld, wrd = vs.load_csv()
vw = L('vocab-data.json')['words']
ng = 0
cnt = {k: 0 for k in vs.LABEL}
for x in vw:
    if x['level'] not in vs.LEVELS:
        want = None
    else:
        want = wrd.get(x['word']) or fld.get(x.get('sub')) or vs.DEFAULT
        cnt[want] += 1
    got = x.get('study') or (vs.DEFAULT if want else None)
    if want != got:
        ng += 1
        if ng <= 5:
            print('   %s：表は「%s」／データは「%s」' % (x['word'], want, got))
print('  覚える %d ／ 意味が分かる %d ／ 参考 %d　食い違い %d'
      % (cnt['覚える'], cnt['意味が分かる'], cnt['参考'], ng))
if ng:
    bad.append('学習区分：表とデータが %d語 食い違う（python3 tools/vocab-study.py --apply）' % ng)


# ── 学習範囲表の 時間が 手書きに なっていないか（2026-12-08・SPEC 2.6-z100）──
# 持ち主から「1日15分となっていますが、15分の量ですか？」。
# **15分は 計算した数では なかった。**見出しに 1日15分・1日30分・
# 1日55分・1日65分と **そのまま 書いてあった**だけで、中身が 変わっても
# 動かなかった。しかも **前の中身でも 合っていなかった**
#   第1〜4週  紙 15分 ／ 本当は 41分
#   第5〜12週 紙 30分 ／ 本当は 66分
# いまは minutesOf() で 数えて 出している。手書きに 戻っていないか 見る。
gen = io.open(R + 'tools/hani/gen.js', encoding='utf-8').read()
print()
print('■ 学習範囲表の 時間')
for m in re.finditer(r'<span>[^<]*?(1日\s*\d+\s*(?:時間|分))[^<]*?</span>', gen):
    bad.append('tools/hani/gen.js：見出しに 時間が 直に 書いてあります「%s」'
               '── minutesOf() で 数えてください' % m.group(1))
if 'function minutesOf' not in gen:
    bad.append('tools/hani/gen.js に minutesOf() が ありません（時間を 数える所）')
print('   %s' % ('minutesOf() で 数えている' if 'function minutesOf' in gen else '**手書き**'))
# 説明の 文の 中の「合計○語」も 数えさせる（2026-12-16・z113）。
# 表の 合計は 数えていたのに、**説明の 文だけ `cm(4932)` と 手書き**で、
# 薬の名前を 42語 省いたら 紙に 4,932語 が 1か所 残った。
# **過去の 記録の 数は 別**。「12月8日の時点では 3,484語のうち 2,069語しか
# 入っていなかった」は いま 数え直しては いけない（数え直すと 歴史が 変わる）。
# z111・z113 で 2度 やってしまった しくじり。ここに 書いて 残す。
REKISHI = {'3484', '2069'}      # 2026-12-08 の 記録（z99）
for _m in re.finditer(r'cm\((\d{3,})\)', gen):
    if _m.group(1) in REKISHI:
        continue
    bad.append('tools/hani/gen.js：数が 直に 書いてあります「cm(%s)」'
               '── 割り当てから 数えてください' % _m.group(1))

# ── 読解・聴解が 週に 割り当ててあるか（2026-12-08・SPEC 2.6-z102）──
# 持ち主から「読解と聴解もですね、N3になったら、週に割り当ててやりましょう」。
# それまで **週ごとの割り当てが 無かった**。週テストには 読解4問・聴解4問が
# 出るのに、**いつ 準備するかが 範囲表に 書かれていなかった**。
print()
print('■ 読解・聴解の 週割り')
kwj = json.load(io.open(R + 'kanji-weeks.json', encoding='utf-8'))['courses']['shinjin']
for key, nm in (('dokkai', '読解'), ('choukai', '聴解')):
    if key not in kwj:
        bad.append('kanji-weeks.json の 新人コースに %s の 週割りが ありません' % nm)
        continue
    kara = [w for w in range(1, 29) if not kwj[key].get(str(w))]
    tot = sum(len(kwj[key].get(str(w), [])) for w in range(1, 31))
    print('   %s 合計%3d  第1〜28週で 空の週 %d' % (nm, tot, len(kara)))
    if kara:
        bad.append('%s：第1〜28週のうち %d週が 空です（第%s週）'
                   % (nm, len(kara), '・'.join(map(str, kara[:6]))))

# ── 介護の語が 復習期に 混ざっていないか（2026-12-09・SPEC 2.6-z103）──
# 持ち主から「介護、記録、現場の語彙は、N5N4のおさらいが終わるまでは
# 上げなくていいです」。第1〜6週は **N5・N4を 思い出す**期なので、
# そこへ 新しい 介護の語を 重ねると **おさらいが おさらいに ならない**。
print()
print('■ 第1〜6週に 介護・記録・現場の語が 無いか')
_vb = {}
for _f in sorted(glob.glob(R + 'vocab-*.json')):
    if _f.endswith('/vocab.json'):
        continue
    for _w in json.load(io.open(_f, encoding='utf-8')).get('words', []):
        _vb.setdefault(_w['word'], _w.get('level'))
_kwj = json.load(io.open(R + 'kanji-weeks.json', encoding='utf-8'))['courses']['shinjin']
_mix = []
for _w in range(1, 7):
    for _x in _kwj['vocab'].get(str(_w), []):
        if _vb.get(_x) in ('介護', '記録', '現場'):
            _mix.append('第%d週 %s' % (_w, _x))
print('   混ざっている語 %d' % len(_mix))
if _mix:
    bad.append('第1〜6週（N5・N4のおさらい）に 介護・記録・現場の語が %d語 あります（%s…）'
               % (len(_mix), '・'.join(_mix[:4])))
# 第7〜28週に 1,448語 ぜんぶ 入っているか
_g = sum(1 for _w in range(7, 29) for _x in _kwj['vocab'].get(str(_w), [])
         if _vb.get(_x) in ('介護', '記録', '現場'))
_all = sum(1 for _v in _vb.values() if _v in ('介護', '記録', '現場'))
print('   第7〜28週に %d／%d語' % (_g, _all))
if _g != _all:
    bad.append('介護・記録・現場の語が 第7〜28週に %d語しか ありません（ぜんぶで %d語）'
               % (_g, _all))

# ── 研修の手引きが 数を 手で書いていないか（2026-12-11・SPEC 2.6-z104）──
# 持ち主に「仕事で聞こえた言葉を1日1つメモ」の 使い方を 聞かれて 開いたら、
# `tools/howto/kensyu.js`（職員用の 研修の手引き）が **12月8日からの
# 変更に 追いついていなかった**（第1期1〜4週・1日15分・N3 1,000語を18週で…）。
# **全部 手で 書いてあった。**数える形に 直したので、戻っていないか 見る。
print()
print('■ 研修の手引き（kensyu.js）')
_ks = io.open(R + 'tools/howto/kensyu.js', encoding='utf-8').read()
if 'function stat(' not in _ks:
    bad.append('tools/howto/kensyu.js に stat() が ありません（数を 数える所）')
for _m in re.finditer(r"min:\s*'1日\s*\d+\s*(?:時間|分)", _ks):
    bad.append('tools/howto/kensyu.js：期の 時間が 直に 書いてあります「%s」'
               '── stat() で 数えてください' % _m.group(0))
# 期の 区切りが gen.js と そろっているか
_gj = io.open(R + 'tools/hani/gen.js', encoding='utf-8').read()
_g = re.search(r"const PHASE = w => w<=(\d+) \? '[^']+' : w<=(\d+)", _gj)
_k = re.findall(r'\{ from:(\d+), to:(\d+),', _ks)
if _g and len(_k) >= 2:
    if (_k[0][1], _k[1][1]) != (_g.group(1), _g.group(2)):
        bad.append('研修の手引きの 期（〜%s週・〜%s週）が 学習範囲表（〜%s週・〜%s週）と ちがいます'
                   % (_k[0][1], _k[1][1], _g.group(1), _g.group(2)))
    else:
        print('   期の区切り 第1〜%s週／〜%s週 … 学習範囲表と 同じ' % (_k[0][1], _k[1][1]))

# ── 100日コースの 週が 実在するか（2026-12-12・SPEC 2.6-z105）──
# z101 で 期の区切りを 16→10 に したとき、第11〜30週を 100日コースに して
# しまい、紙に **100日コース 第15〜20週**と 印刷されていた。
# `n3.html` の WEEKS は **第1〜14週まで**で、第15週から先は 存在しない。
print()
print('■ 100日コースの 週')
_n3 = io.open(R + 'n3.html', encoding='utf-8').read()
_i = _n3.find('WEEKS = {')
_mx = 0
if _i >= 0:
    try:
        _d = json.loads(_n3[_i + len('WEEKS = '):_n3.index('};', _i) + 1])
        _mx = max(int(k) for k in _d)
    except Exception:
        pass
if not _mx:
    bad.append('n3.html の WEEKS が 読めません（100日コースの 週数が 分からない）')
else:
    _gj2 = io.open(R + 'tools/hani/gen.js', encoding='utf-8').read()
    _m = re.search(r"'100日コース 第'\s*\+\s*\(w-(\d+)\)", _gj2)
    if not _m:
        bad.append('tools/hani/gen.js に 100日コースの 起点が 見あたりません')
    else:
        _start = int(_m.group(1))
        _last = 30 - _start                      # 第30週で 何週目に なるか
        print('   n3.html に %d週ぶん ／ 紙は 第%d週まで 出る' % (_mx, _last))
        if _last > _mx:
            bad.append('100日コースは %d週しか 無いのに、紙には 第%d週まで 出ます'
                       '（tools/hani/gen.js の 起点 w-%d）' % (_mx, _last, _start))

# ── 使い方の案内（A4 1枚）が 数を 手で書いていないか（2026-12-12・z105）──
# 持ち主から「古いまま取り残されている紙がないか、一度まとめて点検して
# ください」。点検したら **この1枚が いちばん 古かった**（2026年9月のまま）。
#   漢字746字→1,144字 ／ 言葉4,559語→6,667語 ／ 文型376→558項目
#   読解45本98問→80本224問 ／ 聴解48問→143問
# **作り手が 無く、手で 書いてあった。**tools/annai.py を 作って 数える形に した。
print()
print('■ 使い方の案内（A4 1枚）')
_ap = R + 'tools/annai.py'
if not os.path.exists(_ap):
    bad.append('tools/annai.py が ありません（使い方の案内を 数える道具）')
else:
    _a = io.open(_ap, encoding='utf-8').read()
    if 'overview.gather' not in _a:
        bad.append('tools/annai.py が overview.gather() を 使っていません（数を 二重に 持たない）')
    for _m in re.finditer(r"'(漢字|言葉|文型)\s*[0-9,]{3,}", _a):
        bad.append('tools/annai.py に 数が 直に 書いてあります「%s」' % _m.group(0))
    print('   overview.gather() から 数えている')

# ── なりたち（2026-12-15・SPEC 2.6-z106）──────────────
# 持ち主から「解り難い語彙や熟語、文型を詳しく説明してくれるメニューを
# 作りたい」。**データを 1字も 足さずに 出せるもの**から 始めた。
# 漢字データの 字ごとの意味を つないで 熟語の意味を 見せる。
# 画面が これを 落としていないか、何語に 出るかを 見る。
print()
print('■ なりたち（熟語の 字の意味を つなぐ）')
_kh = io.open(R + 'kanji.html', encoding='utf-8').read()
for _need, _what in [('function showNari', 'showNari()'),
                     ("id=\"vmNari\"", 'vmNari の 入れもの'),
                     ('showNari(w);', 'カードを 開いたときの 呼び出し')]:
    if _need not in _kh:
        bad.append('kanji.html に %s が ありません（なりたちが 出なくなります）' % _what)
_kch = {c['character'] for c in json.load(io.open(R + 'kanji-data.json', encoding='utf-8'))['kanji']}
_n = 0
for _w in json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))['words']:
    _cs = [c for c in _w['word'] if '\u4e00' <= c <= '\u9fff']
    if len(_cs) >= 2 and all(c in _kch for c in _cs):
        _n += 1
print('   出せる語 %s語' % format(_n, ','))
# 漢字データが やせると 出なくなるので、下限を 置く
if _n < 3000:
    bad.append('なりたちが 出せる語が %d語に 減りました（前は 3,169語）。'
               '漢字データが やせていないか 見てください' % _n)

# ── 文から 難しい言葉を ひろう（2026-12-16・SPEC 2.6-z109）────
# 申し送りや 貼り紙の 文を そのまま 検索の箱に 入れると、
# 中の 言葉を 難しい順に 出す。語彙の タブの 中に 入れてある
# （タブは 増やさない。まとまり10・ボタン25は 別の検査が 見張っている）。
print()
print('■ 文から 難しい言葉を ひろう')
for _need, _what in [('function bunHiroi', 'bunHiroi()（文から 語を ひろう）'),
                     ('function looksBun', 'looksBun()（文かどうかを 見る）'),
                     ('function renderBun', 'renderBun()（出すところ）'),
                     ('id="vBun"', 'vBun の 入れもの'),
                     ("renderBun($('#vq').value.trim());", 'renderVocab() からの 呼び出し'),
                     ('BUNSORT_N !== VOCAB.length', '語が 増えたら 並べ直すところ')]:
    if _need not in _kh:
        bad.append('kanji.html に %s が ありません（文を 貼っても 何も 出ません）' % _what)
# 入れものは 検索の箱の すぐ下。絞りこみの 下に 落ちると 見えなくなる。
_iq, _ib, _ic = (_kh.find('id="vq"'), _kh.find('id="vBun"'), _kh.find('id="vLvChips"'))
if not (-1 < _iq < _ib < _ic):
    bad.append('vBun が 検索の箱の すぐ下に ありません'
               '（下に 落ちると 文を 貼った人に 見えません）')
print('   ひろう・出す・呼び出し・置き場所 そろっている')

# ── 1日の 時間に 100日コースが 入っているか（2026-12-16・z112）────
# 持ち主から「途中で100日コースになっている。N3を十分にフォローできてるか」。
# 範囲は 100% 入っていた。足りて いなかったのは **時間の 書き方**。
# 第17〜30週の「1日1時間46分」は 漢字・語彙・文型・読解・聴解だけの 数で、
# **100日コースが 1分も 入っていなかった**。入っていない ものから 40分を
# 抜いて 勉強会に あてていたので、100日コースの ぶんが 紙から 消えていた。
# 持ち主の 判断は「**時間表記だけ直す**」。範囲は 削らない。
print()
print('■ 1日の 時間（100日コースを 入れて 数える）')
_MIN = {'N5': (1.0, 1.5, 2.5), 'N4': (1.0, 1.5, 2.5)}      # 復習：語・字・文型
_NEW = (2.5, 3.0, 5.0)                                      # 新規
_C = json.load(io.open(R + 'kanji-weeks.json', encoding='utf-8'))['courses']['shinjin']
# **`['weeks']` を 忘れると 文型が まるごと 0分に なる**（静かに ずれる）。
# はじめ 忘れて いて、1日あたり 11分 少なく 数えていた。下の ① で 見張る。
_BW = json.load(io.open(R + 'bunpo/weeks.json', encoding='utf-8'))['courses']['shinjin']['weeks']
if not _BW:
    bad.append('bunpo/weeks.json の 新人コースに 週が ありません')
_KLV, _VLV = {}, {}
for _k in json.load(io.open(R + 'kanji-data.json', encoding='utf-8'))['kanji']:
    _KLV[_k['character']] = _k.get('jlpt') or _k.get('level')
for _f in sorted(glob.glob(R + 'vocab-*.json')):
    _d = json.load(io.open(_f, encoding='utf-8'))
    if isinstance(_d.get('words'), list):
        for _w in _d['words']:
            _VLV.setdefault(_w['word'], _w.get('level'))
_GLV = {}
for _f in glob.glob(R + 'bunpo/grammar-*.json'):
    for _g in (json.load(io.open(_f, encoding='utf-8')).get('grammar') or []):
        _GLV[_g['id']] = _g.get('level')

# 100日コースの 1日ぶん（tools/hyaku-min.js と 同じ ものさしで 数える）
_n3 = io.open(R + 'n3.html', encoding='utf-8').read()
_i = _n3.index('var WEEKS = ') + len('var WEEKS = ')
_W100 = json.loads(_n3[_i:_n3.index('\n', _i)].strip().rstrip(';'))


def _hyaku(w):
    n = w - 16
    if n < 1 or str(n) not in _W100:
        return 0
    if n >= 13:
        return round(140 / 7)          # 模試は 140分を 週1回
    _d = _W100[str(n)]['days']
    _p = _v = _g = 0
    for _dd in _d:
        for _b in _dd['blocks']:
            if _b.get('t') == 'passage': _p += 1
            elif _b.get('t') == 'table':
                _v += len(re.findall(r'<tr><td>\d+</td>', str(_b['v'])))
            elif _b.get('t') == 'p' and re.search(r'<b>[①-⑩]', str(_b.get('v') or '')):
                _g += 1
    return round((_p * 8 + _v * 2.5 + _g * 5) / len(_d))


# ① **どれか 一つが まるごと 0 なら、読み方を まちがえている。**
#    静かに 0分に なって、時間が 少なく 出る（実際に やってしまった）。
_CNT = {'漢字': sum(len(v) for v in _C['kanji'].values()),
        '語彙': sum(len(v) for v in _C['vocab'].values()),
        '文型': sum(len(v) for v in _BW.values()),
        '読解': sum(len(v) for v in _C['dokkai'].values()),
        '聴解': sum(len(v) for v in _C['choukai'].values())}
for _nm, _v in _CNT.items():
    if not _v:
        bad.append('週べつの %s が 0件です（ファイルの 読み方を まちがえています）' % _nm)
print('   週に 配った もの：' + '／'.join('%s%s' % (k, format(v, ',')) for k, v in _CNT.items()))


def _permin(a, b):
    m = 0.0
    for w in range(a, b + 1):
        for x in _C['kanji'].get(str(w), []):
            m += _MIN.get(_KLV.get(x), _NEW)[1]
        for x in _C['vocab'].get(str(w), []):
            m += _MIN.get(_VLV.get(x), _NEW)[0]
        for x in _BW.get(str(w), []):
            m += _MIN.get(_GLV.get(x if isinstance(x, str) else x.get('id')), _NEW)[2]
        for x in _C['dokkai'].get(str(w), []):
            m += 5 if x.get('level') in ('N5', 'N4') else 8
        m += len(_C['choukai'].get(str(w), [])) * 3
    n = b - a + 1
    return round(m / n / 5) + round(sum(_hyaku(w) for w in range(a, b + 1)) / n)


def _hm(m):
    return '%d時間%02d分' % (m // 60, m % 60) if m >= 60 else '%d分' % m


_P1, _P2, _P3 = _permin(1, 6), _permin(7, 16), _permin(17, 28)
print('   第1〜6週 1日%s ／ 第7〜16週 1日%s ／ 第17〜28週 1日%s'
      % (_hm(_P1), _hm(_P2), _hm(_P3)))
_sh = io.open(R + 'shinjin/index.html', encoding='utf-8').read()
for _ph, _want in (('N5・N4の復習', _P1), ('N3へ切りかえる', _P2), ('100日コース', _P3)):
    _m = re.search(r"name:'%s', min:'1日([^'（]+)" % re.escape(_ph), _sh)
    if not _m:
        bad.append('shinjin/index.html に「%s」の 1日の 時間が ありません' % _ph)
    elif _m.group(1) != _hm(_want):
        bad.append('shinjin/index.html の「%s」は 1日%s ですが、数えると %s です'
                   % (_ph, _m.group(1), _hm(_want)))
# 100日コースの ぶんを 足しているか（足さないと 第3期が 第2期より 軽く 見える）
# **require の 行にも hyakuMin と 書いてある。**名前を 数えるだけだと、
# 呼び出しを 消しても 鳴らない（check-kanren.py で 同じ しくじりを した・z108）。
# **呼び出しの 回数**で 見る。
for _f, _what in (('tools/hani/gen.js', '学習範囲表'),
                  ('tools/howto/kensyu.js', '研修の手引き'),
                  ('tools/howto/shinjin.js', '新人コースの使い方')):
    _s = io.open(R + _f, encoding='utf-8').read()
    if len(re.findall(r'hyakuMin\(\s*w\s*\)', _s)) < 1:
        bad.append('%s（%s）が 100日コースの 分を 足していません' % (_f, _what))
# **総覧（overview.py）も 同じ 数を 出すか**（2026-12-19・z114）。
# ここと overview.py は **別々に 数えている**。わざと 二重に 持っており、
# 食いちがったら どちらかが まちがっている。
try:
    sys.path.insert(0, R + 'tools')
    import overview as _ov
    _om = _ov.gather()['mins']
    for _k, _v in (('1-6', _P1), ('7-16', _P2), ('17-28', _P3)):
        if _om.get(_k) != _v:
            bad.append('第%s週の 1日が overview.py では %s分、ここでは %d分です'
                       % (_k, _om.get(_k), _v))
except Exception as _e:                                  # noqa: BLE001
    bad.append('overview.py の 1日の分が 読めません：%s' % _e)

if _P3 <= _P2:
    bad.append('第17〜28週（%s）が 第7〜16週（%s）より 重くありません。'
               '100日コースの 分が 抜けていないか 見てください' % (_hm(_P3), _hm(_P2)))

print('\n' + '=' * 62)
print('合っていないところ:', len(bad))
for b in bad: print('  -', b)
print('=' * 62)
sys.exit(1 if bad else 0)
