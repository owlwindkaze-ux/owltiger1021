#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""**使い方の案内**（A4 1枚・実習生に渡す紙）を データから 作る（SPEC 2.6-z105）。

    python3 tools/annai.py --html /tmp/annai.html
    node tools/pdf/mkpdf.mjs /tmp/annai.html "$PWD/使い方の案内.pdf" "使い方の案内"

持ち主から「**古いまま取り残されている紙がないか、一度まとめて点検してください**」。
点検したところ、この1枚が **いちばん 古かった**。

| 紙（2026年9月） | いま | ずれ |
|---|---|---|
| 漢字 746字 | 1,144字 | **＋398** |
| 言葉 4,559語 | 6,667語 | **＋2,108** |
| 文型 376 | 558項目 | **＋182** |
| 読解 45本・98問 | 80本・224問 | **＋35本** |
| 聴解 48問 | 143問 | **＋95** |

**作り手が 無く、手で 書いてあった。**だから 3か月 止まっていた。
数は `tools/overview.py` の `gather()` から 取る（**二重に 数えない**）。
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import overview                                   # noqa: E402

URL = 'https://owlwindkaze-ux.github.io/owltiger1021/'
GO = 'owltiger2026'
CSS = """
@page{size:A4;margin:9mm 9mm}
body{margin:0;font-family:"IPAPGothic","IPAGothic","WenQuanYi Zen Hei",sans-serif;
 color:#1b2733;font-size:8.1pt;line-height:1.28}
h1{font-size:14pt;color:#0e7a52;margin:0 0 .8mm}
h1 small{display:block;font-size:7.8pt;font-weight:400;color:#55606c;margin-top:.6mm}
h2{font-size:9pt;color:#fff;background:#0e7a52;margin:1.8mm 0 .8mm;padding:.7mm 2mm;border-radius:3px}
table{border-collapse:collapse;width:100%;margin:0 0 1mm;font-size:7.9pt}
th,td{border:1px solid #cfdbd3;padding:.6mm 1.4mm;text-align:left;vertical-align:top}
th{background:#eef7f2;white-space:nowrap}
.id{display:block;font-size:7.1pt;color:#6b7784;line-height:1.25}
.big{font-size:11.5pt;font-weight:800;color:#0e7a52;letter-spacing:.2px}
.box{border:1.6px solid #0e7a52;background:#f2fbf7;border-radius:4px;padding:1.6mm 2.4mm;margin:1.2mm 0}
.warn{border:1.6px solid #b91c1c;background:#fef2f2;border-radius:4px;padding:1.6mm 2.4mm;margin:1.2mm 0}
.warn b{color:#b91c1c}
.foot{margin-top:1.6mm;font-size:7.4pt;color:#55606c;border-top:1px solid #cfdbd3;padding-top:1mm}
/* **A4 1枚に 収める**（2026-12-12・z105）。作り直したら 2ページに なったので
   字と 余白を つめた。`check-numbers.py` が 1ページか 見る。 */
"""


def num(x):
    """gather() は 数で 返すものと 文字列（'1,226'）で 返すものが 混ざっている。
       どちらでも「1,226」の形に そろえる。"""
    if isinstance(x, str):
        return x
    return format(int(x or 0), ',')


