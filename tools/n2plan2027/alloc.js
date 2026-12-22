/* N2コース（1月はじまり・48週）の 週ごとの学習範囲を決める。

   **だれ向けか。**2026年12月の N3に 受かって、2027年1月から N2の 準備を
   はじめる人（SPEC 2.6-z120）。すでに ある 66週コース（2026-08-31はじまり）は
   **8月に N3に 受かった人**のもので、そのまま 使うと 18週 足りない。

   第1週の月曜＝2027-01-04。本試験＝2027-12-05（日）。
   **第48週の 日曜が ちょうど 本試験の日**である。

   期の 分け方（66週の 割合を 46週に うつした）
     第1期  18週   N2の 漢字・語彙・文型（第1週に 診断テスト）
     第2期   9週   読解を 主軸に
     第3期  7週    模試3回
     第4期  13週   新しい読解20本・聴解
     第5期  1週    直前

   **はじめ 基礎13週・実戦13週で 組んだら、基礎期が 平日1日95分に なった。**
   66週コースの 基礎期は 72分である。公休90分・日勤30〜40分という 予算を
   超えるので、組み直した。66週コースの 第2期には 覚えるものが 無く
   「週の予算が 大きく余る」と 書いてある。その 余りを 基礎期に 回した。
   基礎17週に すると **66週コースと 同じ 1日72分**に なる。
   読解15本を 9週で 配るので 1週2本の 週が できるが、
   第2期は もともと 予算が 余っている。

   **N3の 見直しは 入れない**（持ち主の判断・2026-12-21）。
   12月に 受かったばかりなので、第1週の 診断テストで 弱点だけ 見つけ、
   浮いた4週を 基礎期に まわす。66週コースは 第0期に 5週 かけて
   N3の 漢字374字・文型61項目を 配り直しているが、ここでは しない。

   語彙は「その週に習う漢字を使う語を同じ週に置く」（A案）。配り方は lib.js。 */
const fs = require('fs');
const L = require(__dirname + '/../n2plan/lib.js');
const R = L.R;
const D = L.load();
const kN2 = D.kN2, kKaigoN2 = D.kKaigoN2, vN2 = D.vN2, gN2 = D.gN2, kd = D.kd;
const split = L.split, charsOf = L.charsOf;

const TOTAL = 48;
const OUT = '/tmp/n2plan2027';

/* ---- 期（フェーズ）。週番号で区切る ---- */
const PH = [
 /* **第0期（診断だけの週）は 置かない**（2026-12-22・持ち主の判断）。
    診断テストは 30分ほどで 終わるので、1週を あてると すかすかに なる。
    第1週から 教材を 配り、診断は その週の 課題の 1つに する。
    基礎期が 17→18週に 広がり、1日が 72→69分に 下がる。
    **第0期のまま 教材を 置いては いけない。**画面の tasksOf が
    ph.no===0 を「N3の見直し」と みなすので、「漢字 N3」と 出てしまう。 */
 {no:1, name:'基礎構築期',       from:1,  to:18, aim:'N2の漢字・語彙・文型をひととおり「覚えた」にする。第1週に診断テスト'},
 {no:2, name:'実戦力養成期',     from:19, to:27, aim:'読解を主軸に演習量を増やし、聴解を本格的に始める'},
 {no:3, name:'模試・仕上げ期',   from:28, to:34, aim:'模試で弱点を洗い出し、その場で補強する'},
 {no:4, name:'最終追い込み期',   from:35, to:47, aim:'区分別に基準点（各19点）を安全圏へ。時間配分を固める'},
 {no:5, name:'直前期',           from:48, to:48, aim:'新しい教材は開かない。既出の高速回転のみ'},
];

const plan = {};
for (let w = 1; w <= TOTAL; w++) plan[w] = {kanji:[], vocab:[], gram:[], task:[]};

