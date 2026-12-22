const fs = require('fs');

/* **出口で 止める。**テンプレートの 書き損じ（ふつうの引用符の中に
   `${…}` と 書く）は、**紙を 刷るまで 分からない**。
   2026-12-22、`gen.js` を 2コース対応に したとき lead の 中身が
   `'${CF.lead}'` に なり、**紙の1ページ目に そのまま 刷られた**
   （持ち主が 見つけた・SPEC 2.6-z122）。
   道具の 書き方を 外から 見るのは むずかしい（文字列と テンプレートを
   見分けられない）ので、**出したものを 見る**。 */
function noTemplateLeak(html, where) {
  const m = html.match(/\$\{[^}]{0,60}\}/);
  if (m) {
    console.error('!! ' + where + ' に ${…} が そのまま 残っています: ' + m[0]);
    console.error('   ふつうの引用符の中に ${…} を 書いていないか 見てください。');
    process.exit(1);
  }
}
const { hyakuMin } = require('../hyaku-min.js');
const P = JSON.parse(fs.readFileSync('/tmp/hani/plan.json','utf8'));
const W1 = new Date(2026,11,7);
const mon = w => new Date(W1.getTime() + (w-1)*7*86400000);
const sun = w => new Date(mon(w).getTime() + 6*86400000);
const md = d => (d.getMonth()+1)+'/'+d.getDate();
const esc = s => String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const { withRuby, withRubyKakko } = require(__dirname + '/../hani/ruby.js');
/* 学習者が読むところは、N4を超える漢字にふりがなを付ける */
const R = s => withRuby(esc(s));
/* 読解の題のように `漢字《よみ》` が 入っているもの。**R() では だめ**
   （《》が そのまま 紙に 出る。41か所 出ていた・SPEC 2.6-z116） */
const RK = s => withRubyKakko(s, esc);
/* **1日あたりの数は 手で 書かない。**ここは 手書きで、文型を 275→366項目に
   増やしたとき「1日2項目」のまま 古くなっていた（2026-12-06a・z92）。
   この道具の 冒頭に「手で書くと直し忘れて古くなる」と 自分で 書いてあるのに、
   その すぐ下で 手で 書いていた。 */
const per = (n, tan) => R('（平日1日' + Math.round(n / 5) + tan + '）');
/* 週の 名前（2026-12-08・z101 で 区切りが 変わった）。
   N5・N4は 第1〜6週の 復習、N3は 第7〜28週。 */
/* **100日コースは 14週しか ない**（2026-12-12・SPEC 2.6-z105）。
   z101 で 区切りを 16→10 に したとき、第11〜30週を 100日コースに してしまい、
   紙に **100日コース 第15〜20週**と 印刷されていた。n3.html の WEEKS は
   **第1〜14週まで**で、第15週から先は **存在しない**。
   100日コースの 起点を 第17週に 戻す（17〜30週＝ちょうど14週）。
   第7〜16週は「N3へ切りかえる」。N3の 中身は 第7週から 始まったままで 変わらない。 */
const PHASE = w => w<=6 ? 'N5・N4の復習' : w<=16 ? 'N3へ切りかえる' : '100日コース 第'+(w-16)+'週';

/* ここから下の数は、必ず数えて出す。手で書くと直し忘れて古くなる（実際に
   「467語（47%）」のまま古くなっていた）。 */
