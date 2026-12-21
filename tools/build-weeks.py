# -*- coding: utf-8 -*-
"""週の割り当て（kanji-weeks.json・bunpo/weeks.json・n2/weeks.json）を、
   割り当ての計算結果（plan.json）から 作り直す。

     node tools/hani/alloc.js       → /tmp/hani/plan.json
     node tools/n2plan/alloc.js     → /tmp/n2plan/plan.json      （66週）
     node tools/n2plan2027/alloc.js → /tmp/n2plan2027/plan.json  （48週）
     python3 tools/build-weeks.py

   **コースは 3本 ある**（2026-12-21・SPEC 2.6-z120）。
     shinjin  新人コース      2026-12-07 はじまり・30週
     n2       N2（66週）      2026-08-31 はじまり。N3に 8月に 受かった人
     n2-2027  N2（48週）      2027-01-04 はじまり。N3に 12月に 受かった人

   語彙や文型のデータを直したら、かならずこれを通す。
   通さないと、画面の週割りと PDF の範囲表がずれる。
"""
import json, io, os, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SHINJIN = os.environ.get('SHINJIN_PLAN', '/tmp/hani/plan.json')
N2 = os.environ.get('N2_PLAN', '/tmp/n2plan/plan.json')
N2B = os.environ.get('N2_2027_PLAN', '/tmp/n2plan2027/plan.json')
for p in (SHINJIN, N2, N2B):
    if not os.path.exists(p):
        sys.exit('割り当ての計算結果が ありません: ' + p + '\n  先に alloc を走らせてください。')

H = json.load(io.open(SHINJIN, encoding='utf-8'))          # {kanjiPlan, vocabPlan, gramPlan}
N = json.load(io.open(N2, encoding='utf-8'))               # {plan, PH}
NP = N['plan']
NB = json.load(io.open(N2B, encoding='utf-8'))             # 48週
NBP = NB['plan']
NBT = 48

# ---------- 漢字・語彙 ----------
kw = {
 'note': '週ごとの漢字・語彙の割り当て。kanji.html の「今週の分だけ」が読む。'
         'コースは localStorage の jlpt-course で選ぶ。'
         'もとは tools/build-weeks.py（alloc の plan.json から作る）。',
 'courses': {
  'shinjin': {
   'name': '新人コース（12月入職→7月N3）', 'start': '2026-12-07', 'total': 30,
   'kanji': {str(w): [k['character'] for k in H['kanjiPlan'].get(str(w), [])] for w in range(1, 31)},
   'vocab': {str(w): [v['word'] for v in H['vocabPlan'].get(str(w), [])] for w in range(1, 31)},
   # **読解・聴解も 週に 置く**（2026-12-08・SPEC 2.6-z102・持ち主の求め）。
   # それまで 週ごとの 割り当てが 無く、週テストには 出るのに
   # **いつ 準備するかが 書かれていなかった。**
   'dokkai': {str(w): H.get('dokkaiPlan', {}).get(str(w), []) for w in range(1, 31)},
   'choukai': {str(w): H.get('chouPlan', {}).get(str(w), []) for w in range(1, 31)},
  },
  'n2': {
   'name': 'N2ロードマップ（2026年9月→2027年12月）', 'start': '2026-08-31', 'total': 66,
   'kanji': {str(w): [k['character'] for k in NP[str(w)]['kanji']] for w in range(1, 67)},
   'vocab': {str(w): [v['word'] for v in NP[str(w)]['vocab']] for w in range(1, 67)},
  },
  'n2-2027': {
   'name': 'N2コース（2027年1月→12月）', 'start': '2027-01-04', 'total': NBT,
   'kanji': {str(w): [k['character'] for k in NBP[str(w)]['kanji']] for w in range(1, NBT + 1)},
   'vocab': {str(w): [v['word'] for v in NBP[str(w)]['vocab']] for w in range(1, NBT + 1)},
  }}}
