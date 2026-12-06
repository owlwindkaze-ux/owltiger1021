#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""**概要（引き継ぎ用）**を データから 作る（SPEC 2.6-z94）。

    python3 tools/gaiyou.py --md FILE
    python3.13 tools/pdf/md2html.py FILE OUT.html "概要"
    node tools/pdf/mkpdf.mjs OUT.html <絶対パス>/概要.pdf "owltiger1021 概要"

なぜ 作り直したか
  `概要.pdf` は **2026-10-28の 手書き**のまま 残っていた。
  中身は こうなって いた。

      漢字 612字   ← いまは 1,144字
      語彙 3,254語 ← いまは 6,667語
      文型 376項目 ← いまは 558項目
      タブ 5つ     ← いまは 8つ

  **手で 書いた数は 必ず 古くなる。**だから 数は ぜんぶ 数えて 出す。

何を 書くか
  概要・使い方・出典・ライセンスは **総覧**（`tools/souran.py`）に ある。
  ここに しか 無いのは **技術者向けの 3つ**：
    ① ファイル構成（どの画面が どのデータを 読むか）
    ② 手元で 動かす 方法
    ③ データの 足し方（漢字・語彙）
  重なる所は 書かず、総覧を 指す。

ファイル構成は `tools/souran.py` の `TREE` を そのまま 使う。
**TREE は 実物と ずれたら 止まる**（画面が 増えたのに 載っていない／
載っているのに 実物が 無い）。二重に 持たない。
"""
import importlib.util
import io
import json
import os
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'


def load(name, path):
    s = importlib.util.spec_from_file_location(name, R + path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def gather():
    return load('ov', 'tools/overview.py').gather()


def souran_tree():
    """`tools/souran.py` の TREE と 点検を そのまま 借りる。

    souran.py は 読み込むだけでは 何も しない（`--html`/`--md` が 要る）ので、
    そのまま import してよい。
    """
    m = load('sr', 'tools/souran.py')
    m.tree()            # ← ここで 実物と 合っているかを 見る。合わなければ 止まる
    return m.TREE


def kb(p):
    f = R + p
    return os.path.getsize(f) / 1024. if os.path.exists(f) else 0


def main():
    d = gather()
    TREE = souran_tree()
    ver = json.load(io.open(R + 'version.json', encoding='utf-8'))['version']
    o = []
    A = o.append

    A('# owltiger1021　概要《がいよう》（引き継ぎ用）')
    A('')
    A('**版 %s**　この紙の数は すべて `tools/gaiyou.py` が データを数えて出しています。'
      '手で書いた数は ありません。' % ver)
    A('')
    A('| | |')
    A('|---|---|')
    A('| 公開 | https://owlwindkaze-ux.github.io/owltiger1021/ |')
    A('| リポジトリ | https://github.com/owlwindkaze-ux/owltiger1021 |')
    A('| 運用費 | ¥0（GitHub Pages・外部の部品なし） |')
    A('')
    A('> **この紙は 技術者向けです。**何のシステムかは `このシステムは何か.pdf`、'
      '全体の数と 作りは `総覧.pdf`、使い方は `使用説明書.pdf` にあります。'
      '**出典とライセンスは 総覧にあります**（ここには重ねて書きません）。')
    A('')
    A('## いまの中身')
    A('')
    A('| | 数 |')
    A('|---|---:|')
    for lab, v in (('漢字', d['kanji']), ('言葉', d['vocab']), ('練習問題の例文', d['sent']),
                   ('文型', d['gram']), ('読解の文章', d['read'].get('passages', 0)),
                   ('聴解の設問', d['choukai']), ('手書きで引ける漢字', d['tegaki']),
                   ('やさしい日本語の説明', d['meanja']), ('⚠️ 安全の注意', d['caution'])):
        A('| %s | %s |' % (lab, '{:,}'.format(v)))
    A('')

    A('## ① ファイル構成')
    A('')
    A('どの画面が どのデータを読むか。`tools/souran.py` の `TREE` から出しています。'
      '**画面が増えたのに載っていない／載っているのに実物が無い ときは止まります。**')
    A('')
    A('```')
    for disp, f, note, _ in TREE:
        if disp is None:
            A('')
            continue
        size = ('%6.0f KB' % kb(f)) if f and os.path.exists(R + f) else '        '
        A('%-34s %s  %s' % (disp, size, note))
    A('```')
    A('')

    A('## ② 手元で動かす')
    A('')
    A('JSONを読み込むので、**ファイルを直接ひらくのではなく、'
      'かんたんなサーバーを立てて**ひらいてください。')
    A('')
    A('```')
    A('git clone https://github.com/owlwindkaze-ux/owltiger1021.git')
    A('cd owltiger1021')
    A('python3 -m http.server 8000')
    A('  → ブラウザで http://localhost:8000')
    A('```')
    A('')
    A('## ③ データの足し方')
    A('')
    A('**漢字**　`kanji-data.json` の `kanji` に足します。')
    A('')
    A('```json')
    A('{ "character": "新", "level": "N4", "strokes": 13,')
    A('  "on": ["しん"], "kun": ["あたら.しい", "あら.た"],')
    A('  "meanings": ["new"], "meanings_id": ["baru"],')
    A('  "radical": {"character": "斤", "name": "おのづくり", "meaning": "axe"},')
    A('  "examples": [{"word": "新聞", "reading": "しんぶん",')
    A('                "meaning": "newspaper", "meaning_id": "surat kabar",')
    A('                "jlpt": "N5"}] }')
    A('```')
    A('')
    A('書き順も足すときは `kanji-strokes.json` に、その字のSVGパスを'
      '**筆順どおりの配列**で足します（KanjiVG から取れます）。')
    A('')
    A('**言葉**　`vocab-data.json` の `words` に足し、**かならず**')
    A('')
    A('```')
    A('python3 tools/split-data.py')
    A('```')
    A('')
    A('を通します。レベル別ファイル（`vocab-n*.json`）と目次（`vocab.json`）を'
      '作り直すもので、忘れると**画面とデータが食いちがいます**。')
    A('')
    A('**コースの週わり**　語彙・文型を足したら、**かならず**')
    A('')
    A('```')
    A('node tools/hani/alloc.js        # → /tmp/hani/plan.json')
    A('node tools/n2plan/alloc.js      # → /tmp/n2plan/plan.json')
    A('python3 tools/build-weeks.py')
    A('```')
    A('')
    A('を通します。通さないと**画面の週わりと紙の範囲表がずれます**。'
      '実際、文型を128→244項目に増やしたとき これを忘れ、'
      '**91項目がどの週にも入らないまま5週間**過ぎました（SPEC 2.6-z92）。')
    A('')
    A('## 直したら かならず通すもの')
    A('')
    A('```')
    A('for f in tools/check-*.py; do python3 "$f" || true; done     # 18本・3秒')
    A('')
    A('(setsid python3 -m http.server 8899 >/dev/null 2>&1 < /dev/null &)')
    A('node tools/check-ui.mjs                                      # 実ブラウザ・15分')
    A('```')
    A('')
    A('**push すると GitHub でも 18本が自動で走ります**'
      '（`.github/workflows/check.yml`）。緑か赤の印が出ます。')
    A('')
    A('手順はすべて `.claude/skills/owltiger-change/SKILL.md` と'
      '`tools/README.md` にあります。')
    return '\n'.join(o)


if __name__ == '__main__':
    t = main()
    if '--md' in sys.argv:
        p = sys.argv[sys.argv.index('--md') + 1]
        io.open(p, 'w', encoding='utf-8').write(t)
        print('書きました: %s（%d文字）' % (p, len(t)))
    else:
        sys.stdout.write(t)
