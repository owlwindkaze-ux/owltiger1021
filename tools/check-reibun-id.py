# -*- coding: utf-8 -*-
"""**例文のインドネシア語訳**（`sentences-id.json`）を点検する。

    python3 tools/check-reibun-id.py

持ち主から「例文にインドネシア語訳をつけてほしい」（2026-12-06d・SPEC 2.6-z95）。

**もとの `sentences.json` は さわらない。**読む所が 11か所 あり、
値が 文字列だったり `[例文, 文中の形, 読み]` の 3つ組だったりする。
訳は 別ファイルに 分け、**あれば 出す／無ければ 日本語だけ**にした。

見るもの
  ① 鍵が `sentences.json` に 無い（語を 消したのに 訳が 残っている）
  ② 訳が 空
  ③ **訳に 日本語が まぎれている**（ひらがな・カタカナ・漢字）
     ── 意味の欄に 英語を 4回 まぎれさせた のと 同じ形（z80）
  ④ `**` が 入っている（画面では 太字に ならず 星印が 出る・z74②）
  ⑤ 書きかけの 印（→・TODO・???）が 残っている
  ⑥ 数の 食いちがい（`count` と 実際）

**訳の 中身が 正しいかは 機械では 見られない。**人が 読むしかない。
ここで 見るのは「出しては いけない 形」だけである。
"""
import io
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
bad = []

JA = re.compile(r'[ぁ-んァ-ヴ一-鿿々]')
NOKORI = re.compile(r'(→|TODO|FIXME|\?\?\?|＊＊|★★)')

ja = json.load(io.open(R + 'sentences.json', encoding='utf-8'))['sentences']
p = R + 'sentences-id.json'
if not os.path.exists(p):
    print('■ sentences-id.json は まだ ありません（例文の訳は これから）')
    sys.exit(0)
d = json.load(io.open(p, encoding='utf-8'))
idm = d.get('sentences_id', {})

for k, v in idm.items():
    if k not in ja:
        bad.append('「%s」は sentences.json に ありません（語を 消した？）' % k)
    s = str(v or '').strip()
    if not s:
        bad.append('「%s」の 訳が 空です' % k)
        continue
    m = JA.search(s)
    if m:
        bad.append('「%s」の 訳に 日本語が まぎれています（%s）：%s'
                   % (k, m.group(0), s[:46]))
    if '**' in s:
        bad.append('「%s」の 訳に ** が あります（星印が そのまま 出ます）：%s' % (k, s[:46]))
    n = NOKORI.search(s)
    if n:
        bad.append('「%s」の 訳に 書きかけの 印が あります（%s）：%s' % (k, n.group(0), s[:46]))

if d.get('count') != len(idm):
    bad.append('count が %s ですが、実際は %d件です' % (d.get('count'), len(idm)))

print('■ 例文 %d件 ／ 訳 %d件（%d%%）' % (len(ja), len(idm), round(100 * len(idm) / len(ja))))
nokori = len(ja) - len(idm)
if nokori:
    print('   のこり %d件。**無い分は 画面に 日本語だけ 出る**（こわれない）' % nokori)
print()
print('=' * 58)
print('おかしいところ:', len(bad))
for b in bad[:12]:
    print('  -', b)
if len(bad) > 12:
    print('  …ほか %d件' % (len(bad) - 12))
print('=' * 58)
sys.exit(1 if bad else 0)