const kd_ = JSON.parse(fs.readFileSync(__dirname+'/../../kanji-data.json','utf8')).kanji;
const vw_ = JSON.parse(fs.readFileSync(__dirname+'/../../vocab-data.json','utf8')).words;
const isK_ = c => /[一-鿿]/.test(c);
const chars_ = w => [...(w.word||'')].filter(isK_);
const N3ALL = vw_.filter(w => w.level==='N3').length;
const LEARNED = new Set(kd_.filter(k=>['N5','N4','N3'].includes(k.level)).map(k=>k.character));
const READABLE = vw_.filter(w => w.level==='N3' && chars_(w).every(c=>LEARNED.has(c))).length;
function linkRate(a, b){
  let hit=0, tot=0;
  for (let w=a; w<=b; w++){
    const tw = new Set((P.kanjiPlan[w]||[]).map(k=>k.character));
    (P.vocabPlan[w]||[]).forEach(v => { tot++; if (chars_(v).some(c=>tw.has(c))) hit++; });
  }
  return { hit, tot, pc: Math.round(hit/tot*100) };
}
const L_N4 = linkRate(5,12), L_N3 = linkRate(13,28);
const sum_ = (box, a, b) => { let n=0; for (let w=a; w<=b; w++) n += (box[w]||[]).length; return n; };
const N3K = sum_(P.kanjiPlan,13,28), N3V = sum_(P.vocabPlan,13,28), N3G = sum_(P.gramPlan,13,28);
const N3TAKE = L_N3.tot;
const cm = n => n.toLocaleString('en-US');
/* 配った語の 数は **数える**（2026-12-16・z113）。
   「合計4,932語」と 直に 書いてあり、薬の名前を 42語 省いたら 紙だけ 残った。
   表の 合計は 数えていたのに、説明の 文だけ 手書きだった。 */
const VALL = Object.values(P.vocabPlan).flat();
const V_N3MADE = VALL.filter(w => ['N5', 'N4', 'N3'].includes(w.level)).length;
const V_GENBA = VALL.filter(w => ['介護', '記録', '現場'].includes(w.level)).length;
const V_TOTAL = VALL.length;

const css = `
body{margin:0;font-family:"IPAPGothic","IPAGothic","WenQuanYi Zen Hei",sans-serif;color:#1b2733;font-size:9.5pt;line-height:1.6}
.pg{page-break-before:always}.pg:first-child{page-break-before:auto}
h1{font-size:18pt;color:#9a3412;border-bottom:3px solid #9a3412;padding-bottom:5px;margin:0 0 4mm}
h2{font-size:13pt;color:#9a3412;margin:0 0 3mm;padding:2mm 0 2mm 3mm;border-left:5px solid #c2410c;background:#fff7ed}
h2 span{font-size:9.5pt;font-weight:400;color:#6b7784;margin-left:3mm}
h3{font-size:10pt;color:#0e7a52;margin:4mm 0 1.5mm;border-bottom:1px solid #cfe6dc;padding-bottom:1mm}
h3 b{color:#1b2733}
p{margin:2mm 0}
.lead{font-size:9pt;color:#55606c}
.kanji{display:flex;flex-wrap:wrap;gap:1.5mm}
.kanji div{border:1px solid #d8c3b4;border-radius:3px;width:16mm;text-align:center;padding:1mm 0}
.kanji .c{font-size:15pt;font-weight:bold;line-height:1.2}
.kanji .r{font-size:6.5pt;color:#6b7784;line-height:1.25;word-break:break-all}
.cols{column-count:3;column-gap:5mm;font-size:8.5pt}
.cols div{break-inside:avoid;padding:.3mm 0}
.cols .r{color:#6b7784}
ruby{ruby-align:center}
rt{font-size:5.6pt;color:#8a5a12;font-weight:400;letter-spacing:0}
h2 rt{font-size:6.5pt}
h3 rt{font-size:5.6pt}
.g div{break-inside:avoid;font-size:9pt;padding:.4mm 0}
.g{column-count:2;column-gap:5mm}
table{border-collapse:collapse;width:100%;margin:2mm 0;font-size:9pt}
th,td{border:1px solid #d8c3b4;padding:1.4mm 2mm;text-align:left}
th{background:#fdf0e6}
.box{border:2px solid #c2410c;background:#fff7ed;border-radius:5px;padding:3mm 4mm;margin:3mm 0}
.box b{color:#9a3412}
.tip{border-left:4px solid #0e7a52;background:#f2fbf7;padding:2.5mm 4mm;margin:3mm 0;font-size:9pt}
tr{page-break-inside:avoid}
`;

const kanjiHtml = list => '<div class="kanji">' + list.map(k =>
  `<div><div class="c">${esc(k.character)}</div><div class="r">${esc((k.on||[]).slice(0,1).join(''))}<br>${esc((k.kun||[]).slice(0,1).join(''))}</div></div>`).join('') + '</div>';
