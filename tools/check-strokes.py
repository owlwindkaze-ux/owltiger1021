#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""書き順データを 点検する。

    python3 tools/check-strokes.py

**なぜ要るか**
「**画数＝書き順の線の数**」は、1,144字すべてで 守られてきた 決まりである。
守られていないと、札に「13画」と 書いてあるのに **14回 線が 動く**ことになり、
画数を 数えて 覚える 実習生が 混乱する。

ところが **この決まりを 見る検査は 1本も 無かった**（2026-12-21に 気づいた）。
`add-kanji.py` が 字を 足すときに 見ているだけで、**あとから 手で 直したら
誰も 気づかない**。仕様書には「1字の例外もなく 一致している」と 書いてあったが、
それを 確かめていたのは 人の目だけだった。

見るもの
  ① `kanji-data.json` の 全字が `kanji-strokes.json` に あるか
     （無いと **その字だけ 書き順が 出ない**。エラーは 出ない）
  ② **画数 ＝ 書き順の線の数**か
  ③ `kanji-strokes.json` に、漢字データに 無い字が 残っていないか
  ④ 線が 0本の 字が ないか
  ⑤ viewBox が KanjiVG の 標準（109×109）か

**18字は KanjiVG の 書き順の数を 正としている**（2026-12-21・SPEC 2.6-z118）。
KANJIDIC と 食いちがうが、**画面に 出るのは 書き順の方**なので そちらに 合わせた。
ここでは 両者を くらべない ── くらべるのは 画数と 線の数 だけである。
"""
import json, io, os, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
kd = json.load(io.open(R + 'kanji-data.json', encoding='utf-8'))
ks = json.load(io.open(R + 'kanji-strokes.json', encoding='utf-8'))
kan = kd['kanji']
st = ks['strokes']
bad = []

print('■ 書き順データ')
print('  漢字データ %d字 ／ 書き順データ %d字' % (len(kan), len(st)))

# ⑤ viewBox
if ks.get('viewBox') != '0 0 109 109':
    bad.append('viewBox が KanjiVG の 標準では ありません（%s）' % ks.get('viewBox'))

nai, zure, kara = [], [], []
for k in kan:
    c = k['character']
    if c not in st:                                   # ①
        nai.append(c)
        continue
    n = len(st[c])
    if n == 0:                                        # ④
        kara.append(c)
    elif k.get('strokes') != n:                       # ②
        zure.append((c, k.get('strokes'), n))

yobun = [c for c in st if c not in {k['character'] for k in kan}]   # ③

print('  ① 書き順が 無い字        %d' % len(nai))
print('  ② 画数と 線の数が ちがう字 %d' % len(zure))
print('  ③ よぶんな 字            %d' % len(yobun))
print('  ④ 線が 0本の 字          %d' % len(kara))

if nai:
    bad.append('書き順データに 無い字 %d字 ── %s'
               % (len(nai), ''.join(nai[:30])))
for c, a, b in zure:
    bad.append('%s：札は %s画 なのに 書き順は %d本' % (c, a, b))
if yobun:
    bad.append('漢字データに 無い字が 書き順データに 残っています %d字 ── %s'
               % (len(yobun), ''.join(yobun[:30])))
if kara:
    bad.append('線が 0本の 字 ── %s' % ''.join(kara))

print()
if bad:
    print('■ 直すところ %d件' % len(bad))
    for b in bad[:40]:
        print('  ', b)
    sys.exit(1)
print('問題なし')
