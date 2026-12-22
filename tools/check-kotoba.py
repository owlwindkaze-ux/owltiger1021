#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""**要注意語の例文**を見張る（SPEC 2.6-z59）。

JLPT N3・N4には「泥棒・戦争・自殺・殺す・殴る・爆発・犯罪・死体」のような
**事件やけがの語**が正規に入っている。試験に出るので外せない。
外せないが、**例文は選べる**。介護施設の実習生が練習問題で読むものなので、
生々しい文ではなく、**ふせぐ・気をつける・言い方を知る**の形にしてある。

ここで見るのは、その例文が **人が決めたとおりのまま**かどうか。
ちがっていたら鳴る。悪いとは決めつけない ──
**人が見て、よければこのファイルの文を書きかえる**ための見張り。

    python3 tools/check-kotoba.py
"""
import io
import json
import re
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

# 人が決めた例文。ここを直すときは、**なぜ直すのかをSPECに書く**。
OK = {
    '泥棒': '泥棒に入られないように、戸じまりを確かめます。',
    '戦争': '利用者さんから戦争の話をうかがいました。',
    '自殺': '自殺をふせぐ相談まどぐちです。',
    '殺す': '虫を殺す薬です。',
    '殴る': '人を殴ってはいけません。',
    '爆発': 'ガスの爆発をふせぐため、火の元を確かめます。',
    '犯罪': '犯罪をふせぐ活動です。',
    '死体': '「死体」はかたい言い方です。施設では「ご遺体」と言います。',
}

ng = []
bad = ng.append

S = json.load(io.open(R + 'sentences.json', encoding='utf-8'))['sentences']

print('■ 要注意語の例文 %d語' % len(OK))
for w, want in sorted(OK.items()):
    got = S.get(w)
    if got is None:
        bad('%s の例文がありません（語そのものが消えた？）' % w)
        continue
    # 配列のときは [例文, 文中の形, その読み]
    txt = got[0] if isinstance(got, list) else got
    mark = '○' if txt == want else '✗'
    print('   %s %s　%s' % (mark, w, txt))
    if txt != want:
        bad('%s の例文が変わっています\n        いま: %s\n        決めた: %s' % (w, txt, want))
    # 練習問題は 文中の語を 伏せて出す。だから語（配列のときは
    # [例文, 文中の形, 読み] の**文中の形**）が 文の中に無いといけない。
    # 「殴る」は文中では「殴って」なので、見出し語そのままでは見つからない。
    need = got[1] if isinstance(got, list) and len(got) > 1 else w
    if need not in txt:
        bad('%s（文中の形「%s」）が例文の中にありません'
            '（練習問題で語を伏せられません）' % (w, need))

# 語そのものが語彙データから消えていないか（消すのは決めていない）
VD = json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))
words = set()


def walk(o):
    if isinstance(o, dict):
        if 'word' in o:
            words.add(o['word'])
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


walk(VD)
gone = [w for w in OK if w not in words]
if gone:
    bad('語彙データから消えています %s（JLPTの正規の語なので残す）' % '・'.join(gone))

# ── 尼語の訳で、**一語だけだと別の意味になる**もの ──────────────
# 「mantan」は `mantan presiden`（前大統領）のように **名詞の前に付ける**形なら
# 正しいが、**一語だけ**だと ふだんの話し言葉では「元恋人」を指す。
# 「旧＝lama, mantan」と書いてあり、持ち主が見つけた（2026-10-30）。
# だから「mantan」は **必ず `~` といっしょ**でなければいけない。
PREFIX_ONLY = {
    'mantan': '一語だけだと「元恋人」の意味になる。`mantan ~` の形で使う',
}
print()
print('■ 一語だけだと別の意味になる尼語')
seen_pref = []


def scan(path):
    d = json.load(io.open(R + path, encoding='utf-8'))

    def go(o):
        if isinstance(o, dict):
            mid = o.get('meaning_id')
            if isinstance(mid, str):
                for w, why in PREFIX_ONLY.items():
                    if not re.search(r'\b%s\b' % w, mid):
                        continue
                    # **訳の中のどこかに `~` があること。**「前に付ける語だ」と
                    # 分かる書き方になっていれば よい。無ければ 一語で立っている。
                    if '~' in mid or '〜' in mid:
                        seen_pref.append((o.get('word') or o.get('character'), mid))
                    else:
                        bad('%s の「%s」で %s が一語で使われています（%s）\n'
                            '        いま: %s'
                            % (path, o.get('word') or o.get('character') or '?',
                               w, why, mid))

    def walk2(o):
        if isinstance(o, dict):
            go(o)
            for v in o.values():
                walk2(v)
        elif isinstance(o, list):
            for v in o:
                walk2(v)
    walk2(d)


for p in ('vocab-data.json', 'vocab-n2.json', 'vocab-n3.json', 'vocab-n4.json',
          'vocab-n5.json', 'vocab-kaigo.json', 'vocab-genba.json', 'vocab-kiroku.json',
          'kanji-data.json', 'kanji-n2.json', 'kanji-n3.json', 'kanji-n4.json',
          'kanji-n5.json', 'kanji-kaigo.json', 'kanji-kiroku.json'):
    if os.path.exists(R + p):
        scan(p)
for w, m in sorted(set(seen_pref)):
    print('   ○ %s　%s' % (w, m))

# ── 「〜」が付く語に 例文と熟語があるか ───────────────────────
# 「〜位」「〜羽」のような 接辞・助数詞は、**そのままでは文に入らない**。
# `sentences.json` では [例文, 文中の形（熟語）, その読み] の3つ組で持つ。
# 熟語が無いと 練習問題で 伏せる所が 無く、問題が作れない。
# 57語が 空のままで、コースの週に 出ていた（持ち主が見つけた・2026-10-31）。
print()
print('■ 「〜」が付く語の 例文と熟語')
VW = json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))['words']
SS = json.load(io.open(R + 'sentences.json', encoding='utf-8'))['sentences']
tilde = [w for w in VW if '〜' in w['word'] or '～' in w['word']]
nosent = [w['word'] for w in tilde if w['word'] not in SS]
notrio, badonce = [], []
for w in tilde:
    v = SS.get(w['word'])
    if v is None:
        continue
    if not isinstance(v, list) or len(v) != 3:
        notrio.append(w['word'])          # 熟語と読みが要る
        continue
    if v[0].count(v[1]) != 1:
        badonce.append(w['word'])         # 文中に1回だけでないと 伏せられない
print('   %d語／例文なし %d／3つ組でない %d／文中に1回でない %d'
      % (len(tilde), len(nosent), len(notrio), len(badonce)))
if nosent:
    bad('「〜」が付く語 %d語に例文がありません（%s…）'
        % (len(nosent), '・'.join(nosent[:6])))
if notrio:
    bad('「〜」が付く語 %d語が [例文, 熟語, 読み] の3つ組ではありません（%s…）'
        % (len(notrio), '・'.join(notrio[:6])))
if badonce:
    bad('「〜」が付く語 %d語で、熟語が例文の中に1回だけ出ていません（%s…）'
        % (len(badonce), '・'.join(badonce[:6])))

# ── 画面に そのまま 出る欄に、markdownの `**` が 入っていないか ──────
# 語彙カードは `meaning_ja`・`caution`・`caution_id` を **文字として** 出す。
# `**つよく**` と 書いても 太字にならず、**星印が そのまま 画面に出る**。
# 週テストの `lead` で 53本 やったのと 同じまちがいを、
# 現場125語を書いた その日に **また4語 やった**（z74②・2026-11-19）。
print()
print('■ 画面に出る欄の ** ')
VW2 = json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))['words']
star = [(w['word'], k) for w in VW2
        for k in ('meaning_ja', 'caution', 'caution_id', 'meaning_id')
        if isinstance(w.get(k), str) and '**' in w[k]]
print('   ** が入っている欄 %d' % len(star))
if star:
    bad('画面にそのまま出る欄に ** が入っています（星印が出ます）：%s'
        % '・'.join('%s の %s' % x for x in star[:6]))

# **コースの 週の予定も 見る**（2026-12-22・SPEC 2.6-z121）。
# 3度目を やった ── 紙のパックの 注記
# 「**その場は解説を読むだけでよい。**先に覚えようとしない」が
# 66週コースの 画面に 星印の まま 出ていた（いつからか 分からない）。
# 語彙だけ 見ていて、**コースの 画面に 出る文を 見ていなかった。**
# `note` は 作る側の 覚え書きで 画面に 出ないので 見ない。
COURSE_FILES = ['n2/weeks.json', 'n2/weeks-2027.json']
cstar = []
for cf in COURSE_FILES:
    if not os.path.exists(R + cf):
        continue
    d = json.load(io.open(R + cf, encoding='utf-8'))
    for w, ts in (d.get('task') or {}).items():
        for x in ts:
            if '**' in x:
                cstar.append('%s 第%s週' % (cf, w))
    for p in (d.get('phases') or []):
        for k in ('name', 'aim'):
            if '**' in str(p.get(k, '')):
                cstar.append('%s 第%s期の%s' % (cf, p.get('no'), k))
    pa = d.get('paper') or {}
    for x in (pa.get('how') or []):
        if '**' in x:
            cstar.append('%s 紙のパックの how' % cf)
    if '**' in str(pa.get('unitdays', '')):
        cstar.append('%s 紙のパックの unitdays' % cf)
    for wk, v in (pa.get('weeks') or {}).items():
        for k in ('title', 'aim', 'pack', 'check'):
            if '**' in str(v.get(k, '')):
                cstar.append('%s 紙 第%s週の%s' % (cf, wk, k))
print('■ コースの週の予定の ** ')
print('   ** が入っている所 %d' % len(cstar))
if cstar:
    bad('コースの画面に出る文に ** が入っています（星印が出ます）：%s'
        % '・'.join(sorted(set(cstar))[:6]))

# ── ⚠️の注意に、インドネシア語が ついているか ───────────────────
# `kanji.html` は `caution_id` が 無いとき **薬についての文を 既定で出す**。
#   h(w.caution_id || 'Petugas tidak boleh memutuskan sendiri penggunaan obat...')
# いまは その既定を使う95語の 日本語も 薬の文なので 合っている。
# しかし **薬以外の注意を 足して caution_id を 書き忘れると**、
# 日本語は「移乗は2人で」なのに 尼語だけ「薬を自分で判断しない」になる。
# 実習生は 尼語の方を 読む。**安全の注意が すりかわる。**
# 画面の既定の文と、それに対応する日本語を ここで 突き合わせる（2026-11-25a）。
print()
print('■ ⚠️の注意の 日尼の対')
_kh = io.open(R + 'kanji.html', encoding='utf-8').read()
_m = re.search(r"w\.caution_id \|\| '([^']+)'", _kh)
if not _m:
    bad('kanji.html から caution_id の既定の文が読めません（作りが変わった？）')
else:
    # この既定の 尼語に 対応する 日本語。これ以外の注意には caution_id が 要る。
    DEF_JA = '職員が自分で判断して薬を使うことはできません。必ず看護師に確認します。'
    cau = [w for w in VW2 if w.get('caution')]
    noid = [w for w in cau if not w.get('caution_id')]
    wrong = [w['word'] for w in noid if w['caution'] != DEF_JA]
    print('   ⚠️つき %d語／尼語なし %d語（既定の文で合う分）' % (len(cau), len(noid)))
    if wrong:
        bad('⚠️の注意に インドネシア語が ありません。画面は「薬を自分で判断しない」と'
            '出すので、日本語と ちがう注意になります（%d語：%s）'
            % (len(wrong), '・'.join(wrong[:6])))
    # 既定の文が 書きかえられたら、上の DEF_JA との 対が 崩れる
    if 'obat' not in _m.group(1):
        bad('kanji.html の caution_id の既定の文が 変わりました。'
            'tools/check-kotoba.py の DEF_JA と 合っているか 確かめてください')

# ── もう一つの読み（alt）────────────────────────────────
# 「開く」は あく と ひらく で 意味も例文も ちがう。語彙データは 表記を鍵に
# しているので 2つ持てず、`alt` に入れる（持ち主が見つけた・2026-10-31）。
print()
print('■ もう一つの読み（alt）')
import glob as _g
ALTOK = 0
for f in sorted(_g.glob(R + 'vocab-*.json')):
    if f.endswith('/vocab.json'):
        continue
    try:
        d = json.load(io.open(f, encoding='utf-8'))
    except Exception:
        continue
    for w in d.get('words', []):
        for a in (w.get('alt') or []):
            ALTOK += 1
            nm = os.path.basename(f) + ' ' + w['word']
            if a.get('reading') == w.get('reading'):
                bad('%s：altの読みが 見出しの読みと同じです' % nm)
            for k in ('reading', 'meaning_id', 'sentence', 'sur', 'sread'):
                if not str(a.get(k) or '').strip():
                    bad('%s：altに「%s」がありません' % (nm, k))
            se, su = str(a.get('sentence') or ''), str(a.get('sur') or '')
            if su and se.count(su) != 1:
                bad('%s：altの例文に「%s」が %d回（1回でないと伏せられない）'
                    % (nm, su, se.count(su)))
            if not re.match(r'^[ぁ-ゖー]+$', str(a.get('sread') or 'x')):
                bad('%s：altの読み（文中）がひらがなだけではありません' % nm)
print('   %d件' % ALTOK)

# ── 和語の数え方の 読み（2026-12-07）────────────────────────
# 持ち主が 見つけた：「三つ数えて立ちましょう」の 読みが
# **さんつ**かぞえて… になっていた（正しくは **みっつ**）。
# 「三つ」は 和語の数え方なので、漢数字の 音読み（さん・に・し…）に
# 「つ」を つないだ 読みには ならない。
#
# 「四つ角（よつかど）」のように **よっつ とは ならない**語も あるので、
# 「正しい読みか」ではなく **「出てはいけない形か」**だけを 見る。
# 音読み＋つ（さんつ・につ・しつ…）が 語頭に 来たら 止める。
print()
print('■ 和語の数え方の 読み')
ONTSU = {'一つ': ('いちつ',), '二つ': ('につ',), '三つ': ('さんつ',),
         '四つ': ('しつ', 'よんつ'), '五つ': ('ごつ',), '六つ': ('ろくつ',),
         '七つ': ('しちつ', 'ななつつ'), '八つ': ('はちつ',),
         '九つ': ('くつ', 'きゅうつ')}
KAZOE = 0
for f in sorted(_g.glob(R + 'vocab-*.json')):
    if f.endswith('/vocab.json'):
        continue
    try:
        d = json.load(io.open(f, encoding='utf-8'))
    except Exception:
        continue
    for w in d.get('words', []):
        for k, ngs in ONTSU.items():
            if not str(w.get('word') or '').startswith(k):
                continue
            KAZOE += 1
            r = str(w.get('reading') or '')
            for x in ngs:
                if r.startswith(x):
                    bad('%s %s：読みが「%s…」です。'
                        '「%s」は 和語の数え方なので 音読み＋つ には なりません'
                        % (os.path.basename(f), w['word'], x, k))
print('   %d件' % KAZOE)

print()
print('=' * 54)
print('おかしいところ: %d件' % len(ng))
for x in ng[:12]:
    print('  -', x)
print('=' * 54)
sys.exit(1 if ng else 0)