/* 読みが語と同じ（カタカナ語など）ときは、読みを出さない */
const vocabHtml = list => '<div class="cols">' + list.map(v => {
  const same = String(v.reading || '') === String(v.word || '');
  return `<div>${esc(v.word)}${same ? '' : '<span class="r">　' + esc(v.reading) + '</span>'}</div>`;
}).join('') + '</div>';
const gramHtml = list => '<div class="g">' + list.map(g =>
  `<div>${esc(g.pattern)}<span class="r" style="color:#6b7784">　${R(g.category)}</span></div>`).join('') + '</div>';

let pages = [];

/* 表紙 */
let overview = '<table><thead><tr><th>週</th><th>日にち</th><th>期</th><th>漢字</th><th>語彙</th><th>文型</th></tr></thead><tbody>';
let tk=0, tv=0, tg=0;
for (let w=1; w<=30; w++){
  const k=(P.kanjiPlan[w]||[]).length, v=(P.vocabPlan[w]||[]).length, g=(P.gramPlan[w]||[]).length;
  tk+=k; tv+=v; tg+=g;
  overview += `<tr><td>${w}</td><td>${md(mon(w))}〜${md(sun(w))}</td><td>${PHASE(w)}</td>`
    + `<td>${k||'―'}</td><td>${v||'―'}</td><td>${g||'―'}</td></tr>`;
}
overview += `<tr><th>合計</th><th></th><th></th><th>${tk}字</th><th>${tv}語</th><th>${tg}項目</th></tr></tbody></table>`;

/* ---- 1日に かかる時間の 見積もり（2026-12-08・SPEC 2.6-z100）----
   持ち主から「1日15分となっていますが、15分の量ですか？」。
   **15分は 計算した数では なかった。**第1〜4週の 見出しに
   `1日15分`、第5週以降に `1日30分` と **そのまま 書いてあった**だけで、
   中身が 変わっても 動かなかった。z99 で 語彙を 2,069→4,932語に したので、
   いよいよ 合わなくなった。

   そこで **数えて 出す**ことにした。率は この文書が もともと 持っていた
   「N3語彙を 全部 配ると 平日1日27語に なり、漢字5字・文型2項目と
   合わせて **1日1時間半をこえる**」という 見積もりに 合わせてある。

     27語×2.5分 ＋ 5字×3分 ＋ 2項目×5分 ＝ 92.5分 ≒ 1時間半

   **この率が 実際と 合っているかは、やってみないと 分からない。**
   実習生の 進み方を 見て、ここを 変えれば 表の 時間は 全部 ついてくる。 */
/* **復習（N5・N4）と 新規（N3・介護）で 率を 分ける**（2026-12-08・z101）。
   持ち主から「N4,N5相当分を、もっとタイトにしてはどうですか？復習とかんがえれば」。
   実習生は 入国時に N4相当を 持っている。N5・N4は **思い出す**作業なので、
   新しく 覚える N3・介護と 同じ率で 数えていたのが おかしかった。 */
const MIN = {
  rev: { w: 1.0, k: 1.5, g: 2.5 },   /* 復習：N5・N4 */
  nw : { w: 2.5, k: 3.0, g: 5.0 },   /* 新規：N3・介護・記録・現場 */
  dkRev: 5,                          /* 読解 1本（N5・N4） */
  dkNew: 8,                          /* 読解 1本（N3・時間を計る） */
  ch: 3                              /* 聴解 1問 */
};
const isRev = lv => lv === 'N5' || lv === 'N4';
/** その週の 1日あたりの 分（平日5日で 割る） */
function minutesOf(w){
  let m = 0;
  (P.vocabPlan[w]||[]).forEach(x => { m += (isRev(x.level) ? MIN.rev : MIN.nw).w; });
  (P.kanjiPlan[w]||[]).forEach(x => { m += (isRev(x.level) ? MIN.rev : MIN.nw).k; });
  (P.gramPlan[w] ||[]).forEach(x => { m += (isRev(x.level) ? MIN.rev : MIN.nw).g; });
  /* **読解・聴解も 入れる**（2026-12-08・z102）。
     読解は N5・N4が 1本5分、N3は 時間を計るので 1本8分。
     聴解は 1問3分（聞く＋答え合わせ）。 */
  (P.dokkaiPlan[w]||[]).forEach(x => { m += isRev(x.level) ? MIN.dkRev : MIN.dkNew; });
  m += (P.chouPlan[w]||[]).length * MIN.ch;
  /* **100日コースも 足す**（2026-12-16・z112）。
     第17週からは 100日コースの 日課が 乗る。これまで 1分も 入れずに
     「勉強会40分＝100日コース」と 書いて いたので、
     **100日コースの ぶんが まるごと 消えて**いた。 */
  return Math.round(m / 5) + hyakuMin(w);
}

