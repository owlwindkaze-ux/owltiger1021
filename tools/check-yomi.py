# -*- coding: utf-8 -*-
"""**読み（ふりがな）**を 見張る。

    python3 tools/check-yomi.py

持ち主が 見つけた：「三つ数えて立ちましょう」の 読みが **さんつ**かぞえて…
だった（正しくは **みっつ**・2026-12-07・SPEC 2.6-z96）。
そこで 読みを 全部 点検したところ、ほかにも 出てきた（SPEC 2.6-z97）。

**機械で 見られるのは「形」だけ**で、読みが 正しいかは 人が 読むしかない。
ここでは **まちがいようのない 形**だけを 止める。

見るもの
  ① 読みに **漢字が まざっている**（ふりがなに ならない）
  ② 語に 「する」が 無いのに 読みが **する で 終わる**
     ── 運動 の ふりがなが「うんどうする」に なっていた（26語）
     ── 刷る・為る・擦る は **本当に する と 読む**ので よけてある
  ③ 読みに **「(する)」**が 付いている（5語）
  ④ 語と 読みで **チルダ（〜）の 有無が ちがう**
  ⑤ `vocab-data.json` と 各レベルの ファイルで **読みが ちがう**
     ── 「三つ」は 2つの ファイルに 同じ語が あり、**片方だけ 直すと ずれる**
  ⑥ ありえない かなの 並び（っ・ん・ー で 始まる など）
  ⑦ **漢字データの 読みから 組み立てられない語の 数**が 増えていないか
     ── 今日＝きょう、風邪＝かぜ のような **熟字訓**は 組み立てられないのが
        当たり前なので、**止めずに 数だけ 見る**。増えたら 人が 見る。
"""
import glob
import io
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
ng = []
def bad(x): ng.append(x)

SURU_OK = {'刷る', '為る', '擦る'}        # 本当に 読みが「する」
KAN = re.compile(r'[一-鿿々]')
HEN = re.compile(r'^[っッんンーゃゅょャュョァィゥェォ]')

# 組み立てられない語の 数の 上限（2026-12-21 の 実際の数）。
# 熟字訓・漢字データに 無い字が ほとんど。**増えたら 人が 見る。**
#
# **120 → 131 に 増えたのは、検査が きびしく なったから**（2026-12-21・SPEC 2.6-z117）。
# この検査は **知らない字は 何でも 通す**。漢字を 636字 足したので、
# それまで 素通りしていた 11語が はじめて 見られるようになった。
# 11語とも 熟字訓か 読みのくずれで、データの まちがいでは ない：
#   眼鏡（めがね）・保護眼鏡・剃刀（かみそり）・梯子（はしご）・大凡（おおよそ）
#   呑気（のんき）・陽射（ひざし）… 熟字訓
#   天皇（てんのう＝皇 おう→のう）・踏切（ふみきり）・扇ぐ（あおぐ）・錆びる（さびる）
# 1語ずつ 目で 見て 確かめた。
TOP = 131

def kata2hira(s):
    return ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)

KD = {c['character']: c for c in
      json.load(io.open(R + 'kanji-data.json', encoding='utf-8'))['kanji']}
VOICE = {'か':'が','き':'ぎ','く':'ぐ','け':'げ','こ':'ご','さ':'ざ','し':'じ',
         'す':'ず','せ':'ぜ','そ':'ぞ','た':'だ','ち':'ぢ','つ':'づ','て':'で',
         'と':'ど','は':'ば','ひ':'び','ふ':'ぶ','へ':'べ','ほ':'ぼ'}
HAN = {'は':'ぱ','ひ':'ぴ','ふ':'ぷ','へ':'ぺ','ほ':'ぽ'}
_c = {}

def cands(ch):
    """その字の 取りうる 読み。**知らない字は None（何でも 通す）。**"""
    if ch in _c:
        return _c[ch]
    k = KD.get(ch)
    if not k:
        _c[ch] = None
        return None
    out = set()
    for r in k.get('on', []):
        out.add(kata2hira(r))
    for r in k.get('kun', []):
        r = kata2hira(r).strip('-')
        out.add(r.split('.')[0])
        out.add(r.replace('.', ''))
    for r in list(out):
        if not r:
            continue
        if r[0] in VOICE: out.add(VOICE[r[0]] + r[1:])
        if r[0] in HAN:   out.add(HAN[r[0]] + r[1:])
        if len(r) > 1 and r[-1] in 'つちくきふ': out.add(r[:-1] + 'っ')
        if r.endswith('う'): out.add(r[:-1])
        out.add(r + 'っ')
    _c[ch] = sorted({x for x in out if x}, key=len, reverse=True)
    return _c[ch]

KANA = re.compile(r'[ぁ-んァ-ヶー]')
SKIP = '〜～-ー・/／()（）0123456789０１２３４５６７８９ 「」、。'

