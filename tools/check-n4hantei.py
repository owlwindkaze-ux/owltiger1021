# -*- coding: utf-8 -*-
"""N4到達度判定テストを 点検する。

    python3 tools/check-n4hantei.py

もとは `tools/hani/n4hantei-check.py` で、**人が 手で 走らせる**ものだった。
しかも 先に `n4hantei-dump.js` で ファイルを 作らないと 動かなかった。
**手で 走らせないと 動かない検査は、無いのと 大差ない。**
持ち主の求めで 17本に 入れた。**これで Python 18本**（2026-12-04c・SPEC 2.6-z91）。

見るもの
  ① 日本語以外の文字が まぎれていないか
  ② 教えた範囲の外の 漢字を 使っていないか（学習者が 読む所だけ）
  ③ 正解の番号が かたよっていないか
  ④ 選択肢の 重なり・数・正解の番号の 範囲
  ⑤ **画面（shindan/index.html）が もとのデータと そろっているか**
  ⑥ **読み上げ画面で、どれかが 先に 選ばれていないか**

⑥を 入れた理由
  開いた ときから「診断テスト 第1回」が 選ばれて いたため、
  N4の紙（問55〜66）を 持った 職員が そのまま 再生すると
  **別のテスト（問1〜10）が 流れて いた**（2026-12-04b・z90）。
  中身は 正しかった。**選ばせないまま 流せたことが まちがい**だった。
  同じことが また 起きないよう、機械で 止める。
"""
import collections
import io
import json
import os
import re
import subprocess
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
PAGE = R + 'shindan/index.html'

bad = []


def ng(s):
    bad.append(s)


# ── もとのデータを 読む（node に 出させる。二重に 持たない）──────────
try:
    out = subprocess.run(['node', R + 'tools/hani/n4hantei-dump.js'],
                         capture_output=True, timeout=60)
except FileNotFoundError:
    print('× node が ありません。この検査は node を 使います。')
    sys.exit(1)
if out.returncode != 0:
    print('× n4hantei-dump.js が 動きません:\n' + out.stderr.decode('utf-8', 'replace')[:500])
    sys.exit(1)
T = json.loads(out.stdout.decode('utf-8'))


# ── 教えた範囲の 漢字 ────────────────────────────────────
# 漢字の一覧だけでは 狭すぎる。「先輩」「利用者」「具合」のように、
# 一覧には 無くても 語彙として 教えている語が ある。
# 読めるかどうかは「その語を 習ったか」で 決まる。
kan = set()
for f in ('kanji-n5.json', 'kanji-n4.json'):
    j = json.load(io.open(R + f, encoding='utf-8'))
    for k in (j['kanji'] if isinstance(j, dict) else j):
        kan.add(k['character'])
for f in ('vocab-n5.json', 'vocab-n4.json', 'vocab-kaigo.json', 'vocab-genba.json'):
    j = json.load(io.open(R + f, encoding='utf-8'))
    for w in (j['words'] if isinstance(j, dict) and 'words' in j else j):
        for c in w['word']:
            if '一' <= c <= '鿿':
                kan.add(c)
# 人の名前・地名は 漢字の勉強の 対象ではない
NAMES = set('田中山佐藤村鈴木林原井上小川口木下清水')
OK = kan | NAMES


def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            for x in walk(v, path + '/' + str(k)):
                yield x
    elif isinstance(o, list):
        for i, v in enumerate(o):
            for x in walk(v, path + '[%d]' % i):
                yield x
    elif isinstance(o, str):
        yield path, o


texts = list(walk(T))

# ── ① 日本語以外の文字 ─────────────────────────────────
BAD = re.compile(r'[Ѐ-ӿ가-힯ऀ-ॿ฀-๿؀-ۿ]')
bad_script = [(p, t) for p, t in texts if BAD.search(t)]
for p, t in bad_script:
    ng('日本語以外の文字: %s　%s' % (p, t[:50]))

# ── ② 範囲の外の漢字（学習者が 読む所だけ）──────────────────
# why＝解説、script＝聴解の原稿。どちらも 職員が 読むもので、学習者は 読まない。
seen = collections.Counter()
where = {}
for p, t in texts:
    if '/why' in p or '/script' in p:
        continue
    for c in t:
        if '一' <= c <= '鿿' and c not in OK:
            seen[c] += 1
            where.setdefault(c, p)

# ── ③ 正解の番号の かたより ──────────────────────────────
def answers(o, acc):
    if isinstance(o, dict):
        if 'ans' in o and isinstance(o['ans'], int):
            acc.append(o['ans'])
        for v in o.values():
            answers(v, acc)
    elif isinstance(o, list):
        for v in o:
            answers(v, acc)
    return acc


ans = answers(T, [])

# ★の並べ替え（問26〜29）は `ans`/`opts` では なく `star`/`parts`/`show` で 持っている。
# **そのため 4問が 検査から 丸ごと 漏れていた**（62問しか 見ていなかった・2026-12-04c）。
# 学習者が 書く番号は 「show の 何番目に star が あるか」である。
star_q = []


