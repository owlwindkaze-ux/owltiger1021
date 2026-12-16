# -*- coding: utf-8 -*-
"""**文型の 使い分け**（`bunpo/tsukaiwake.json`）を 点検する（SPEC 2.6-z107）。

持ち主から「解り難い語彙や熟語、文型を詳しく説明してくれるメニューを
作りたい」。語彙は なりたち（z106）と やさしい日本語（z106）で 埋めた。
**文型に のこっていたのが「似た文型の 使い分け」**である。

`also` は「N2でも 出る」という 印で、似た文型の データでは なかった。
同じ分類に 17〜24項目 ある組も あるので、ぜんぶ ならべても 読めない。
**まぎれる 組だけ**を 手で 選び、ちがいを 一行で 書いた。

見るもの
  ① `id` が 文型データに ある（文型を 消したのに のこっている）
  ② 同じ `id` が 2つの 組に 入っていない（どちらを 出すか 決まらない）
  ③ 日本語の 説明（`d`）と 尼語（`d_id`）が 両方 ある
  ④ **尼語に 日本語が まぎれていない**（意味の欄に 英語を 入れた z80 と 同じ形）
  ⑤ 書きかけの 印（→・TODO・???）
  ⑥ `count` と 実際の 数
  ⑦ 画面が 出す しかけ（`twOf`・`twHTML`・呼び出し）が 消えていない

**ちがいの 中身が 正しいかは 機械では 見られない。**人が 読むしかない。
"""
import glob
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

p = R + 'bunpo/tsukaiwake.json'
if not os.path.exists(p):
    print('■ bunpo/tsukaiwake.json が ありません（使い分けは これから）')
    sys.exit(0)
d = json.load(io.open(p, encoding='utf-8'))
G = {}
for f in glob.glob(R + 'bunpo/grammar-*.json'):
    for g in json.load(io.open(f, encoding='utf-8')).get('grammar') or []:
        G[g['id']] = g

seen = {}
exs = {}
n = 0
for grp in d.get('groups', []):
    ttl = grp.get('title', '?')
    if not grp.get('title_id'):
        bad('「%s」に 尼語の 見出し（title_id）が ありません' % ttl)
    for it in grp.get('items', []):
        n += 1
        i = it.get('id', '')
        if i not in G:
            bad('「%s」の %s は 文型データに ありません' % (ttl, i)); continue
        if i in seen:
            bad('%s（%s）が 2つの 組に あります：「%s」と「%s」'
                % (i, G[i]['pattern'], seen[i], ttl))
        seen[i] = ttl
        for k, nm in (('d', '日本語の説明'), ('d_id', '尼語の説明'),
                      ('ex', '日本語の例文'), ('ex_id', '尼語の例文')):
            s = str(it.get(k) or '').strip()
            if not s:
                bad('%s（%s）に %s が ありません' % (i, G[i]['pattern'], nm)); continue
            m = NOKORI.search(s)
            if m:
                bad('%s の %s に 書きかけの印「%s」が あります' % (i, nm, m.group(0)))
        s = str(it.get('d_id') or '')
        # 尼語の中に 文型そのものを 引くのは よい（はずがない など）。
        # **説明の 文が 日本語**に なっていないかを 見る。
        if len(JA.findall(s)) > 8:
            bad('%s の 尼語の説明に 日本語が 多すぎます：%s' % (i, s[:40]))
        # ⑧ 例文（2026-12-16・z110）。持ち主から「例文を 加えてほしい」。
        #    **組の 中で 同じ 場面**に そろえてあるので、
        #    同じ文を 使いまわしていないか、文の形か を 見る。
        ex = str(it.get('ex') or '')
        if ex and not ex.endswith('。'):
            bad('%s の 例文が 句点で 終わっていません：%s' % (i, ex))
        if ex and len(JA.findall(ex)) < 3:
            bad('%s の 例文が 日本語に 見えません：%s' % (i, ex))
        exi = str(it.get('ex_id') or '')
        if len(JA.findall(exi.replace('※ Tidak ditulis di catatan.', ''))) > 0:
            bad('%s の 尼語の例文に 日本語が まぎれています：%s' % (i, exi[:40]))
        if ex:
            exs.setdefault(ex, []).append(i)

for s, who in exs.items():
    if len(who) > 1:
        bad('同じ 例文を %s で 使いまわしています：%s' % ('・'.join(who), s))

if d.get('count') != n:
    bad('count が %s ですが、実際は %d項目です' % (d.get('count'), n))

bh = io.open(R + 'bunpo/index.html', encoding='utf-8').read()
for need, what in (('function twOf', 'twOf()'), ('function twHTML', 'twHTML()'),
                   ('${twHTML(id)}', 'カードでの 呼び出し'),
                   ('loadTsukaiwake', '読みこみ'),
                   # 日本語と 尼語を **両方** 出す（z110）。
                   # 片方だけに 戻すと、職員か 実習生の どちらかが 読めなくなる。
                   ('class="di"', '尼語の説明の 行'),
                   ('class="ex"', '例文の 行'),
                   ('${md(x.d)}', '日本語の説明（言語で 切りかえない）')):
    if need not in bh:
        bad('bunpo/index.html に %s が ありません（使い分けが 出なくなります）' % what)

print('■ 使い分け %d組 ／ %d項目（文型 558項目のうち）' % (len(d.get('groups', [])), n))
print('   **ちがいの 中身が 正しいかは 機械では 見られない。**人が 読む。')
print()
print('=' * 58)
print('おかしいところ:', len(ng))
for x in ng[:12]:
    print('  -', x)
print('=' * 58)
sys.exit(1 if ng else 0)
