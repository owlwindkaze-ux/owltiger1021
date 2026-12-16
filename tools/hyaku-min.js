/* 100日コースの **1日あたりの 分**を、100日コース自身の データから 数える。
   （2026-12-16・SPEC 2.6-z112）

   持ち主から「新人コースで、N3レベルの学習は第7週以降だが、途中で
   100日コースになっている。内容は、N3を十分にフォローできてるか。」

   調べたところ **N3の 範囲は 100% 入っていた**（漢字374・語彙2,128・
   文型244 の もれ 0）。足りていなかったのは **時間の 書き方**である。

   第17〜30週の 紙には こう 書いてあった。

     1日1時間46分 ＝ 勉強会40分（100日コースの日課）＋ 家65分（漢字3字＋語彙33語）

   ところが この 106分は **漢字・語彙・文型・読解・聴解だけを 数えた 数**で、
   100日コースは 1分も 入っていない。入っていない ものから 40分を 抜いて
   100日コースに あてていた。だから **100日コースの ぶんが まるごと 消えて**いた。

   持ち主の 判断は「**時間表記だけ直す**」。範囲は 削らない。
   紙に ほんとうの 時間を 書く。そのために ここで 数える。

   ものさしは 学習範囲表（gen.js の MIN）と **同じ**にする。
     本文1本 8分（N3の読解）／語 2.5分（新規）／文法 5分（新規）
   問の 答え合わせは まだ 入れていない（入れると もっと 増える）。 */
const fs = require('fs');
const R = __dirname + '/../';

/** 新人コース 第w週 → 100日コース 第(w-16)週。第17週より前は 0。 */
const HYAKU_WEEK = w => (w >= 17 ? w - 16 : 0);

let _cache = null;
/** 100日コース 第n週の 中身を 数える（n を 省くと 全14週）。 */
function hyakuWeeks() {
  if (_cache) return _cache;
  const s = fs.readFileSync(R + 'n3.html', 'utf8');
  const i = s.indexOf('var WEEKS = ') + 'var WEEKS = '.length;
  const j = s.indexOf('\n', i);
  const W = JSON.parse(s.slice(i, j).trim().replace(/;$/, ''));
  _cache = {};
  for (const k of Object.keys(W)) {
    let pas = 0, voc = 0, gra = 0, q = 0;
    const days = W[k].days || [];
    for (const d of days) {
      for (const b of (d.blocks || [])) {
        if (b.t === 'passage') pas++;
        else if (b.t === 'q') q++;
        else if (b.t === 'table') voc += (String(b.v).match(/<tr><td>\d+<\/td>/g) || []).length;
        else if (b.t === 'p' && /<b>[①-⑩]/.test(String(b.v || ''))) gra++;
      }
    }
    _cache[+k] = { days: days.length, pas, voc, gra, q };
  }
  return _cache;
}

/** 新人コース 第w週に かかる 100日コースの 1日あたりの 分（第17週より前は 0）。 */
function hyakuMin(w) {
  const n = HYAKU_WEEK(w);
  if (!n) return 0;
  const c = hyakuWeeks()[n];
  if (!c || !c.days) return 0;
  /* 第13・14週は 模試（本番と同じ140分）。日課では ないので そのまま 140分を
     週1回と して ならす。 */
  if (n >= 13) return Math.round(140 / 7);
  return Math.round((c.pas * 8 + c.voc * 2.5 + c.gra * 5) / c.days);
}

module.exports = { HYAKU_WEEK, hyakuWeeks, hyakuMin };