/* 読解・聴解の 欄（2026-12-08・z102）。**無い週は 何も 出さない。** */
function dcHtml(w){
  const d = P.dokkaiPlan[w] || [], c = P.chouPlan[w] || [];
  /* 第17週からは **100日コースの 日課**も 毎日 ある（2026-12-16・z112）。
     見出しの 時間（1日2時間台）には もう 入れてあるのに、紙の 中身は
     漢字・語彙・文型しか 並んでいなかった。**何に 使う 時間か**を 書く。 */
  const hy = hyakuMin(w);
  let s = '';
  if (hy) {
    const n = w - 16;
    s += `<h3>${R('100日コース')}　<b>${R('第' + n + '週')}</b>　` +
         `${R('1日 約' + hy + '分')}</h3>` +
         '<div class="ws"><span class="w">' +
         (n >= 13
           ? '<b>' + R('N3模試（140分）') + '</b>　' + R('本番と同じ時間で 通して 解く')
           : '<b>' + R('月〜日を 順番に') + '</b>　'
             + R('上の 漢字・語彙・文型とは') + ' <b>' + R('別') + '</b>' + R('です')) +
         '</span></div>';
  }
  if (!d.length && !c.length) return s;
  if (d.length) {
    const ag = d.some(x => x.again);
    s += `<h3>${R('読解')}　<b>${d.length}本</b>` +
         (ag ? R('　（二周目・時間を計る）') : '') + '</h3>' +
         '<div class="ws">' + d.map(x =>
           `<span class="w"><b>${RK(x.title)}</b>　${R('設問')}${x.q}${R('問')}` +
           (x.again ? R('（二周目）') : '') + '</span>').join('') + '</div>';
  }
  if (c.length) {
    const ag = c.some(x => x.again);
    const by = {};
    c.forEach(x => { (by[x.part] = by[x.part] || []).push(x.no); });
    s += `<h3>${R('聴解')}　<b>${c.length}問</b>` +
         R(ag ? '　（二周目・「ふつう」の速さで 1回だけ聞く）'
              : '　（1周目・「ゆっくり」。答えが 合わなくてよい）') + '</h3>' +
         '<div class="ws">' + Object.keys(by).map(k =>
           `<span class="w"><b>${R(k)}</b>　${R('問')}${by[k].join('・')}</span>`).join('') + '</div>';
  }
  return s;
}
/** 「1日1時間45分」のように 読める形に する */
function hhmm(m){
  if (m < 60) return '1日' + m + '分';
  const h = Math.floor(m/60), r = m % 60;
  return '1日' + h + '時間' + (r ? r + '分' : '');
}