def build():
    d = overview.gather()
    r = d['read']
    out = []
    A = out.append
    A('<!doctype html><html lang="ja"><head><meta charset="utf-8">'
      '<title>使い方の案内</title><style>%s</style></head><body>' % CSS)
    A('<h1>日本語の勉強のページ<small>Halaman Belajar Bahasa Jepang</small></h1>')

    A('<table><tr><th style="width:22%%">URL ／ ALAMAT</th>'
      '<td><span class="big">%s</span></td></tr>' % URL)
    A('<tr><th>合言葉 ／ KATA SANDI</th><td><span class="big">%s</span>'
      '<span class="id">最初の1回だけです。次からは聞かれません。／ '
      'Hanya diminta satu kali saja.</span></td></tr></table>' % GO)

    A('<div class="warn"><b>⚠ かならず「ブラウザ」で開いてください ／ '
      'Harus dibuka di BROWSER</b><br>'
      'LINE やメールの中で開くと、音が出ません。'
      '画面のすみの「…」から「ブラウザで開く」（Chrome・Safari）を押してください。'
      '<span class="id">Kalau dibuka di dalam LINE, suara tidak keluar. '
      'Tekan "…" lalu "Buka di browser" (Chrome / Safari).</span></div>')

    A('<h2>はじめの5分 ／ 5 menit pertama</h2>')
    A('<table>')
    for ja, idn in [
            ('ブラウザで上の URL を開く', 'Buka URL di browser'),
            ('合言葉 %s を入れて「入る／Masuk」' % GO, 'Masukkan kata sandi, tekan "Masuk"'),
            ('聴解を開いて「🔊 音のテスト」を1回押す', 'Buka Choukai, tekan "Tes suara" satu kali'),
            ('ブラウザの menu からホーム画面に追加', 'Tambahkan ke layar utama (Home)')]:
        A('<tr><td>%s<span class="id">%s</span></td></tr>' % (ja, idn))
    A('</table>')

    # ── できること。**数は 全部 gather() から。手で 書かない。** ──
    A('<h2>できること ／ Isi sistem</h2><table>')
    rows = [
        ('漢字・語彙', 'Kanji &amp; Kosakata',
         '漢字%s字・言葉%s語。書き順・カード・練習問題'
         % (num(d["kanji"]), num(d["vocab"]))),
        ('文型・文法', 'Tata bahasa',
         '%s の文型。例文とインドネシア語の説明' % num(d["gram"])),
        ('読解', 'Membaca',
         '%s本・%s問。時間を計る機能つき'
         % (num(r.get("passages", 0)), num(r.get("questions", 0)))),
        ('聴解', 'Menyimak',
         '%s問。話す速さを4段階に変えられる' % num(d["choukai"])),
        ('100日コース', 'Kursus 100 hari',
         '14週・%s問。月〜日の毎日やることが決まっている' % num(d["n3q"])),
        ('手書き', 'Tulis tangan',
         '指で書いて漢字を探す（%s字）' % num(d["tegaki"])),
    ]
    for ja, idn, body in rows:
        A('<tr><th>%s<span class="id">%s</span></th><td>%s</td></tr>' % (ja, idn, body))
    A('</table>')

    A('<h2>端末について ／ Perangkat</h2><table>')
    for a, b, c in [('スマホ', 'HP', '漢字・語彙・文型　すきま時間に少しずつ'),
                    ('タブレット', 'Tablet', '読解・100日コース・手書き　本文が長いので画面が広いほうが楽です'),
                    ('パソコン', 'PC', '100日コースの通しテスト　時間を計って解く')]:
        A('<tr><th>%s<span class="id">%s</span></th><td>%s</td></tr>' % (a, b, c))
    A('</table>')

    A('<div class="box"><b>知っておいてほしいこと</b><br>'
      'お金はかかりません。広告もありません。<span class="id">Gratis, tanpa iklan.</span>'
      'アプリを入れる必要はありません。<span class="id">Tidak perlu memasang aplikasi.</span>'
      '名前・電話番号などは入力しません。どこにも送られません。'
      '<span class="id">Tidak ada data pribadi yang dikirim ke mana pun.</span>'
      '勉強の記録は、その端末の中だけに残ります。スマホとタブレットでは、記録が別々になります。'
      '<span class="id">Catatan belajar hanya tersimpan di perangkat itu sendiri.</span>'
      '<b>ブラウザの「履歴を消す」で記録も消えます。気をつけてください。</b>'
      '<span class="id">Jangan hapus data situs, catatan ikut terhapus.</span></div>')

    A('<h2>こまったとき ／ Kalau ada masalah</h2><table>')
    for a, b, c in [('音が出ない', 'Suara tidak keluar',
                     'LINE の中で開いていませんか。「ブラウザで開く」を押す'),
                    ('合言葉を何度も聞かれる', 'Kata sandi ditanya terus',
                     '「シークレットモード」を使っていませんか'),
                    ('記録が消えた', 'Catatan hilang',
                     '別の端末・別のブラウザで開いていませんか')]:
        A('<tr><th>%s<span class="id">%s</span></th><td>%s</td></tr>' % (a, b, c))
    A('</table>')

    A('<p class="foot">介護の日本語学習システム ／ Sistem Belajar Bahasa Jepang Kaigo'
      '　── 介護の現場で働く人のための日本語学習システム'
      '<span class="id">Sistem belajar bahasa Jepang untuk pemagang &amp; pekerja kaigo'
      '　／　無料・登録不要・アプリ不要</span></p>')
    A('</body></html>')
    return '\n'.join(out)


def main():
    t = build()
    if '--html' in sys.argv:
        p = sys.argv[sys.argv.index('--html') + 1]
        io.open(p, 'w', encoding='utf-8').write(t)
        print('書きました: %s（%d文字）' % (p, len(t)))
    else:
        sys.stdout.write(t)
    return 0


if __name__ == '__main__':
    sys.exit(main())
