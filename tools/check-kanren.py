# -*- coding: utf-8 -*-
"""**反対語と、似ていて まぎれる 言葉**（`vocab-kanren.json`）を 点検する（SPEC 2.6-z108）。

持ち主から「解り難い語彙や熟語、文型を詳しく説明してくれるメニュー」。
A（なりたち）・B（やさしい日本語100%）・C（文型の使い分け）に つづく **D**。

語彙データには **反対語の 欄が 1つも 無かった。**
意味の 文字列で 類義語を 作る 手は、z98 で **同じ語の 別の書き方を 66組
拾って しまう**ことが 分かっているので、**手で 選んだ。**

見るもの
  ① 語が 語彙データに ある（語を 消したのに のこっている）
  ② **同じ語を 自分と 組にしていない**
  ③ 同じ組が 2回 入っていない
  ④ まぎれる言葉に 日本語と 尼語の 説明が 両方 ある
  ⑤ **尼語の 説明が 日本語に なっていない**（z80 と 同じ形）
  ⑥ 書きかけの 印
  ⑦ 画面の しかけ（`loadKanren`・`showKanren`・`vmKanren`・呼び出し）

**中身が 正しいかは 機械では 見られない。**人が 読むしかない。
とくに **⚠️を 付けた組**（誤嚥／誤飲・吸引／吸入・内服／外用）は、
まちがえると 利用者さんに さわるので、職員が 必ず 読むこと。
"""
import io
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
ng = []
bad = ng.append
JA = re.compile(r'[ぁ-んァ-ヴ]')
NOKORI = re.compile(r'(→|TODO|FIXME|\?\?\?)')

p = R + 'vocab-kanren.json'
if not os.path.exists(p):
    print('■ vocab-kanren.json が ありません（反対語は これから）')
    sys.exit(0)
d = json.load(io.open(p, encoding='utf-8'))
V = {w['word'] for w in json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))['words']}

seen = set()
for a, b in d.get('hantai', []):
    for x in (a, b):
        if x not in V:
            bad('反対語「%s」は 語彙データに ありません' % x)
    if a == b:
        bad('反対語「%s」が 自分と 組に なっています' % a)
    k = tuple(sorted((a, b)))
    if k in seen:
        bad('反対語「%s ⇔ %s」が 2回 入っています' % (a, b))
    seen.add(k)

kiken = 0
for m in d.get('magire', []):
    a, b = m.get('a', ''), m.get('b', '')
    for x in (a, b):
        if x not in V:
            bad('まぎれる言葉「%s」は 語彙データに ありません' % x)
    if a == b:
        bad('まぎれる言葉「%s」が 自分と 組に なっています' % a)
    if m.get('危'):
        kiken += 1
    for key, nm in (('d', '日本語の説明'), ('d_id', '尼語の説明')):
        s = str(m.get(key) or '').strip()
        if not s:
            bad('%s／%s に %s が ありません' % (a, b, nm)); continue
        n2 = NOKORI.search(s)
        if n2:
            bad('%s／%s の %s に 書きかけの印「%s」' % (a, b, nm, n2.group(0)))
    s = str(m.get('d_id') or '')
    # 尼語の中に 見出しの語（誤嚥 など）を 引くのは よい。**説明の文**が
    # 日本語に なっていないかを 見る。
    if len(JA.findall(s)) > 8:
        bad('%s／%s の 尼語の説明に 日本語が 多すぎます：%s' % (a, b, s[:40]))

c = d.get('count') or {}
if c.get('hantai') != len(d.get('hantai', [])) or c.get('magire') != len(d.get('magire', [])):
    bad('count が 実際と 合いません（反対語 %d・まぎれる %d）'
        % (len(d.get('hantai', [])), len(d.get('magire', []))))

kh = io.open(R + 'kanji.html', encoding='utf-8').read()
for need, what in (('function loadKanren', 'loadKanren()'),
                   ('function showKanren', 'showKanren()'),
                   ('id="vmKanren"', 'vmKanren の 入れもの'),
                   # 呼び出しは 2か所 ある（カードを 開く所と、読みこんだ あと）。
                   # **1か所 消しただけでは 出なくなる**ので、数で 見る。
                   ):
    if need not in kh:
        bad('kanji.html に %s が ありません（反対語が 出なくなります）' % what)
# **定義の `function showKanren(w)` も 数に 入って しまう。**
# 1か所 消しても 2件 のこって 鳴らなかった（2026-12-15 に 実際に）。
_yobi = kh.count('showKanren(w)') - kh.count('function showKanren(w)')
if _yobi < 2:
    bad('kanji.html の showKanren(w) の 呼び出しが %d か所しか ありません（2か所 要る）'
        % _yobi)

print('■ 反対語 %d組 ／ 似ていて まぎれる 言葉 %d組（うち ⚠️取りちがえ注意 %d組）'
      % (len(d.get('hantai', [])), len(d.get('magire', [])), kiken))
print('   **中身が 正しいかは 機械では 見られない。**⚠️の組は 職員が 必ず 読む。')
print()
print('=' * 58)
print('おかしいところ:', len(ng))
for x in ng[:12]:
    print('  -', x)
print('=' * 58)
sys.exit(1 if ng else 0)
