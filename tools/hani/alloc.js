const fs = require('fs');
const R = '/home/user/owltiger1021/';
const kd = JSON.parse(fs.readFileSync(R+'kanji-data.json','utf8')).kanji;
const vw = JSON.parse(fs.readFileSync(R+'vocab-data.json','utf8')).words;
const gN4 = JSON.parse(fs.readFileSync(R+'bunpo/grammar-n4.json','utf8')).grammar;
const gN3 = JSON.parse(fs.readFileSync(R+'bunpo/grammar-n3.json','utf8')).grammar;

const f = x => x.freq || 9999;
const byFreq = lv => kd.filter(k => k.level === lv).sort((a,b) => f(a)-f(b) || a.character.localeCompare(b.character));

/* ---- 漢字：週ごとに何字ずつか ---- */
function split(total, weeks){          /* できるだけ均等に分ける */
  const base = Math.floor(total/weeks), rest = total % weeks;
  return Array.from({length:weeks}, (_,i) => base + (i < rest ? 1 : 0));
}
const kanjiPlan = {};                  /* 週 → 漢字の配列 */
(function(){
  /* ---- 2026-12-08・SPEC 2.6-z101：N5・N4を 復習として 6週に 詰めた ----
     持ち主から「**N4,N5相当分を、もっとタイトにしてはどうですか？
     復習とかんがえれば**」。

     実習生は **入国時に N4相当**を 持っている。N5・N4は **新しく 覚える**のでは
     なく **思い出す**作業である。同じ率で 数えていたのが おかしかった。

     復習の率（語1分・漢字1.5分・文型2.5分）で 数え直すと：

       いまのまま（12週）  復習期 1時間00分 ／ N3期 **2時間02分**
       **6週に 詰める**    復習期 1時間34分 ／ N3期 **1時間36分**
       4週に 詰める        復習期 2時間07分 ／ N3期 1時間30分

     **6週が いちばん 平ら**で、山が 2時間3分 → 1時間36分に 下がる。
     しかも **N3に 16週 → 22週** 取れる。N3が 本番である。 */
  const n5 = byFreq('N5'), n4 = byFreq('N4'), n3 = byFreq('N3');
  const rev = n5.concat(n4);                       /* 復習ぶん（N5＋N4）*/
  let i = 0;
  split(rev.length, 6).forEach((n,w) => { kanjiPlan[w+1] = rev.slice(i, i+n); i += n; });
  i = 0;
  /* N3は第7〜28週の22週で配る。第29・30週は模試の弱点直しと直前確認にあてるので、
     新しい漢字・語彙・文型を置かない（2.6-z14）。 */
  split(n3.length, 22).forEach((n,w) => { kanjiPlan[w+7] = n3.slice(i, i+n); i += n; });
})();