pages.push(`<div class="pg">
<h1>週ごとの学習範囲表</h1>
<p class="lead"><b>この1ページ目は職員用です。</b>2ページ目からが実習生の見るところで、
N4を超える漢字にはふりがなを付けてあります。<br>
新人職員 日本語研修プログラム（2026年12月7日〜2027年7月4日・全30週）の付表。
この表が「今週どこまでやるか」の決まりです。月次確認テストは、ここに書いてある範囲からだけ出します。</p>

<div class="box"><b>順番の決め方</b><br>
<b>漢字</b>＝使う回数の多い字から。アプリの一覧も同じ順に並びます（レベル順→頻度順）。<br>
<b>語彙</b>＝<b>その週に習う漢字を使う語を、同じ週に置きました。</b>
「事・場・動・通」を習う週に「用事・場所・運動・通る」が来ます。覚える手がかりが1つで済みます。<br>
<b>文型</b>＝意味のまとまり順（条件→推量→伝聞→授受…）。アプリの並びと同じです。</div>

<div class="tip"><b>語彙について、正直なところ</b><br>
N4語彙662語のうち、<b>その週の漢字と結びつけられたのは147語</b>です。
既に習った漢字だけで読める語39語、かな・カタカナだけの語125語を足して、<b>311語（47%）</b>は既習漢字だけで読めます。<br>
残り<b>351語はN3以上の漢字を含む</b>ので、<b>ふりがなを見ながら覚える</b>ことになります。
これはN4語彙の性質上どうにもなりません（「郵便局」の「郵」はN3漢字）。
アプリはふりがなを出すので、読めなくても進められます。</div>

<div class="tip"><b>語彙を全部入れました（2026年12月8日）</b><br>
持ち主から「N3取得に十分な内容か」と問われて数えたところ、
<b>N3までに要る${cm(3484)}語のうち${cm(2069)}語（59%）しか入っていませんでした</b>。
とくに<b>N5の基本語が504語</b>抜けていました ──
痛い・お腹・薬・歩く・言う・会う・寝る・起きる・目・お風呂・階段・お弁当。<br>
<b>「痛い」が入っていないのは、介護の現場として見過ごせません。</b><br>
原因は2つ。①<b>N5だけ「週50語×4週＝200語」で頭打ち</b>にしていました
（N4・N3は全部配っていたのに、N5は706語中200語）。
②<b>「習う${LEARNED.size}字で読めない語は入れない」</b>という決まりが、
お風呂・階段・お弁当のような必須語まで落としていました。かなで覚えればよい語です。<br>
いまは<b>N3までの${cm(V_N3MADE)}語と、介護・記録・現場の${cm(V_GENBA)}語が全部</b>入っています
（合計${cm(V_TOTAL)}語）。<b>N5を第1〜6週に広げました</b> ──
そのままだと第1〜4週が1日46語になるためです。漢字の週は動かしていません。</div>

<div class="tip"><b>N5・N4は「復習」として第1〜6週にまとめました（2026年12月8日）</b><br>
実習生は<b>入国時にN4相当</b>を持っています。N5・N4は<b>新しく覚えるのではなく、思い出す</b>作業です。
それまでは新しく覚えるのと同じ速さで数えていたので、おかしくなっていました。<br>
復習として詰め直すと、<b>山が平らになります</b>。<br>
　　前（N5・N4に12週）　復習期 1日1時間00分 ／ N3期 <b>1日2時間02分</b><br>
　　いま（N5・N4に6週）　復習期 1日1時間34分 ／ N3期 <b>1日1時間36分</b><br>
<b>N3に16週→22週とれるようになりました。</b>N3が本番です。</div>

<div class="tip"><b>かかる時間について、正直なところ</b><br>
<b>この表の「1日○分」は、下の見積もりで計算しています。手で書いた数ではありません。</b><br>
　　<b>復習（N5・N4）</b>　語1つ${MIN.rev.w}分・漢字1字${MIN.rev.k}分・文型1項目${MIN.rev.g}分<br>
　　<b>新しく覚える（N3・介護・記録・現場）</b>　語1つ${MIN.nw.w}分・漢字1字${MIN.nw.k}分・文型1項目${MIN.nw.g}分<br>
意味を見て、例文を1回読んで、その日のうちに1度思い出す ── それくらいの見積もりです。<br>
<b>この見積もりが実際と合っているかは、やってみないと分かりません。</b>
実習生の進み方を見て、速い・遅いがあれば言ってください。
<code>tools/hani/gen.js</code> の <code>MIN</code> を変えれば、この表の時間は全部ついてきます。<br>
　　<b>読解</b>　N5・N4は1本${MIN.dkRev}分／N3は時間を計るので1本${MIN.dkNew}分<br>
　　<b>聴解</b>　1問${MIN.ch}分（聞く＋答え合わせ）<br>
<b>入っていないもの</b>── 前の週の復習、週テスト（22問・約29分）。
<b>実際はこれより長くなります。</b><br>
<b>2026年12月7日までは「1日15分」と書いてありましたが、これは計算した数ではなく、
ずっと同じ文字が入っていただけでした</b>（前の中身でも、本当は1日41分でした）。</div>

<div class="tip"><b>介護の言葉は第7週からです（2026年12月9日）</b><br>
持ち主から「<b>介護、記録、現場の語彙は、N5N4のおさらいが終わるまでは上げなくていいです</b>」。<br>
12月8日の時点では、介護・記録・現場の1,448語を<b>第1〜28週に ならして</b>いました
（仕事では第1週から要ると考えたためです）。
しかし<b>第1〜6週はN5・N4を思い出す期</b>です。そこへ新しい介護の言葉を重ねると、
<b>おさらいがおさらいになりません</b>。来日直後は生活にも慣れていません。<br>
　　第1〜6週　1日1時間40分 → <b>1時間14分</b>（軽くなりました）<br>
　　第7〜28週　1日1時間38分 → <b>1時間46分</b>（7分ふえました）<br>
<b>介護の言葉1,448語は、第7〜28週に全部入っています。</b></div>

<div class="tip"><b>読解・聴解も週に割り当てました（2026年12月8日）</b><br>
持ち主から「<b>読解と聴解もですね、N3になったら、週に割り当ててやりましょう</b>」。
それまで<b>週ごとの割り当てが無く</b>、週テストには読解4問・聴解4問が出るのに、
<b>その準備をいつやるかが書かれていませんでした</b>。<br>
　　<b>第1〜6週</b>　読解 N5・N4の28本を週4〜5本／聴解 N3を「ゆっくり」で週3問（1周目）<br>
　　<b>第7〜28週</b>　読解 N3の17本を週1本／聴解 N3の48問を週2〜3問（2周目・「ふつう」）<br>
<b>本数が足りないことは隠しません。</b>読解N3は17本しかないので、
<b>第24〜28週は二周目</b>です。紙にも「（二周目）」と書いてあります。
二度目は<b>時間を計って</b>読みます。<br>
聴解は<b>N4・N5のデータがありません</b>。第1〜6週もN3の音を「ゆっくり」で聞きます。</div>

<h2>全体の数<span>この表に載っている分</span></h2>
${overview}
</div>`);

