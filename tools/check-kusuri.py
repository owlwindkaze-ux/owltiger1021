# -*- coding: utf-8 -*-
"""**具体的な 薬の 名前が 語彙に 戻っていないか**（SPEC 2.6-z113）。

持ち主から「軟膏を含め、具体的な薬の名前は、省きましょう」。
2026-12-16 に 42語 消した（アズノール軟膏・カロナール錠・マグミット・
セフトリアキソン…）。商品名や 成分名は **日本語の 力では なく
その施設の 事情**で、N3にも 出ない。

**消したのは 薬の 名前だけ**である。残っている もの ──
  一般の ことば  軟膏・眼軟膏・坐薬・錠剤・点眼・外用薬・内服・塗布・処方・
                 下剤・眠剤・抗生剤・胃薬・ゲル・ローション・白色ワセリン
  用具の 商品名  リハパンツ・エアーマット・マックスベルト・ハイゼガーゼ など
                 （**薬では ない**ので 指示の 外）

申し送りの 記録から 語を 足す 道具が また 拾ってくる ことが ある。
**戻ってきたら 鳴らす。**

見るもの
  ① 消した 42語が 語彙に 戻っていない
  ② 例文・漢字の 用例にも 戻っていない
  ③ **一般の ことばを まちがえて 消していない**（これが いちばん こわい）
  ④ 新しい 商品名らしき 語（「〜軟膏」「〜錠」「〜坐薬」で カタカナ始まり）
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

# 2026-12-16 に 消した 42語
KESHITA = [
    'アズノール軟膏', 'アンテベート軟膏', 'アンヒバ坐薬', 'イソジンシュガー',
    'エキザルベ', 'エキザルベ軟膏', 'オイラックス', 'カロナール錠', 'カロナール錠200',
    'ガスモチン', 'ゲーベンクリーム', 'ゲンタシン軟膏', 'ゲンタシン軟膏0.1％',
    'セフトリアキソン', 'ソフラチュール', 'ソフラチュール貼付剤', 'タクロリムス軟膏',
    'タリージェ', 'デルモベート軟膏', 'ヒルドイド', 'ヒルドイド軟膏', 'ヒルロイド軟膏',
    'ピコ', 'ピコスルファートナトリウム', 'フシジンレオ軟膏', 'プロスタンディン軟膏',
    'プロペト', 'ボルタレンゲル', 'マイコスポール軟膏', 'マイザー軟膏',
    'マイザー軟膏0.05％', 'マグミット', 'メサデルムクリーム', 'メサデルムローション',
    'ラミシール軟膏', 'リボトリール錠', 'リンデロンVG軟膏', 'リンデロンVGローション',
    'レボフロキサシン点眼薬', 'ロコイド軟膏', 'ロコイド軟膏0.1％', '大建中湯',
]
# 消しては いけない もの
NOKOSU = ['軟膏', '眼軟膏', '坐薬', '錠剤', '点眼', '外用薬', '内服', '塗布', '処方',
          '下剤', '眠剤', '抗生剤', '胃薬', 'ゲル', 'ローション', '白色ワセリン',
          'リハパンツ', 'エアーマット', 'マックスベルト', '馬油クリーム',
          'ハイゼガーゼ', 'メロリンガーゼ', '点眼薬', '与薬', '服用', '屯用']

V = {}
for f in sorted(glob.glob(R + 'vocab-*.json')):
    d = json.load(io.open(f, encoding='utf-8'))
    if isinstance(d.get('words'), list):
        for w in d['words']:
            V.setdefault(w['word'], (w, os.path.basename(f)))

# ① 戻っていないか
for k in KESHITA:
    if k in V:
        bad('薬の名前「%s」が 語彙に 戻っています（%s）' % (k, V[k][1]))

# ② 例文・漢字の 用例
S = json.load(io.open(R + 'sentences.json', encoding='utf-8'))
S = S.get('sentences') or S
for k in KESHITA:
    if k in S:
        bad('薬の名前「%s」の 例文が 残っています' % k)
SI = json.load(io.open(R + 'sentences-id.json', encoding='utf-8'))['sentences_id']
for k in KESHITA:
    if k in SI:
        bad('薬の名前「%s」の 尼語訳が 残っています' % k)
for f in sorted(glob.glob(R + 'kanji-*.json')):
    d = json.load(io.open(f, encoding='utf-8'))
    if not isinstance(d.get('kanji'), list):
        continue
    for kj in d['kanji']:
        for e in (kj.get('examples') or []):
            if e.get('word') in KESHITA:
                bad('漢字「%s」の 用例に 薬の名前「%s」が 残っています'
                    % (kj['character'], e['word']))

# ③ **消しすぎて いないか**
for k in NOKOSU:
    if k not in V:
        bad('残すはずの ことば「%s」が 語彙から 消えています' % k)

# ④ 新しく 入ってきた 商品名らしき 語
#    カタカナで 始まり「〜軟膏／〜錠／〜坐薬／〜クリーム／〜ローション」で 終わる。
#    「馬油クリーム」のように 漢字で 始まる ものは 商品名では ないので 外す。
ATARA = re.compile(r'^[ァ-ヴー]{2,}.*?(軟膏|錠|坐薬|クリーム|ローション|ゲル|点眼薬)$')
SHIRO = {'ローション', 'ゲル', 'クリーム', 'アイスクリーム'}
for w in sorted(V):
    if w in SHIRO or w in NOKOSU:
        continue
    if ATARA.match(w):
        bad('商品名らしき 語が 入っています：%s（%s）'
            % (w, (V[w][0].get('meaning_id') or '')[:40]))

print('■ 具体的な 薬の 名前（2026-12-16 に 42語 省いた）')
print('   語彙 %s語／消した語の 出戻り なし' % format(len(V), ','))
print('   **用具の 商品名（リハパンツ・ハイゼガーゼ など）は 残している。**'
      '薬では ないため。')
print()
print('=' * 58)
print('おかしいところ:', len(ng))
for x in ng[:12]:
    print('  -', x)
print('=' * 58)
sys.exit(1 if ng else 0)
