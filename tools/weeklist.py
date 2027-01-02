# -*- coding: utf-8 -*-
"""コースの 週の 語彙・文型・漢字を **番号つき**で 書き出す。

    python3 tools/weeklist.py n2 7 19            # 画面に 出す
    python3 tools/weeklist.py n2 7 19 --md FILE  # 紙のもとを 書く

なぜ作ったか
  フォロー資料（Duetで 作る 訳チェック表など）は
  **「語彙の55ばん」「文型の2ばん」**のように 番号で 語を 指している。
  ところが 週の 割り当ては 語を 足すたび `build-weeks.py` が 作り直すので、
  **番号が ずれる**。

  2026年12月22日に 語を 9語 足したところ、66週コースの
  **第7〜22週が ずれた**（第7週は 52ばんから。第17週以降は 1ばんから 総入れ替え）。
  足した語が その週から あふれ、次の週へ 押し出され、玉突きで 後ろへ 伝わる。
  **人が 気づくのは 無理**で、持ち主の 訳チェック表と 突き合わせて 初めて 分かった。

  作り直すには **いまの 番号つき一覧**が 要る。それを 出す。

出すもの
  週ごとに 語彙（番号・語・読み・意味）／文型（番号・形・意味）／漢字
  コース名は kanji-weeks.json の courses の 名前（n2・n2-2027・shinjin）。
"""
import io
import json
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'


def load(f):
    return json.load(io.open(R + f, encoding='utf-8'))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) < 3:
        print(__doc__.split('なぜ')[0].strip())
        sys.exit(1)
    course, w1, w2 = a[0], int(a[1]), int(a[2])
    md = None
    if '--md' in sys.argv:
        md = sys.argv[sys.argv.index('--md') + 1]

    kw = load('kanji-weeks.json')['courses'][course]
    gw = load('bunpo/weeks.json')['courses'][course]['weeks']
    BY = {x['word']: x for x in load('vocab-data.json')['words']}
    G = {}
    for f in load('bunpo/grammar.json')['files']:
        for g in load('bunpo/' + f['file'])['grammar']:
            G[g['id']] = g

    out = []
    p = out.append
    name = {'n2': 'N2コース（66週）', 'n2-2027': 'N2コース（48週）',
            'shinjin': '新人コース（30週）'}.get(course, course)
    p('# %s　第%d〜%d週の 範囲（番号つき）' % (name, w1, w2))
    p('')
    p('フォロー資料を 作り直すための 一覧です。**番号は この表のとおり**で、')
    p('週の 割り当てを 作り直すと 変わることが あります。')
    p('')
    p('> 出した日：%s（`tools/weeklist.py`）' % load('version.json')['version'])
    p('')

    for w in range(w1, w2 + 1):
        v = kw['vocab'].get(str(w), [])
        k = kw['kanji'].get(str(w), [])
        g = gw.get(str(w), [])
        p('## 第%d週　語彙%d語・文型%d項目・漢字%d字' % (w, len(v), len(g), len(k)))
        p('')
        p('### 漢字（%d字）' % len(k))
        p('')
        p('　'.join(k))
        p('')
        p('### 文型（%d項目）' % len(g))
        p('')
        p('| No. | 形 | 意味（インドネシア語） |')
        p('|---:|---|---|')
        for i, gid in enumerate(g, 1):
            x = G.get(gid)
            if not x:
                p('| %d | （%s が 見つかりません） | |' % (i, gid))
                continue
            p('| %d | %s | %s |' % (i, x['pattern'], (x.get('meaning_id') or '')))
        p('')
        p('### 語彙（%d語）' % len(v))
        p('')
        p('| No. | 語 | 読み | 意味（インドネシア語） |')
        p('|---:|---|---|---|')
        for i, word in enumerate(v, 1):
            b = BY.get(word)
            if not b:
                p('| %d | %s | （語彙データに ありません） | |' % (i, word))
                continue
            p('| %d | %s | %s | %s |'
              % (i, word, b.get('reading', ''),
                 (b.get('meaning_id') or b.get('meaning') or '')))
        p('')

    text = '\n'.join(out) + '\n'
    if md:
        io.open(md, 'w', encoding='utf-8').write(text)
        print('書きました：%s（%d行）' % (md, len(out)))
        tv = sum(len(kw['vocab'].get(str(w), [])) for w in range(w1, w2 + 1))
        tg = sum(len(gw.get(str(w), [])) for w in range(w1, w2 + 1))
        tk = sum(len(kw['kanji'].get(str(w), [])) for w in range(w1, w2 + 1))
        print('  第%d〜%d週：語彙%d語・文型%d項目・漢字%d字' % (w1, w2, tv, tg, tk))
    else:
        print(text)


main()