/* ---- 語彙：A案（その週の漢字を使う語を同じ週に置く） ---- */
const isKanji = c => /[一-鿿]/.test(c);
const charsOf = w => [...(w.word||'')].filter(isKanji);
const vocabPlan = {};
(function(){
  /* 第1〜4週：N5語彙から週50語。第5〜12週：N4語彙662語を全部 */
  /* ---- N3語彙のえらび方 ----
     N3の語彙は2,078語あるが、全部を18週で配ると平日1日24語になり、
     漢字23字・文型9項目と合わせて続かない。そこで1,000語に絞る。
     絞り方は「読めるかどうか」を軸にした：
       ① この30週で習う漢字（N5+N4+N3の613字）だけでできている語に限る（1,171語）。
          習わない漢字を含む語は、読めないので覚えようがない。
       ② そのうち、介護・現場の印がついた語、分野名のついた語、基本語、カタカナ語は必ず残す。
       ③ 残りは、語をつくる漢字の頻度順位の平均が小さい順（＝よく使う字でできている順）に、
          1,000語になるまで取る。 */
  const N3W = (function(){
    const rank = {};                       /* 漢字 → 頻度順位。習う字だけ */
    kd.forEach(k => { if (['N5','N4','N3'].includes(k.level)) rank[k.character] = k.freq || 9999; });
    /* **読めない語も 入れる**（2026-12-08・z99・持ち主の ご判断「案2」）。
       もとは `charsOf(w).every(c => c in rank)` で **620字で 読める語だけ**に
       していた。そのため N3の 908語が 落ちていた ──
       皿・舌・従う・湿度・指導・児童・芝生 など、N3に ふつうに 出る語である。
       **読めない字は ふりがなで 読む。**画面は もともと ふりがなを 出す。 */
    const readable = vw.filter(w => w.level === 'N3');
    const keep = w => w.care || w.workplace ||
      (w.category && !['カタカナ語','基本語'].includes(w.category)) ||
      w.category === '基本語' || w.category === 'カタカナ語';
    const must = readable.filter(keep);
    const restN3 = readable.filter(w => !keep(w)).sort((a,b) => {
      const av = charsOf(a), bv = charsOf(b);
      /* 習わない字は 順位を 持たないので いちばん後ろ（9999）にする */
      const am = av.length ? av.reduce((s,c)=>s+(rank[c]||9999),0)/av.length : 0;
      const bm = bv.length ? bv.reduce((s,c)=>s+(rank[c]||9999),0)/bv.length : 0;
      return am - bm || a.word.localeCompare(b.word);
    });
    /* **読める語は 全部 入れる**（2026-12-06a・z92）。
       もとは `.slice(0, 1000)` で 1,000語で 切っていた。そのため
       **620字だけで 読めるのに 入らない語が 219語**あった
       ── 様々・更に・幸せ・賛成・時刻・種類・信頼・精神・息・命・
       恐ろしい・お互い・観光 など、N3に ふつうに 出る語である。
       切った理由は「1日24語では 続かない」だったが、
       **1,219語でも 平日1日15語**（週76語）で、24語の 半分ほど。
       **2026-12-08（z99）で 読めない908語も 入れた。**N3の語は 2,128語 全部に なる。 */
    const out = must.concat(restN3);
    console.log('N3語彙：読める語', readable.length, '→ 必ず残す', must.length,
                '＋ よく使う字の語', out.length - must.length, '＝', out.length, '語');
    return out;
  })();

  /* ---- 現場で 使う順に 並べる（2026-12-06c・持ち主の求め）----
     もとは データの 並び（あいうえお順）の まま 配って いた。そのため
     第1週に 覚える50語が「ああ・あそこ・あちら・あっち・あなた」だった。
     漢字は 頻度順なのに（日・一・国・会・人…）、語彙だけ 辞書の順だった。

     「現場で 使う」を どう 測るか。
     介護・記録・現場の **1,448語**が この施設の 言葉そのものである。
     そこで **その語の 漢字が、1,448語の中で どれだけ 使われているか**を 見る。
     食・部・体・薬・入・手・護・血・口 … のような字で できた語が 先に来る。
     漢字の数で 測るので、**語の切れ目を 当てる必要が ない**（確かめられる）。

     かな・カタカナ語（401語）は 漢字が 無いので この物差しに 乗らない。
     取り分で 先に取る 仕組みは そのままにして、**順番は 変えない**。 */
  const genba = {};
  vw.forEach(w => {
    if (['介護', '記録', '現場'].includes(w.level)) {
      charsOf(w).forEach(c => { genba[c] = (genba[c] || 0) + 1; });
    }
  });
  const gscore = w => {
    const cs = charsOf(w);
    if (!cs.length) return -1;                       /* かな語は 並べ替えない */
    return cs.reduce((s, c) => s + (genba[c] || 0), 0) / cs.length;
  };
  const byGenba = list => {
    const kana = list.filter(w => charsOf(w).length === 0);      /* 元の順のまま */
    const kan = list.filter(w => charsOf(w).length > 0)
      .sort((a, b) => gscore(b) - gscore(a) || a.word.localeCompare(b.word, 'ja'));
    return kan.concat(kana);
  };

  /* ---- 2026-12-08・SPEC 2.6-z99：持ち主の ご判断で「案2＋3」に した ----
     持ち主から「N3取得に十分な内容か 再度チェックしてください」。
     数えたら **語彙が 2,069語／3,484語（59%）**しか 入っていなかった。

     とくに **N5の 基本語が 504語 抜けていた**。
     痛い・お腹・薬・歩く・言う・会う・寝る・起きる・目・
     お風呂・階段・お弁当・椅子 …。**「痛い」が 無い**のは
     介護の 現場として 見過ごせない。

     原因は 2つ。
       ① **N5だけ 週50語×4週＝200語で 頭打ち**に していた。
          N4（650語）と N3（1,219語）は 全部 配っているのに、
          N5は 706語中 200語しか 配っていなかった。
       ② **「習う620字で 読めない語は 入れない」**という 決まりが、
          お風呂・階段・お弁当のような **必須語まで 落として**いた
          （呂・階・弁が 620字の 外）。かなで 覚えれば よい語である。

     持ち主の ご判断：**案2（1,412語すべて 足す）＋ 3（介護・記録・現場の
     1,448語も 週割りに 入れる）**。語彙は 2,069 → **4,932語**に なる。

     **N5を 第1〜6週に 広げた。**そのままだと 第1〜4週が 1日46語に なる。
     広げると 1日34／32／37語で ほぼ 平らに なる。
     漢字の 週は 動かしていない（N5字=1〜4週・N4字=5〜12週・N3字=13〜28週）。

     **現場の語（介護566＋記録757＋現場125）は 28週に 平らに 配る。**
     仕事では 第1週から 要るので、後ろに まとめない。 */
  const KAIGO = byGenba(vw.filter(w => ['介護','記録','現場'].includes(w.level)));
  const ALLW = Array.from({length:28}, (_,i) => i + 1);
  /* **N5・N4は 復習なので 第1〜6週に まとめる**（2026-12-08・z101）。
     N3は 第7〜28週の 22週。くわしい理由は 漢字の所に 書いた。 */
  const REVW = [1,2,3,4,5,6];
  const N3WK = Array.from({length:22}, (_,i) => i + 7);     /* 第7〜28週 */
  /* **介護・記録・現場の語は 第7週から**（2026-12-09・SPEC 2.6-z103）。
     持ち主から「**介護、記録、現場の語彙は、N5N4のおさらいが
     終わるまでは上げなくていいです**」。

     z99 では 第1〜28週に ならしていた（仕事では 第1週から 要ると考えて）。
     しかし 第1〜6週は **N5・N4を 思い出す**期である。そこへ 新しい
     介護の語を 重ねると、**おさらいが おさらいに ならない。**
     来日直後は 生活にも 慣れていない。

     第1〜6週 1日1時間40分 → **1時間14分**（軽くなる）
     第7〜28週 1日1時間38分 → **1時間45分**（7分 増える） */
  const pools = [
    { weeks:REVW, per:null, list: byGenba(vw.filter(w => ['N5','N4'].includes(w.level))) },
    { weeks:N3WK, per:null, list: byGenba(N3W) },
    { weeks:N3WK, per:null, list: KAIGO }
  ];
  pools.forEach(pool => {
    const used = new Set();
    const rest = pool.list.slice();
    const counts = pool.per ? pool.weeks.map(() => pool.per)
                            : split(pool.list.length, pool.weeks.length);
    /* かな・カタカナだけの語は、どの週の漢字とも結びつかない。
       「①②で足りない分を埋める」形にすると、足りなくなった週に
       まとめて落ちてしまい、その週がかなだらけになる。
       そこで、あらかじめ毎週の取り分を決めて、先に取っておく。 */
    /* 取り分は、その期に実際に取る語数に合わせて決める。
       プール全体の数で決めると、一部しか取らない期（N5の200語など）で
       かな語ばかりになってしまう。 */
    const kanaAll = pool.list.filter(it => charsOf(it).length === 0).length;
    const takeTotal = counts.reduce((a,b) => a+b, 0);
    const kanaQuota = Math.round(kanaAll * takeTotal / pool.list.length);
    const kanaPer = split(kanaQuota, pool.weeks.length);
    pool.weeks.forEach((w, wi) => {
      const want = counts[wi];
      const learned = new Set();       /* その週までに習う漢字 */
      for (let x = 1; x <= w; x++) (kanjiPlan[x]||[]).forEach(k => learned.add(k.character));
      const thisWeek = new Set((kanjiPlan[w]||[]).map(k => k.character));
      const pick = [];
      const take = (test, limit) => {
        const cap = limit === undefined ? want : Math.min(want, pick.length + limit);
        for (let j = 0; j < rest.length && pick.length < cap; j++) {
          const it = rest[j];
          if (used.has(it.word)) continue;
          if (!test(it)) continue;
          pick.push(it); used.add(it.word); rest.splice(j,1); j--;
        }
      };
      /* ⓪ かな語の取り分を先に　① その週の漢字を使う語
         ② そこまでに習った漢字だけで書ける語　③ 残り */
      take(it => charsOf(it).length === 0, kanaPer[wi]);
      take(it => charsOf(it).some(c => thisWeek.has(c)));
      take(it => { const c = charsOf(it); return c.length && c.every(x => learned.has(x)); });
      take(() => true);
      /* **週の中も 現場で使う順に 並べる**（2026-12-06c）。
         ⓪で かな語の 取り分を 先に 取るので、並べ直さないと
         その週の 先頭が「ああ・あそこ・あちら」のまま になる。
         持ち主が 気にされたのは まさに そこだった。
         かな語（得点 −1）は 後ろに まとまる。 */
      pick.sort((a, b) => gscore(b) - gscore(a) || a.word.localeCompare(b.word, 'ja'));
      /* **足し合わせる**（2026-12-08・z99）。
         もとは `vocabPlan[w] = pick` で **上書き**していた。
         プールが 3つの ときは 週が 重ならなかったので 気づかなかったが、
         現場の語を 第1〜28週に 配る 4つ目を 足したとたん、
         **N5・N4・N3が 全部 消えて 現場の1,448語だけ**に なった。 */
      vocabPlan[w] = (vocabPlan[w] || []).concat(pick);
    });
  });
})();