json.dump(kw, io.open(R + 'kanji-weeks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- 文型 ----------
bw = {
 'note': '週ごとの文型の割り当て。bunpo/index.html の「今週の分だけ」が読む。'
         'もとは tools/build-weeks.py。',
 'courses': {
  'shinjin': {
   'name': '新人コース', 'start': '2026-12-07', 'total': 30,
   'weeks': {str(w): [g['id'] for g in H['gramPlan'].get(str(w), [])]
             for w in range(1, 31) if H['gramPlan'].get(str(w))},
  },
  'n2': {
   'name': 'N2ロードマップ', 'start': '2026-08-31', 'total': 66,
   'weeks': {str(w): [g['id'] for g in NP[str(w)]['gram']]
             for w in range(1, 67) if NP[str(w)]['gram']},
  },
  'n2-2027': {
   'name': 'N2コース（2027年1月→12月）', 'start': '2027-01-04', 'total': NBT,
   'weeks': {str(w): [g['id'] for g in NBP[str(w)]['gram']]
             for w in range(1, NBT + 1) if NBP[str(w)]['gram']},
  }}}
json.dump(bw, io.open(R + 'bunpo/weeks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- N2の「今週やること」 ----------
nw = json.load(io.open(R + 'n2/weeks.json', encoding='utf-8'))
for w in range(1, 67):
    nw['task'][str(w)] = NP[str(w)]['task']
    nw['counts'][str(w)] = {'k': len(NP[str(w)]['kanji']), 'v': len(NP[str(w)]['vocab']),
                            'g': len(NP[str(w)]['gram'])}
json.dump(nw, io.open(R + 'n2/weeks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- N2（48週）の「今週やること」 ----------
# **紙の冊子（全14単元）は 66週コースから そのまま 持ってくる。**同じ冊子を
# 使うので、順番も ねらいも 変えない。66週では 第8〜25週に 置いてあり、
# 基礎期（6〜22週）の 2週目から 始まる。48週の 基礎期は 2〜18週なので、
# **4週 早める**（第4〜21週）。こうすると 冊子の 1単元目が 基礎期の
# 3週目に 来て、66週と 同じ ころあいに なる。
SHIFT = 4
nb = {
 'note': ('N2コース（2027年1月→12月・48週）の週ごとの予定。n2/index.html が読む。'
          '**N3に 2026年12月に 受かった人むけ。**66週コース（n2/weeks.json）とは '
          '別のコースで、N3の見直しは 入れていない。'
          'もとは tools/n2plan2027/alloc.js → tools/build-weeks.py。'),
 'start': '2027-01-04', 'total': NBT, 'exam': '2027-12-05',
 'phases': NB['PH'],
 'task': {str(w): NBP[str(w)]['task'] for w in range(1, NBT + 1)},
 'counts': {str(w): {'k': len(NBP[str(w)]['kanji']), 'v': len(NBP[str(w)]['vocab']),
                     'g': len(NBP[str(w)]['gram'])} for w in range(1, NBT + 1)},
 'paper': dict(nw['paper'],
               weeks={str(int(k) - SHIFT): v for k, v in nw['paper']['weeks'].items()}),
}
# 紙の「late」（遅れたときの 追いつき先の週）も ずらす
for v in nb['paper']['weeks'].values():
    if 'late' in v:
        v['late'] = v['late'] - SHIFT
json.dump(nb, io.open(R + 'n2/weeks-2027.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

# ---------- 点検 ----------
VOC = {x['word'] for x in json.load(io.open(R + 'vocab-data.json', encoding='utf-8'))['words']}
KAN = {x['character'] for x in json.load(io.open(R + 'kanji-data.json', encoding='utf-8'))['kanji']}
import glob
GID = set()
for f in glob.glob(R + 'bunpo/grammar-*.json'):
    for g in json.load(io.open(f, encoding='utf-8'))['grammar']: GID.add(g['id'])
bad = []
for cn, c in kw['courses'].items():
    for wk, ws in c['vocab'].items():
        for x in ws:
            if x not in VOC: bad.append('%s第%s週の語「%s」が語彙データに無い' % (cn, wk, x))
    for wk, ks in c['kanji'].items():
        for x in ks:
            if x not in KAN: bad.append('%s第%s週の漢字「%s」が漢字データに無い' % (cn, wk, x))
for cn, c in bw['courses'].items():
    for wk, gs in c['weeks'].items():
        for x in gs:
            if x not in GID: bad.append('%s第%s週の文型「%s」が文型データに無い' % (cn, wk, x))
n_k = sum(len(v) for c in kw['courses'].values() for v in c['kanji'].values())
n_v = sum(len(v) for c in kw['courses'].values() for v in c['vocab'].values())
n_g = sum(len(v) for c in bw['courses'].values() for v in c['weeks'].values())
print('作り直した：漢字 %d字 ／ 語彙 %d語 ／ 文型 %d項目（3コース合計）' % (n_k, n_v, n_g))
print('おかしいところ:', len(bad))
for b in bad[:20]: print('  -', b)
sys.exit(1 if bad else 0)