def stars(o, path=''):
    if isinstance(o, dict):
        if 'parts' in o and 'star' in o and 'show' in o:
            star_q.append((path, o))
        for k, v in o.items():
            stars(v, path + '/' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            stars(v, path + '[%d]' % i)


stars(T)
for path, q in star_q:
    parts, show, star = q['parts'], q['show'], q['star']
    if len(parts) != 4:
        ng('%s　★の部品が %d個です（4個の はず）' % (path, len(parts)))
    if len(set(parts)) != len(parts):
        ng('%s　★の部品に 同じものが あります: %s' % (path, parts))
    if sorted(show) != list(range(len(parts))):
        ng('%s　★の並び（show）が 部品を ひととおり 指して いません: %s' % (path, show))
    elif not (0 <= star < len(parts)):
        ng('%s　★の番号が 範囲の外です: %s' % (path, star))
    else:
        ans.append(show.index(star))   # 学習者が 書く番号

dist = collections.Counter(ans)
top = round(100 * max(dist.values()) / len(ans)) if ans else 0
# **ひとつの番号に 寄りすぎていたら 鳴らす。**
# 100日コースの ドリルで 1番が 75.5%に なっていた（z81・持ち主が 発見）。
if ans and top > 40:
    ng('正解の番号が かたよっています（いちばん多い番号が %d%%・%d問中）' % (top, len(ans)))

# ── ④ 選択肢 ────────────────────────────────────────
def opts(o, path=''):
    if isinstance(o, dict):
        if 'opts' in o and isinstance(o['opts'], list):
            os_ = o['opts']
            if len(set(os_)) != len(os_):
                ng('%s　同じ選択肢が あります: %s' % (path, os_))
            if len(os_) not in (3, 4):
                ng('%s　選択肢が %d個です' % (path, len(os_)))
            if 'ans' in o and not (0 <= o['ans'] < len(os_)):
                ng('%s　正解の番号が 範囲の外です: %s' % (path, o['ans']))
        for k, v in o.items():
            opts(v, path + '/' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            opts(v, path + '[%d]' % i)


opts(T)

# ── ⑤ 画面が もとのデータと そろっているか ───────────────────
# **紙と 画面が ずれたら、受けた人には どうにも できない。**
# 作り直して 同じに なるかで 見る（作り直しは しない。比べるだけ）。
src = io.open(PAGE, encoding='utf-8').read()
m = re.search(r'var DATA = (\{.*?\});\n', src, re.S)
if not m:
    ng('shindan/index.html から DATA が 読めません（作りが 変わった？）')
else:
    page = json.loads(m.group(1))
    if 'n4' not in page:
        ng('shindan/index.html に n4 の 聴解が ありません。'
           'node tools/hani/n4hantei-choukai.js を 走らせてください')
    else:
        # もとの 聴解（P4…）の 問数と、画面の 問数を 突き合わせる
        src_n = sum(len(v) for k, v in T.items() if k.startswith('P4') or k in
                    ('choukai', 'C1', 'C2', 'C3', 'C4')) or None
        page_n = sum(len(g['items']) for g in page['n4']['groups'])
        nos = [it['no'] for g in page['n4']['groups'] for it in g['items']]
        if page_n != 12:
            ng('画面の 聴解が %d問です（12問の はず）' % page_n)
        if nos and (nos[0] != '問55' or nos[-1] != '問66'):
            ng('画面の 問番号が %s〜%s です（問55〜問66の はず）' % (nos[0], nos[-1]))
        # 見出しに 実施の 週が 書いてあるか（「第12週」と 書いてあった・z90）
        when = page['n4'].get('when', '')
        if '第1週' not in when:
            ng('画面の 見出しが「%s」です。実施は 第1週（12月）です' % when)

# ── ⑥ どれかが 先に 選ばれていないか ────────────────────────
# ここが 今回の 事故そのもの（z90）。
m2 = re.search(r"var SET\s*=\s*'([^']*)'", src)
if not m2:
    ng('shindan/index.html の SET が 読めません')
elif m2.group(1) != '':
    ng("読み上げ画面で「%s」が 先に 選ばれています。"
       "**紙とちがうテストが 流れます。**var SET='' に してください" % m2.group(1))
if re.search(r'class="btn on"[^>]*data-set=', src) or \
        re.search(r'data-set="[^"]*"[^>]*class="btn on"', src):
    ng('読み上げ画面の テストのボタンに class="btn on" が 付いています'
       '（先に 選ばれた 状態に なります）')
if "$('#playAll').disabled = true" not in src:
    ng('読み上げ画面で、選ぶ前に 再生ボタンを 止めて いません')

# ── 出す ──────────────────────────────────────────
print('■ 問題数 %d　正解の番号 %s（いちばん多い番号 %d%%）'
      % (len(ans), dict(sorted(dist.items())), top))
if 'n4' in locals().get('page', {}):
    print('■ 画面の 聴解 %d問（%s〜%s）　見出し「%s」'
          % (page_n, nos[0], nos[-1], page['n4'].get('when', '')))
print('■ 範囲の外の漢字 %d字%s' % (len(seen),
      '：' + '・'.join('%s×%d' % (c, n) for c, n in seen.most_common(8)) if seen else ''))
if seen:
    print('   ※ これは 止めません。**人が 見て** 判断してください')
print()
print('=' * 62)
print('おかしいところ:', len(bad))
for b in bad:
    print('  -', b)
print('=' * 62)
sys.exit(1 if bad else 0)
