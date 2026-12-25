#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""読む文章に「漢字データに無い字」が 裸で 出ていないか 見る。

    python3 tools/check-furigana.py

**なぜ要るか**
`kanji-data.json` に 無い字は、押しても 札が 出ない・なりたちが 出ない・
書き順も 出ない。読解の本文に その字が ふりがなも 語注も なく 出ていると、
**実習生は 読めないまま 設問に 進むことになる**（2026-12-21 に 36字・110か所
見つかった）。N4判定テストには「教えた範囲の外の漢字」の検査が あるのに、
**読解には 無かった**。それを ここで 見る。

**覆われている とみなすもの**
  ① `漢字《よみ》` の ふりがな（**その文章のどこかに1回**あればよい。
     いまの作り方が そうなっている。読み手は 本文を 読んでから 設問に進む）
  ② `notes` の 語注（その文章の 言葉の一覧に 出る）

**まだ 直していない所**
例文（`sentences.json`）と 週テスト・模試（`moshi/*.json`）にも 同じ穴が ある。
週テストは **すでに 実習生が 受けている**ので 書きかえていない（手順書6.）。
数だけ 出して、**増えたら 落ちる**ようにしてある。
"""
import json, io, os, re, sys, glob, collections

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
RUBY = re.compile(r'《[^》]*》')
RB_PAIR = re.compile(r'([\u4e00-\u9fff]+)《([^》]+)》')
HAVE = {x['character'] for x in
        json.load(io.open(R + 'kanji-data.json', encoding='utf-8'))['kanji']}

# まだ 直していない所の 今の数。**減らすのはよい。増えたら 落ちる。**
# 2026-12-21 に 漢字を 654字 足した（参考レベル・SPEC 2.6-z117・z118）ので、
# 裸の漢字は 大きく へった（例文 1,566→19／週テスト 3,507→352）。
# 2026-12-22 に 48週コースの 週テスト48本を 足したので 469 に なった
# （佐33・藤33＝佐藤さん、簿22 など。66週のものと 同じ顔ぶれ・SPEC 2.6-z122）。
# 2026-12-25 に 残りの37字（佐・藤・簿・彙…）を 足したので **両方とも 0 に なった**
# （SPEC 2.6-z127）。これで 教材のどこにも 札の無い字は 無い。
# **へった分を そのまま 上限にして 締め直す。0 に したので、1字でも ふえたら 落ちる。**
NOKORI = {'sentences.json': 0, 'moshi/*.json': 0}

bad = []


def bare(raw, noted=()):
    """その かたまりの 中で、ふりがなも 語注も 無い 範囲外の漢字を 数える"""
    cov = {ch for m in RB_PAIR.finditer(raw) for ch in m.group(1)}
    cov |= set(noted)
    return collections.Counter(
        ch for ch in RUBY.sub('', raw)
        if '\u4e00' <= ch <= '\u9fff' and ch not in HAVE and ch not in cov)


print('■ 読解（dokkai/reading-*.json）')
for lv in ('n5', 'n4', 'n3', 'n2'):
    f = 'dokkai/reading-%s.json' % lv
    d = json.load(io.open(R + f, encoding='utf-8'))
    n = 0
    for p in d['passages']:
        raw = '\n'.join([p.get('title', ''), p.get('intro', ''), p.get('text', '')] +
                        [x for q in p.get('questions', []) for x in
                         [q.get('q', ''), '　'.join(q.get('choices', [])), q.get('explain', '')]])
        noted = {ch for nt in p.get('notes', []) for ch in nt.get('w', '')}
        b = bare(raw, noted)
        if b:
            n += sum(b.values())
            bad.append('%s %s：%s' % (f, p['id'],
                                     '・'.join('%s%d回' % x for x in b.most_common())))
    print('  %-26s 文章 %2d本　裸の漢字 %d か所' % (lv.upper(), len(d['passages']), n))

print('■ 文章の文法（bunpo/bunshou.json）')
d = json.load(io.open(R + 'bunpo/bunshou.json', encoding='utf-8'))
n = 0
for p in d['passages']:
    raw = '\n'.join([p.get('title', ''), p.get('text', '')] +
                    [(it.get('explain', '') or '') for it in p.get('items', [])])
    b = bare(raw)
    if b:
        n += sum(b.values())
        bad.append('bunpo/bunshou.json %s：%s'
                   % (p['title'], '・'.join('%s%d回' % x for x in b.most_common())))
print('  文章 %2d本　裸の漢字 %d か所' % (len(d['passages']), n))

# ---- ふりがなの かかり方（漢字の数より 読みが 短いのは おかしい）----
print('■ ふりがなの かかり方')
hen = 0
for f in (['dokkai/reading-%s.json' % lv for lv in ('n5', 'n4', 'n3', 'n2')]
          + ['bunpo/bunshou.json']):
    raw = io.open(R + f, encoding='utf-8').read()
    for m in RB_PAIR.finditer(raw):
        if len(m.group(1)) > len(m.group(2)):
            bad.append('%s：漢字%d字に 読み%d字 ── %s《%s》'
                       % (f, len(m.group(1)), len(m.group(2)), m.group(1), m.group(2)))
            hen += 1
print('  おかしいもの %d件' % hen)

# ---- まだ 直していない所 ----
print('■ まだ 直していない所（増えたら 落ちる）')
c = collections.Counter()
# **例文には 2つの 形が ある**（2026-12-21に 自分で まちがえた）。
#   "会う": ["あした駅で友だちに会います。", "会い", "あい"]   ← 活用する語（551語）
#   "暑い": "きょうは暑いです。"                                ← ふつう（5,911語）
# `for ch in t` と 書くと、配列のときは **1文ぜんたいが ch に 入る**。
# 文字の 大小くらべは 文字列でも 通ってしまうので、**1文を 1字と 数えていた**。
for w, t in json.load(io.open(R + 'sentences.json', encoding='utf-8'))['sentences'].items():
    txt = ''.join(t) if isinstance(t, list) else str(t)
    c.update(ch for ch in txt if '\u4e00' <= ch <= '\u9fff' and ch not in HAVE)
now = {'sentences.json': sum(c.values())}


def walk(o, out):
    if isinstance(o, str):
        out.append(o)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ('id', 'level', 'lv', 'qtype', 'genre', 'type', 'answer', 'w', 'r', 'reading'):
                walk(v, out)
    elif isinstance(o, list):
        for v in o:
            walk(v, out)


m = 0
for f in glob.glob(R + 'moshi/*.json'):
    out = []
    walk(json.load(io.open(f, encoding='utf-8')), out)
    m += sum(bare('\n'.join(out)).values())
now['moshi/*.json'] = m
for k, v in NOKORI.items():
    mark = 'ふえた' if now[k] > v else ('へった' if now[k] < v else 'そのまま')
    print('  %-16s %5d か所（決めてある数 %d・%s）' % (k, now[k], v, mark))
    if now[k] > v:
        bad.append('%s：裸の漢字が %d → %d に ふえた。NOKORI も 直すか、ふりがなを 足す'
                   % (k, v, now[k]))

# ---- 紙を 作る道具の 書き方（SPEC 2.6-z116）----
# 読解の題には `漢字《よみ》` が 入っている。これを `R()` に そのまま 渡すと
# 《》が 紙に 出る（新人の紙に 41か所）。先に ruby に 変えてから `R()` に
# 渡すと、`R` の中の `esc` が タグを 文字に 変える（N2の紙に 5か所）。
# どちらも **刷った紙を 見るまで 分からない**ので、書き方そのものを 見る。
print('■ 紙を作る道具の 書き方')
GEN = {'tools/hani/gen.js': 'RK', 'tools/n2plan/gen.js': 'RK'}
for f, fn in GEN.items():
    src = io.open(R + f, encoding='utf-8').read()
    if 'withRubyKakko' not in src:
        bad.append('%s：withRubyKakko を 使っていない（《》が 紙に 出る）' % f)
    # 定義は `const RK = s => …` で かっこが 無い。`RK(` は 呼び出しだけ。
    elif not re.search(r'\bRK\(', src):
        bad.append('%s：%s() を 呼んでいる所が ない' % (f, fn))
    if re.search(r'\bR\(\s*x\.title\s*\)', src):
        bad.append('%s：R(x.title) ── 題の《》が そのまま 紙に 出る。RK() を 使う' % f)
    if re.search(r'\bR\(\s*kakko\(', src):
        bad.append('%s：R(kakko(…)) ── esc が <ruby> を 文字に 変える。RK() を 使う' % f)
    # すでに R() を 通したものを もう一度 R() に 入れると、内側の <ruby> が
    # 文字に なる。`per(n, R('項目'))` が そうで、紙に 24か所 出ていた。
    # 引数の 中の かっこ 1段までは 数える（`per((P.x[w]||[]).length, …)`）。
    for m in re.finditer(r'\bper\((?:[^()]|\([^()]*\))*,\s*R\(', src):
        bad.append('%s：per(…, R(…)) ── 内側の <ruby> が 文字に なる。'
                   '第2引数は そのままの語を 渡す' % f)
print('  見た道具 %d本' % len(GEN))


print()
if bad:
    print('■ 直すところ %d件' % len(bad))
    for b in bad[:40]:
        print('  ', b)
    sys.exit(1)
print('問題なし')
