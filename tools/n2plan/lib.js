/* N2コースの 週わりで **2つのコースが 同じように 使う部分**だけを ここに 出した
   （2026-12-21・SPEC 2.6-z120）。

   コースは 2本 ある。
     n2      … 2026-08-31 はじまり・66週（N3に 8月に 受かった人）
     n2-2027 … 2027-01-04 はじまり・48週（N3に 12月に 受かった人）

   **期の 区切りと 中身は コースごとに ちがう**ので、それぞれの alloc.js に 書く。
   ここに 置くのは、**まちがえると 気づきにくい**ところだけ ──
   とくに 語彙の 配り方（A案）は 1か所に しておかないと、
   片方だけ 直して 気づかない。

   ★ この切り出しで **66週コースの 出力が 1バイトも 変わらないこと**を
     確かめてから 48週を 足した（plan.json の md5 を 突き合わせた）。 */
const fs = require('fs');
const R = '/home/user/owltiger1021/';

function load() {
  const kd = JSON.parse(fs.readFileSync(R + 'kanji-data.json', 'utf8')).kanji;
  const vw = JSON.parse(fs.readFileSync(R + 'vocab-data.json', 'utf8')).words;
  const gramFiles = ['grammar-n5.json', 'grammar-n4.json', 'grammar-n3.json',
                     'grammar-n2.json', 'grammar-kiroku.json'];
  let gAll = [];
  gramFiles.forEach(f => {
    gAll = gAll.concat(JSON.parse(fs.readFileSync(R + 'bunpo/' + f, 'utf8')).grammar);
  });
  const isN2 = x => x.level === 'N2' || (x.also || []).includes('N2');
  const f = x => x.freq || 9999;
  return {
    kd, vw, gAll, isN2,
    /* N2の札で 入っている 320字。頻度の 高い順。 */
    kN2: kd.filter(k => isN2(k) && k.level === 'N2')
           .sort((a, b) => f(a) - f(b) || a.character.localeCompare(b.character)),
    /* 介護・N3の札で 入っている 46+1字。これも N2で 出るが、別の期で 習う。 */
    kKaigoN2: kd.filter(k => k.level !== 'N2' && isN2(k)),
    vN2: vw.filter(w => w.level === 'N2'),
    gN2: gAll.filter(isN2),
    /* N3の見直しに 使う分。**N2の札を 持つ89項目は 入れない**
       （第1期で N2として 学ぶので、二度 置かない）。 */
    gN3: gAll.filter(x => x.level === 'N3' && !(x.also || []).includes('N2')),
    kN3: kd.filter(k => k.level === 'N3').sort((a, b) => f(a) - f(b)),
  };
}

/** total を weeks 週に 分ける。あまりは 前の週から 1つずつ。 */
function split(total, weeks) {
  const base = Math.floor(total / weeks), rest = total % weeks;
  return Array.from({ length: weeks }, (_, i) => base + (i < rest ? 1 : 0));
}

const isKanji = c => /[一-鿿]/.test(c);
const charsOf = w => [...(w.word || '')].filter(isKanji);

/** 語彙を 週に 配る（A案）。

    **その週に 習う漢字を 使う語を、同じ週に 置く。**
    かな・カタカナだけの語は どの週の 漢字とも 結びつかないので、
    「足りない分を 埋める」形に すると、足りなくなった週に まとめて 落ちて
    **その週が かなだらけに なる**。だから 先に 毎週の 取り分を 決めておく。

    plan[w].kanji が すでに 入っていること。plan[w].vocab を 書きこむ。 */
function allocVocab(plan, weeks, vN2, kKaigoN2) {
  const rest = vN2.slice(), used = new Set();
  const counts = split(vN2.length, weeks.length);
  const kanaAll = vN2.filter(it => charsOf(it).length === 0).length;
  const kanaPer = split(Math.round(kanaAll * counts.reduce((a, b) => a + b, 0) / vN2.length),
                        weeks.length);
  weeks.forEach((x, wi) => {
    const want = counts[wi];
    const learned = new Set();
    for (let y = 1; y <= x; y++) (plan[y].kanji || []).forEach(k => learned.add(k.character));
    kKaigoN2.forEach(k => learned.add(k.character));   /* 介護で既習の46字も読める */
    const thisWeek = new Set((plan[x].kanji || []).map(k => k.character));
    const pick = [];
    const take = (test, limit) => {
      const cap = limit === undefined ? want : Math.min(want, pick.length + limit);
      for (let j = 0; j < rest.length && pick.length < cap; j++) {
        const it = rest[j];
        if (used.has(it.word)) continue;
        if (!test(it)) continue;
        pick.push(it); used.add(it.word); rest.splice(j, 1); j--;
      }
    };
    take(it => charsOf(it).length === 0, kanaPer[wi]);
    take(it => charsOf(it).some(c => thisWeek.has(c)));
    take(it => { const c = charsOf(it); return c.length && c.every(y => learned.has(y)); });
    take(() => true);
    plan[x].vocab = pick;
  });
}

/** 聴解を「同じ音声の問題は ひとかたまり」に まとめる。
    問1と問2を 別の週に 分けないため。 */
function chouUnits(levels) {
  const html = fs.readFileSync(R + 'choukai/index.html', 'utf8');
  const a = html.indexOf('const DATA = ['), b = html.indexOf('\n];', a);
  const DATA = JSON.parse(html.slice(a + 'const DATA = '.length, b + 2))
                 .filter(p => levels.includes(p.level));
  const units = [];
  DATA.forEach(p => {
    const title = p.title.split('―')[0].trim();
    let cur = [];
    p.items.forEach((it, qi) => {
      if (it.sameAudioAs != null && cur.length) cur.push(qi + 1);
      else { if (cur.length) units.push([p.no, title, cur]); cur = [qi + 1]; }
    });
    if (cur.length) units.push([p.no, title, cur]);
  });
  return units;
}

/** 読解（N2）を id の 番号で しぼって 返す。 */
function readings(lo, hi) {
  return JSON.parse(fs.readFileSync(R + 'dokkai/reading-n2.json', 'utf8')).passages
           .filter(p => {
             const n = Number(p.id.split('-')[1]);
             return n >= lo && n <= hi;
           });
}

/** 配り残し・重複が 無いかを 見て、数を 出す。 */
function verify(plan, total, label) {
  let kt = 0, vt = 0, gt = 0;
  const seen = { k: new Set(), v: new Set(), g: new Set() };
  const bad = [];
  for (let w = 1; w <= total; w++) {
    plan[w].kanji.forEach(k => {
      kt++; if (seen.k.has(k.character)) bad.push('漢字重複 ' + k.character);
      seen.k.add(k.character);
    });
    plan[w].vocab.forEach(v => {
      vt++; if (seen.v.has(v.word)) bad.push('語彙重複 ' + v.word); seen.v.add(v.word);
    });
    plan[w].gram.forEach(g => {
      gt++; if (seen.g.has(g.id)) bad.push('文型重複 ' + g.id); seen.g.add(g.id);
    });
  }
  console.log(label + '：漢字' + kt + '／語彙' + vt + '／文型' + gt
              + '　重複:' + (bad.length ? bad.slice(0, 3) : 'なし'));
  return { kt, vt, gt, bad };
}

module.exports = { R, load, split, isKanji, charsOf, allocVocab, chouUnits, readings, verify };
