# -*- coding: utf-8 -*-
"""週テストが「その週に習った分だけ」から 出ているかを 見る。

    python3 tools/check-weekrange.py

なぜ作ったか
  週テストの 画面には **「その週に習った分だけから出ます」**と 書いてある。
  ところが それを 見る検査が **1本も 無かった**（2026-12-29）。
  `check-weektest.py` が 見ているのは **形**（答えの番号が 範囲内か・
  空の選択肢が 無いか・1週12問以上か）だけで、**中身が その週の範囲か**は
  誰も 見ていなかった。

  実際に ずれていた。`moshi/w-shinjin-13.json` の「持ち物」は
  **第14週で 習う語**なのに 第13週の テストに 出ていた。

  **なぜ ずれるか。**週テストは 作ったら そのまま 置く 決まりで
  （作り直すと 実習生の 点が 変わる）、一方 週の 割り当ては
  語を 足すたびに `build-weeks.py` が 作り直す。
  **片方だけ 動く**ので、前は 合っていたものが あとで ずれる。

見るもの
  ① 語を 試す問（読み方・漢字で書くと・意味・言い換え…）
     → その語が **第1週〜その週**の 語彙に あるか
  ② 熟語の中の 漢字を 試す問（「和《わ》＿英＿」のような形）
     → **ふりがなの 無いほう**の 字が、第1週〜その週の 漢字に あるか
  ③ 文型の問（解説が【…】で 始まる）
     → その文型が 第1週〜その週の 文型に あるか
  読解・聴解は レベルで 選ぶ もので、週の約束が 無いので 見ない。

**書くときに 3回 空振りした。**①本文の 全漢字で 測った（文の中には
習っていない字が いくらでも 出る）②答えの 文字列で 測った（読みを 答える
問では 答えが かなに なる）③解説の 見出しで 測った（熟語の中の 字を
試す問を 語と 取りちがえた）。**試しているのは 何かを 問の 形から 決める**
のが 正しい。
"""
import io
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'

# コース → (漢字・語彙の週割り, 文型の週割り, テストのファイル名の札, 週数)
CO = [
    ('shinjin', 'shinjin', 'shinjin', 28),
    ('n2',      'n2',      'n2',      66),
    ('n2-2027', 'n2-2027', 'n2b',     48),
]

HEAD = re.compile(r'^([^（(]+)[（(]')        # 「持ち物（もちもの）」→ 持ち物
BARE = re.compile(r'＿([^＿《》]+)＿')        # 「和《わ》＿英＿」→ 英
PAT = re.compile(r'【([^】]+)】')             # 「【〜ものだ】」→ 〜ものだ
RUBY = re.compile(r'《[^》]*》')
KANJI = re.compile(r'[\u4e00-\u9fff]')


def norm(s):
    """「〜」と「～」と 空白の ちがいは 同じものとして 見る（生成側と 同じ）。"""
    return re.sub(r'[〜～\s]', '', str(s))


def load(f):
    return json.load(io.open(R + f, encoding='utf-8'))


def cum(src, w):
    """第1週〜第w週の ぜんぶ"""
    out = set()
    for k, v in src.items():
        if int(k) <= w:
            out.update(v)
    return out


def main():
    gidx = load('bunpo/grammar.json')
    PATOF = {}
    for f in gidx['files']:
        for g in load('bunpo/' + f['file'])['grammar']:
            PATOF[g['id']] = g['pattern']

    bad = []
    print('■ 週テストの 範囲')
    for course, gcourse, fkey, total in CO:
        kw = load('kanji-weeks.json')['courses'][course]
        gw = load('bunpo/weeks.json')['courses'][gcourse]['weeks']
        n_file = n_item = n_ng = 0
        for w in range(1, total + 1):
            f = 'moshi/w-%s-%d.json' % (fkey, w)
            if not os.path.exists(R + f):
                continue
            n_file += 1
            t = load(f)
            K = cum(kw['kanji'], w)
            V = cum(kw['vocab'], w)
            G = {norm(y) for i in cum(gw, w) if i in PATOF
                 for y in str(PATOF[i]).split('／')}
            for sec in t.get('sections', {}).values():
                if sec.get('group') == '読解' or str(sec.get('label', '')).startswith('聴解'):
                    continue
                for it in sec.get('items', []):
                    exp = str(it.get('explain') or '')
                    q = str(it.get('q') or '')
                    n_item += 1
                    # ③ 文型
                    m = PAT.search(exp)
                    if m:
                        if not any(norm(y) in G for y in m.group(1).split('／')):
                            bad.append('%s 第%d週：文型「%s」は まだ 習っていない'
                                       % (course, w, m.group(1)))
                            n_ng += 1
                        continue
                    h = HEAD.match(exp.strip())
                    if not h:
                        continue
                    head = h.group(1).strip()
                    # ② 熟語の中の 漢字を 試す問（ふりがなの 無いほうが 答え）
                    #    「和《わ》＿英＿」＝ 英 を 試す。見出しは 熟語（和英）。
                    #    **「＿緑＿ の読み方は？」と 見分ける。**こちらは 語そのもの
                    #    （見出しも 緑）で、①で 見る。見出しが 1字より 長い ときだけ
                    #    熟語の 中の 字だと 分かる（2026-12-29に 5件 空振りした）。
                    b = BARE.search(q)
                    if (b and len(b.group(1)) == 1 and KANJI.match(b.group(1))
                            and len(head) > 1):
                        if b.group(1) not in K:
                            bad.append('%s 第%d週：漢字「%s」（%s）は まだ 習っていない'
                                       % (course, w, b.group(1), head))
                            n_ng += 1
                        continue
                    # ① 語を 試す問
                    if head in V:
                        continue
                    if not KANJI.search(head):      # かなだけの 見出しは 見ない
                        continue
                    # 1字の 漢字を 試す問
                    if len(head) == 1:
                        if head not in K:
                            bad.append('%s 第%d週：漢字「%s」は まだ 習っていない'
                                       % (course, w, head))
                            n_ng += 1
                        continue
                    bad.append('%s 第%d週：語「%s」は まだ 習っていない'
                               % (course, w, head))
                    n_ng += 1
        print('   %-8s テスト %2d本／見た問 %4d／範囲の外 %d'
              % (course, n_file, n_item, n_ng))

    print()
    print('=' * 62)
    if bad:
        print('範囲の外から 出ている問: %d件' % len(bad))
        for x in bad[:40]:
            print('  -', x)
        if len(bad) > 40:
            print('  … ほか %d件' % (len(bad) - 40))
        print()
        print('※ 週テストは 作り直さない 決まり（実習生の 点が 変わる）。')
        print('   直すなら その問だけを 差しかえるか、語の 週を 動かすこと。')
    else:
        print('範囲の外から 出ている問: 0件')
    print('=' * 62)
    sys.exit(1 if bad else 0)


main()