/* 第1〜4週：N5 */
for (let w=1; w<=4; w++){
  pages.push(`<div class="pg">
  <h2>${R('第'+w+'週　'+PHASE(w))}<span>${md(mon(w))}（月）〜${md(sun(w))}（日）　${hhmm(minutesOf(w))}</span></h2>
  <h3>漢字　<b>${(P.kanjiPlan[w]||[]).length}字</b>${per((P.kanjiPlan[w]||[]).length,'字')}</h3>
  ${kanjiHtml(P.kanjiPlan[w]||[])}
  <h3>${R('語彙')}　<b>${(P.vocabPlan[w]||[]).length}語</b>${per((P.vocabPlan[w]||[]).length,'語')}</h3>
  ${vocabHtml(P.vocabPlan[w]||[])}
  ${dcHtml(w)}
  </div>`);
}
/* 第5〜12週：N4 */
for (let w=5; w<=12; w++){
  pages.push(`<div class="pg">
  <h2>${R('第'+w+'週　'+PHASE(w))}<span>${md(mon(w))}（月）〜${md(sun(w))}（日）　${hhmm(minutesOf(w))}</span></h2>
  <h3>漢字　<b>${(P.kanjiPlan[w]||[]).length}字</b>${per((P.kanjiPlan[w]||[]).length,'字')}</h3>
  ${kanjiHtml(P.kanjiPlan[w]||[])}
  <h3>${R('文型')}　<b>${(P.gramPlan[w]||[]).length}${R('項目')}</b>${per((P.gramPlan[w]||[]).length,'項目')}</h3>
  ${gramHtml(P.gramPlan[w]||[])}
  <h3>${R('語彙')}　<b>${(P.vocabPlan[w]||[]).length}語</b>${per((P.vocabPlan[w]||[]).length,'語')}</h3>
  ${vocabHtml(P.vocabPlan[w]||[])}
  ${dcHtml(w)}
  </div>`);
}
/* 第24・28週は模試、第29・30週は新しいことをしない週。画面（新人コース）と そろえる */
const WNOTE = {
  24:'<div class="box"><b>この週に N3模試 第1回（本番と同じ140分）</b><br>'
   + '文字・語彙30分 → 文法・読解70分 → 聴解40分。区分をまたいで戻れないので、'
   + '<b>公休など続けて140分とれる日</b>に受けます。区分ごとの点を出し、'
   + '<b>19点未満の区分を記録して</b>第25〜27週で埋めます。</div>',
  28:'<div class="box"><b>この週に N3模試 第2回（140分）</b><br>'
   + '第1回と同じ形です。第1回と並べて、区分ごとの伸びを見ます。</div>',
  29:'<div class="box"><b>第29週　弱い区分だけ</b><br>'
   + '<b>模試 第2回で19点に届かなかった区分だけ</b>をやります（1日40分＋まちがえ直し20分）。'
   + '土曜は、その区分だけを本番の時間で通します。<br>'
   + '<b>新しい漢字・語彙・文型は、第28週で終わっています。</b>'
   + '職員は、新しい教材を出さないでください。</div>',
  30:'<div class="box"><b>第30週　直前の確認だけ</b><br>'
   + '月〜木は、一度見た問題を思い出すだけ（30分）。'
   + '持ち物（受験票・写真つきの身分証・えんぴつHB・消しゴム・時計）と、'
   + '会場までの行き方と時間を確かめます。<br>'
   + '<b>前の日（7月3日・土）は勉強させません。</b>ねむいと聴解が聞こえません。</div>'
};
/* 第13〜28週：N3（1週で1ページ。語彙が入ったので2週まとめると入らない）
   第29・30週は 新しい分を置かない（模試の弱点直しと直前確認）ので、表を出さない。 */
