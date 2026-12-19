# -*- coding: utf-8 -*-
"""**どの 紙（PDF）も、画面から ひらけるか**（SPEC 2.6-z115）。

持ち主から「紙ベースのものは、どこからみますか」。数えたら ──

    紙 20本 ／ 画面から ひらけるのは 9本だけ ／ **11本は どこからも ひらけない**

その 11本に **総覧・概要・このシステムは何か**が 入っていた。
作り直しても **だれも 画面からは 見られない** 状態だった。
職員用の 画面に「資料（PDF）」の まとまりを 足して、全部に 道を 付けた。

紙は 増えつづける。足した人が リンクを 忘れると また 迷子に なる。
**迷子の 紙が 出たら 鳴らす。**

見るもの
  ① 置き場所に ある PDF が、どれか 1枚の 画面から ひらけるか
  ② リンクが 指している PDF が、ほんとうに あるか（リンク切れ）
  ③ 答えの 入った 紙を 置きなおして いないか は `check-answers-out.py` が 見る
     （ここでは 見ない。二重に 持たない）
"""
import io
import os
import re
import sys
import urllib.parse

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
ng = []
bad = ng.append

# 置き場所に ある 紙
kami = []
for root, ds, fs in os.walk(R):
    ds[:] = [d for d in ds if d not in ('node_modules', '.git', 'tools')]
    for f in fs:
        if f.endswith('.pdf'):
            kami.append(os.path.relpath(os.path.join(root, f), R))
kami.sort()

# 画面が 指している 紙
links = {}
for root, ds, fs in os.walk(R):
    ds[:] = [d for d in ds if d not in ('node_modules', '.git')]
    for f in fs:
        if not f.endswith('.html'):
            continue
        p = os.path.join(root, f)
        s = io.open(p, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'href="([^"]+\.pdf)"', s):
            t = urllib.parse.unquote(m.group(1))
            if t.startswith(('http://', 'https://')):
                continue
            t = os.path.relpath(os.path.normpath(os.path.join(root, t)), R)
            links.setdefault(t, set()).add(os.path.relpath(p, R))

# ① 迷子の 紙
maigo = [k for k in kami if k not in links]
# ② リンク切れ
kire = [(t, w) for t, w in sorted(links.items()) if t not in kami]

print('■ 紙（PDF）%d本 ／ 画面から ひらけるもの %d本'
      % (len(kami), len(kami) - len(maigo)))
for k in kami:
    w = links.get(k)
    print('   %-34s %s' % (k, '・'.join(sorted(w)) if w else '← どこからも ひらけません'))

for k in maigo:
    bad('%s が どの画面からも ひらけません'
        '（職員用の「資料（PDF）」に 1行 足してください）' % k)
for t, w in kire:
    bad('%s へのリンクが ありますが、その紙が ありません（%s）'
        % (t, '・'.join(sorted(w))))

print()
print('=' * 58)
print('おかしいところ:', len(ng))
for x in ng[:15]:
    print('  -', x)
print('=' * 58)
sys.exit(1 if ng else 0)