/* ---- 文型 ---- */
const gramPlan = {};
(function(){
  /* N4文型は 復習なので 第1〜6週に。N3は 第7〜28週（2026-12-08・z101）。 */
  let i = 0;
  split(gN4.length, 6).forEach((n,w) => { gramPlan[w+1] = gN4.slice(i, i+n); i += n; });
  i = 0;
  split(gN3.length, 22).forEach((n,w) => { gramPlan[w+7] = gN3.slice(i, i+n); i += n; });
})();

/* ---- 読解・聴解（2026-12-08・SPEC 2.6-z102・持ち主の求め）----
   持ち主から「**読解と聴解もですね、N3になったら、週に割り当ててやりましょう**」。

   それまで **週ごとの割り当てが 無かった。**週テストには 読解4問・聴解4問が
   出るのに、**その準備を いつ やるかが 範囲表に 書かれていなかった。**

   手もとの数
     読解  N5 10本 ／ N4 18本 ／ N3 17本（N2 35本は N2コース用）
     聴解  N3 48問 ／ N2 95問。**N4・N5の 聴解データは 無い。**

   配り方
     第1〜6週（復習）  読解 N5＋N4 28本 → 週4〜5本
                       聴解 N3を「ゆっくり」で 週3問（1周目・18問）
     第7〜28週（N3）   読解 N3 17本 → 週1本（第7〜23週）
                       第24〜28週は **二周目**（本数が 足りないため。
                       時間を計って 読み直す）
                       聴解 N3 48問を 22週に → 週2〜3問（2周目・「ふつう」）

   **本数が 足りないことを 隠さない。**二周目と 紙に 書く。 */