for (let w=13; w<=28; w++){
  pages.push(`<div class="pg">
  <h2>${R('第'+w+'週　'+PHASE(w))}<span>${md(mon(w))}（月）〜${md(sun(w))}（日）　${R(hhmm(minutesOf(w)))}</span></h2>
  ${WNOTE[w] || ''}
  <h3>漢字　<b>${(P.kanjiPlan[w]||[]).length}字</b>${per((P.kanjiPlan[w]||[]).length,'字')}</h3>
  ${kanjiHtml(P.kanjiPlan[w]||[])}
  <h3>${R('語彙')}　<b>${(P.vocabPlan[w]||[]).length}語</b>${per((P.vocabPlan[w]||[]).length,'語')}</h3>
  ${vocabHtml(P.vocabPlan[w]||[])}
  <h3>${R('文型')}　<b>${(P.gramPlan[w]||[]).length}${R('項目')}</b>${per((P.gramPlan[w]||[]).length,'項目')}</h3>
  ${gramHtml(P.gramPlan[w]||[])}
  ${dcHtml(w)}
  </div>`);
}
/* 第29・30週：新しい分は無い。やることだけを1ページに書く */
pages.push(`<div class="pg">
<h2>${R('第29週・第30週　直前の2週')}<span>${md(mon(29))}（月）〜${md(sun(30))}（日）</span></h2>
<p class="lead"><b>この2週は、新しいことをしません。</b>
新しい漢字・語彙・文型は<b>第28週で終わり</b>です（第13〜28週で漢字${N3K}字・語彙${cm(N3V)}語・文型${N3G}項目を配りました）。
直前に新しいことを覚えようとすると、覚えかけのものが全部あいまいになります。</p>
${WNOTE[29]}
${WNOTE[30]}
<div class="tip"><b>職員の方へ</b><br>
第29週にやることは、<b>第28週の模試 第2回の結果で決まります。</b>
区分ごとに60点に直して、<b>19点未満の区分だけ</b>を出してください。
N3は合計90点以上でも、1区分でも19点未満だと不合格です。<br>
第28週までに範囲が終わっていない場合は、<b>終わっていない分を追いかけるのではなく、
一度やった分の見直しを選んでください。</b>半分覚えた語を増やすより、覚えた語を確実にするほうが点になります。</div>
</div>`);

const OUT_HTML = `<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>週ごとの学習範囲表</title>
  <style>${css}</style></head><body>${pages.join('')}</body></html>`;
noTemplateLeak(OUT_HTML, '/tmp/hani/hani.html');
fs.writeFileSync('/tmp/hani/hani.html', OUT_HTML);
console.log('HTML 出力　ページ数の目安', pages.length);