def _go(w, r):
    memo = {}
    def go(i, j, prev):
        key = (i, j, prev)
        if key in memo: return memo[key]
        if i == len(w):
            memo[key] = (j == len(r)); return memo[key]
        c = w[i]; res = False
        if c in SKIP:
            if r.startswith(c, j) and go(i + 1, j + 1, prev): res = True
            if not res and go(i + 1, j, prev): res = True
        elif c == '々' and prev:
            cs = cands(prev)
            if cs is None:
                for n in range(1, 5):
                    if j + n <= len(r) and go(i + 1, j + n, prev): res = True; break
            else:
                for x in cs:
                    if r.startswith(x, j) and go(i + 1, j + len(x), prev): res = True; break
        elif KANA.match(c):
            if r.startswith(c, j) and go(i + 1, j + 1, prev): res = True
        else:
            cs = cands(c)
            if cs is None:
                for n in range(1, 6):
                    if j + n <= len(r) and go(i + 1, j + n, c): res = True; break
            else:
                for x in cs:
                    if r.startswith(x, j) and go(i + 1, j + len(x), c): res = True; break
        memo[key] = res; return res
    return go(0, 0, '')

def kumitate(word, read):
    word, read = kata2hira(word), kata2hira(read)
    for w in re.split(r'\s*;\s*', word):
        for r in re.split(r'\s*;\s*', read):
            if _go(w.strip(), r.strip()):
                return True
    return False

# ── 読む ────────────────────────────────────────────────
# **名前で 決め打ちに しない**（2026-12-15・z108）。
# `vocab-kanren.json`（反対語）を 足したら、語彙ファイルと まちがえて
# `KeyError: 'words'` で 落ちた。**`words` を 持つ ファイルだけ**を 見る。
def _isvocab(f):
    if f.endswith('/vocab.json'):
        return False
    try:
        return isinstance(json.load(io.open(f, encoding='utf-8')).get('words'), list)
    except Exception:
        return False
files = sorted(f for f in glob.glob(R + 'vocab-*.json') if _isvocab(f))
big = {w['word']: w for w in
       json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))['words']}

tot = 0
for f in files:
    nm = os.path.basename(f)
    for w in json.load(io.open(f, encoding='utf-8'))['words']:
        tot += 1
        word, read = w['word'], str(w.get('reading') or '')
        if not read:
            bad('%s %s：読みが ありません' % (nm, word)); continue
        # ① 読みに 漢字
        m = KAN.search(read)
        if m:
            bad('%s %s：読みに 漢字「%s」が あります → %s' % (nm, word, m.group(0), read))
        # ②③ する
        if word not in SURU_OK:
            if re.search(r'\(する\)', read):
                bad('%s %s：読みに「(する)」が あります → %s' % (nm, word, read))
            elif read.endswith('する') and not word.endswith('する'):
                bad('%s %s：語に「する」が 無いのに 読みが する で 終わります → %s'
                    % (nm, word, read))
        # ④ チルダ
        tw = ('〜' in word) or ('～' in word)
        tr = ('〜' in read) or ('～' in read)
        if tw != tr:
            bad('%s %s：チルダが 語と 読みで そろっていません → %s' % (nm, word, read))
        # ⑥ ありえない 並び
        if HEN.match(read):
            bad('%s %s：読みの 先頭が おかしいです → %s' % (nm, word, read))
        # ⑤ 二重に 持っている分の 食いちがい
        if nm != 'vocab-data.json':
            b = big.get(word)
            if b is None:
                bad('%s %s：vocab-data.json に ありません' % (nm, word))
            elif b.get('reading') != read:
                bad('%s %s：vocab-data.json と 読みが ちがいます（%s ／ %s）'
                    % (nm, word, read, b.get('reading')))
            else:
                # **読みだけでは 足りなかった**（2026-12-15）。
                # やさしい日本語の説明を 足したとき、1行の ファイルには 入って
                # vocab-data.json（多行）には 入らず、**79語 ずれたのに
                # どの検査も 鳴らなかった。**意味の欄も 突き合わせる。
                for key, nm2 in (('meaning_ja', 'やさしい日本語の説明'),
                                 ('meaning_id', '尼語の意味'),
                                 ('caution', '⚠️の注意')):
                    if (w.get(key) or '') != (b.get(key) or ''):
                        bad('%s %s：vocab-data.json と %s が ちがいます'
                            % (nm, word, nm2))

# ⑦ 組み立てられない語の 数
nokori = [w for w in big.values() if not kumitate(w['word'], w['reading'])]
print('■ 読み %d件（うち vocab-data.json %d語）' % (tot, len(big)))
print('■ 漢字データから 組み立てられない語 %d件（上限 %d）' % (len(nokori), TOP))
print('   熟字訓（今日＝きょう）や 漢字データに 無い字が ほとんど。**数だけ 見る。**')
if len(nokori) > TOP:
    bad('組み立てられない語が %d件に 増えました（前は %d件）。'
        '増えた分を 人が 見てください' % (len(nokori), TOP))

print()
print('=' * 58)
print('おかしいところ:', len(ng))
for x in ng[:12]:
    print('  -', x)
if len(ng) > 12:
    print('  …ほか %d件' % (len(ng) - 12))
print('=' * 58)
sys.exit(1 if ng else 0)