/* ---- 第1期（1〜18週・18週）：N2の漢字・語彙・文型 ----
   **第1週は 診断テストも 同じ週に やる。**診断だけの 週を 置くと、
   30分ほどで 終わって すかすかに なる（2026-12-22・持ち主の判断）。 */
{
  const w = []; for (let x = 1; x <= 18; x++) w.push(x);
  let i = 0;
  split(kN2.length, w.length).forEach((n,k) => { plan[w[k]].kanji = kN2.slice(i, i+n); i += n; });
  i = 0;
  split(gN2.length, w.length).forEach((n,k) => { plan[w[k]].gram = gN2.slice(i, i+n); i += n; });
  L.allocVocab(plan, w, vN2, kKaigoN2);
  /* 第1週の 課題。漢字・語彙・文型の 行は counts から 画面が 作るので、
     ここには そのほかだけ 書く。
     **「弱点マップ」という道具は 無かった**（言葉だけが 課題の文と 表に あり、
     書く所が どこにも 無い・SPEC 2.6-z121）。実体は 診断テストの 結果の画面。 */
  plan[1].task.push('N2診断テスト（29問）を受ける。終わると 言語知識・読解・聴解の'
                  + '3つの点と、区分ごとの助言が 画面に 出る');
  plan[1].task.push('診断の結果を見て、どこに 時間を 多めに かけるか 決める');
  /* ★ 画面に出る文に ** を 書かない（太字に ならず 星印が そのまま 出る・手順書7）。 */
  plan[1].task.push('診断の結果は この端末にだけ 残る。機種を変えると 消えるので、'
                  + '3つの点を 紙に 控えておく');
  plan[1].task.push('N3の見直しはしない。12月に受かったばかりなので、'
                  + 'まちがえたところに残っている分だけを回す');
  plan[1].task.push('1日の使い方を決める（公休90分・日勤30〜40分・早出40分）');
  plan[18].task.push('到達度確認テスト。区分ごとに何点取れるか見る');
}

/* ---- 第2期（19〜27週・9週）：読解を主軸に ----
   読解は はじめに書いた15本（n2-01〜15）。9週なので、6週は 2本になる。
   この期は もともと 覚えるものが 無く 予算が 余るので、縮めても もつ。 */
{
  const rd = L.readings(1, 15);
  const cut = split(rd.length, 9);
  let ri = 0;
  for (let x = 19; x <= 27; x++){
    const n = cut[x - 19];
    for (let t = 0; t < n; t++){
      const p = rd[ri++];
      plan[x].task.push('読解 N2を1本（' + p.type + '「' + p.title + '」）。時間を計る（15〜25分）');
    }
    plan[x].task.push('読解 N3を1本、速さの練習として（10分。短文3分・中文4分30秒が目安）');
    plan[x].task.push('聴解 週6問。2日に分けて 1日15分（N2の統合理解から始め、終わったらN3を「ふつう」の速さで）');
    plan[x].task.push('語彙の「要復習」を 1日60語');
    plan[x].task.push('文型の「要復習」を 1日10項目');
  }
  if (ri !== rd.length) throw new Error('第2期の読解の配り残し ' + ri + '/' + rd.length);
  plan[19].task.unshift('第2期はじめ。公休90分の使い方を決める（読解25分＋読解N3 10分＋聴解15分＋要復習40分）');
  plan[24].task.push('読解と聴解を、本番の速さで通してみる（模試は第3期から）');
}

/* ---- 第3期（28〜34週・7週）：模試3回 ----
   66週コースは 1回につき 3週（受ける／言語知識の直し／読解・聴解の直し）
   かけているが、7週しか ないので **1回につき 2週**（受ける／直す）に して、
   最後の1週を 3回ぶんの 見直しに あてる。 */
{
  const rounds = [[28, 29, '①'], [30, 31, '②'], [32, 33, '③']];
  rounds.forEach(function(r){
    const [w1, w2, no] = r;
    plan[w1].task.push('模試' + no + 'を 受ける（本番と同じ155分。土曜に通しで）');
    plan[w1].task.push('区分ごとの点（言語知識・読解・聴解）を 記録する');
    plan[w2].task.push('模試' + no + 'の まちがい直し。言語知識は「要復習」に印を付け、'
                     + '読解は もう一度 時間を計って解く');
    [w1, w2].forEach(function(w){ plan[w].task.push('聴解 毎日10分（本番の速さ）'); });
  });
  plan[34].task.push('3回の点の動きを 並べて 見る。19点に とどかない区分が 残っていないか');
  plan[34].task.push('とどかない区分が あれば、第4期の はじめ3週を そこに あてる');
  plan[34].task.push('聴解 毎日10分（本番の速さ）');
}