const dokkaiPlan = {}, chouPlan = {};
(function(){
  const rd = lv => { try {
    return (JSON.parse(fs.readFileSync(R+'dokkai/reading-'+lv+'.json','utf8')).passages||[])
      .map(x => ({ id: x.id || x.title, title: x.title || x.id, level: lv.toUpperCase(),
                   q: (x.questions||[]).length }));
  } catch(e){ return []; } };
  const rev = rd('n5').concat(rd('n4'));           /* 第1〜6週 */
  const n3  = rd('n3');                            /* 第7〜28週 */
  let i = 0;
  split(rev.length, 6).forEach((n,w) => { dokkaiPlan[w+1] = rev.slice(i, i+n); i += n; });
  /* 第7〜28週は 22週。N3は 17本しか 無いので、足りない分は 二周目。 */
  for (let w = 7; w <= 28; w++) {
    const k = w - 7;
    const p = n3[k % n3.length];
    dokkaiPlan[w] = p ? [Object.assign({}, p, { again: k >= n3.length })] : [];
  }
  /* 聴解：N3の 48問 */
  const s = fs.readFileSync(R+'choukai/index.html','utf8');
  const a = s.indexOf('const DATA = [');
  const parts = JSON.parse(s.slice(a+'const DATA = '.length, s.indexOf('\n];', a)+2));
  const pool = [];
  parts.filter(x => x.level === 'N3').forEach(x =>
    (x.items||[]).forEach((it,j) => pool.push({ part: x.title, no: j+1 })));
  i = 0;
  split(Math.min(18, pool.length), 6).forEach((n,w) => {   /* 第1〜6週：週3問 */
    chouPlan[w+1] = pool.slice(i, i+n); i += n; });
  i = 0;
  split(pool.length, 22).forEach((n,w) => {                 /* 第7〜28週：2周目 */
    chouPlan[w+7] = pool.slice(i, i+n).map(x => Object.assign({}, x, { again: true }));
    i += n; });
  console.log('読解', Object.values(dokkaiPlan).reduce((s,x)=>s+x.length,0), '本ぶん ／ 聴解',
              Object.values(chouPlan).reduce((s,x)=>s+x.length,0), '問ぶん を 週に 置いた');
})();

