# -*- coding: utf-8 -*-
"""版（バージョン）が 全部の ファイルで そろっているかを 点検する。

  見ないもの：`tools/kaigo/build.py` の VER。これは **紙を作った日**で、
  サイトの版とは 意味が ちがう。そろえようとすると、中身が 変わっていない
  PDF 12本を 作り直すことに なり、履歴（.git）が むだに ふくらむ。

    python3 tools/check-version.py

なぜ作ったか
  版を上げるとき、ファイルが 9つ あるので 必ず どこかが 残る。
  2度 やった。1度目は bunpo/index.html の VERSION が 2026-09-04 のままで、
  文型の画面に「古い版が残っています」の帯が 出っぱなしに なっていた。
  2度目は 一括置換の書き方を まちがえて（'a;' を 'b;' に、と 書いたが
  実際の文字は "a';" だった）3つのファイルが 空振りした。**目では 気づけない。**

  ここが そろっていないと、学習者の画面に 黄色い帯が 出るか、
  毎回 むだに 1回 読み直す。
"""
import io, json, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
WANT = json.load(io.open(R + 'version.json', encoding='utf-8'))['version']

# (ファイル, 探す形)
SPOTS = [
    ('index.html', r"var PAGE_VER = '([^']+)'"),
    ('fukushu/index.html', r"var PAGE_VER = '([^']+)'"),
    ('moshi/index.html', r"var PAGE_VER = '([^']+)'"),
    ('n2/index.html', r"var PAGE_VER = '([^']+)'"),
    ('shinjin/index.html', r"var PAGE_VER = '([^']+)'"),
    ('kaigo/index.html', r"var PAGE_VER = '([^']+)'"),
    ('staff/index.html', r"var PAGE_VER = '([^']+)'"),
    ('n3.html', r"var PAGE_VER = '([^']+)'"),
    ('bunpo/index.html', r"const VERSION = '([^']+)'"),
    ('dokkai/index.html', r"const VERSION = '([^']+)'"),
    ('kanji.html', r"const VERSION = '([^']+)'"),
    ('bunpo/grammar.json', r'"app_version": "([^"]+)"'),
]

bad = []
print('■ version.json の 版：%s' % WANT)

# ── 手で 書いた SPOTS だけでは 取りこぼす（2026-12-16・SPEC 2.6-z111）──
# 版を 上げるとき、**いまの版で grep して 出た ファイルだけ**を 直していた。
# すでに 古い版で 止まっている ファイルは grep に 出ないので、
# 止まったまま さらに 置いていかれる。`tsukaiwake.json` が 2026-12-15c、
# `kanji.json`・`vocab.json` が 2026-09-14b で 止まっていた。
# **自分で 探す**ようにして、SPOTS に 足し忘れても 気づくようにする。
_HAVE = {f for f, _ in SPOTS}
_PAT = re.compile(r"(?:var PAGE_VER = '|const VERSION = '|\"app_version\": \")"
                  r"(20\d\d-\d\d-\d\d[a-z]?)")
for _root, _ds, _fs in os.walk(R):
    _ds[:] = [d for d in _ds if d not in ('node_modules', '.git', '.github')]
    for _f in sorted(_fs):
        if not _f.endswith(('.html', '.json')):
            continue
        _p = os.path.join(_root, _f)
        _rel = os.path.relpath(_p, R)
        if _rel in _HAVE:
            continue
        _vs = set(_PAT.findall(io.open(_p, encoding='utf-8', errors='ignore').read()))
        if _vs and _vs != {WANT}:
            bad.append('%s：版が %s で 止まっています（version.json は %s）'
                       % (_rel, '・'.join(sorted(_vs)), WANT))
        elif _vs:
            print('  %-24s %-14s OK（自分で 見つけた）' % (_rel, WANT))

for f, pat in SPOTS:
    s = io.open(R + f, encoding='utf-8').read()
    m = re.search(pat, s)
    got = m.group(1) if m else None
    ok = got == WANT
    print('  %-24s %-14s %s' % (f, got or '（見つからない）', 'OK' if ok else '←ちがう'))
    if not ok:
        bad.append('%s：%s（version.json は %s）' % (f, got or '見つからない', WANT))

# 画面に 版を 書いてある所（footer など）も 見る
for f in ['kaigo/index.html', 'staff/index.html']:
    s = io.open(R + f, encoding='utf-8').read()
    for m in re.finditer(r'>(\d{4}-\d{2}-\d{2}[a-z]?)<', s):
        if m.group(1) != WANT:
            bad.append('%s：画面に 書いてある版 %s が ちがう' % (f, m.group(1)))

print()
print('=' * 62)
print('そろっていない所:', len(bad))
for b in bad: print('  -', b)
print('=' * 62)
sys.exit(1 if bad else 0)