/* ---- 第4期（35〜47週・13週）：新しい読解20本・聴解で仕上げる ---- */
{
  const rd = L.readings(16, 999);
  const units = L.chouUnits(['N2']);
  const weeks = []; for (let x = 35; x <= 47; x++) weeks.push(x);
  const rcut = split(rd.length, weeks.length), ccut = split(units.length, weeks.length);
  const cycle = ['漢字・語彙','漢字・語彙','漢字・語彙','漢字・語彙','文型','文型','文型','文型'];
  let ri = 0, ci = 0;
  weeks.forEach((x, n) => {
    for (let t = 0; t < rcut[n]; t++){
      const p = rd[ri++];
      const num = Number(p.id.split('-')[1]);
      const tail = (num <= 30) ? '）。模試で解いた文章の二周目' : '）。時間を計る';
      plan[x].task.push('読解 N2を1本（' + p.type + '「' + p.title + '」' + tail);
    }
    const take = units.slice(ci, ci + ccut[n]); ci += ccut[n];
    const byp = new Map();
    take.forEach(([no, title, qs]) => {
      const key = no + '\u0000' + title;
      byp.set(key, (byp.get(key) || []).concat(qs));
    });
    byp.forEach((qs, key) => {
      const [no, title] = key.split('\u0000');
      const rng = qs.length > 2 ? (qs[0] + '〜' + qs[qs.length - 1]) : qs.join('・');
      plan[x].task.push('聴解 ' + no + '（' + title + '）の 問' + rng + '（模試で聞いた問題の二周目）');
    });
    plan[x].task.push(cycle[n % cycle.length] + 'の「要復習」を 回す');
    plan[x].task.push('まちがえた問題だけを、もう一度');
    plan[x].task.push('土曜は本番と同じ155分で通し演習');
  });
  if (ri !== rd.length || ci !== units.length) throw new Error('第4期の配り残し ' + ri + '/' + ci);
  plan[38].task.push('模試④（区分ごとに19点を超えているか見る）');
  plan[42].task.push('模試⑤');
  plan[46].task.push('模試⑥（最後の本番形式）');
}

/* ---- 第5期（48週）：直前 ---- */
plan[48].task.push('新しい教材は開かない。まちがえた問題と、覚えた印のない語だけを見る');
plan[48].task.push('前日は勉強しない。持ち物と会場・時間を確かめる');
plan[48].task.push('12月5日（日）本試験');

fs.mkdirSync(OUT, {recursive:true});
fs.writeFileSync(OUT + '/plan.json', JSON.stringify({plan, PH}));

/* ---- 点検 ---- */
console.log('N2コース（2027年1月→12月・48週）');
L.verify(plan, TOTAL, '割り当て合計');
console.log('第1期 N2：漢字'+kN2.length+'字・語彙'+vN2.length+'語・文型'+gN2.length+'項目');
let hit=0, tot=0;
for (let w=1; w<=18; w++){
  const tw = new Set(plan[w].kanji.map(k=>k.character));
  plan[w].vocab.forEach(v => { tot++; if(charsOf(v).some(c=>tw.has(c))) hit++; });
}
console.log('第1期：その週の漢字を使う語 '+hit+'/'+tot+'語（'+Math.round(hit/tot*100)+'%）');
let ok=0, all=0;
const learnedAll = new Set();
kKaigoN2.forEach(k => learnedAll.add(k.character));
kd.filter(k => ['N5','N4','N3'].includes(k.level)).forEach(k => learnedAll.add(k.character));
for (let w=1; w<=18; w++){
  plan[w].kanji.forEach(k => learnedAll.add(k.character));
  plan[w].vocab.forEach(v => { all++; const c = charsOf(v); if (!c.length || c.every(x => learnedAll.has(x))) ok++; });
}
console.log('第1期：その週までに習った漢字だけで読める語 '+ok+'/'+all+'語（'+Math.round(ok/all*100)+'%）');
console.log('週ごとの数（第1期）：');
[1,6,10,14,18].forEach(w => console.log('  第'+w+'週  漢字'+plan[w].kanji.length+'　語彙'+plan[w].vocab.length+'　文型'+plan[w].gram.length));