/* ---- 点検 ---- */
let kt=0, vt=0, gt=0, bad=[];
const seenK=new Set(), seenV=new Set(), seenG=new Set();
for (let w=1; w<=30; w++){
  (kanjiPlan[w]||[]).forEach(k => { kt++; if(seenK.has(k.character)) bad.push('漢字重複 '+k.character); seenK.add(k.character); });
  (vocabPlan[w]||[]).forEach(v => { vt++; if(seenV.has(v.word)) bad.push('語彙重複 '+v.word); seenV.add(v.word); });
  (gramPlan[w]||[]).forEach(g => { gt++; if(seenG.has(g.id)) bad.push('文型重複 '+g.id); seenG.add(g.id); });
}
console.log('漢字', kt, '字 ／ 語彙', vt, '語 ／ 文型', gt, '項目');
console.log('重複など:', bad.length ? bad.slice(0,5) : 'なし');
console.log('---- 週ごとの数 ----');
for (let w=1; w<=30; w++){
  const k=(kanjiPlan[w]||[]).length, v=(vocabPlan[w]||[]).length, g=(gramPlan[w]||[]).length;
  if(w<=13 || w===20 || w>=28) console.log(' 第'+String(w).padStart(2)+'週  漢字'+String(k).padStart(3)+'  語彙'+String(v).padStart(3)+'  文型'+String(g).padStart(3));
}
/* 連動がどれくらい効いたか */
let hit=0, tot=0;
for (let w=5; w<=12; w++){
  const thisWeek = new Set((kanjiPlan[w]||[]).map(k=>k.character));
  (vocabPlan[w]||[]).forEach(v => { tot++; if(charsOf(v).some(c=>thisWeek.has(c))) hit++; });
}
console.log('第5〜12週：その週の漢字を使う語が', hit, '/', tot, '語（'+Math.round(hit/tot*100)+'%）');
let h2=0, t2=0;
for (let w=13; w<=28; w++){
  const thisWeek = new Set((kanjiPlan[w]||[]).map(k=>k.character));
  (vocabPlan[w]||[]).forEach(v => { t2++; if(charsOf(v).some(c=>thisWeek.has(c))) h2++; });
}
console.log('第13〜28週：その週の漢字を使う語が', h2, '/', t2, '語（'+Math.round(h2/t2*100)+'%）');
fs.writeFileSync('/tmp/hani/plan.json', JSON.stringify({kanjiPlan, vocabPlan, gramPlan, dokkaiPlan, chouPlan}));
