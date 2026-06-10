# polyomino

ポリオミノの敷き詰め問題を解く。

ブログを書いた。
[ポリオミノの敷き詰め問題をDancingLinksとKnuth's Algorithm Xを使って解く - matsu7874のブログ](https://matsu7874.hatenablog.com/entry/2018/07/15/200000)

## ポリオミノの敷き詰め問題とは

こういうやつ。

* [Amazon | 明治ミルクチョコレートパズル ピュア(甘め) | 立体パズル | おもちゃ](https://amzn.to/2LfraiR)
* [Amazon | プラパズル テトロミノ | 立体パズル | おもちゃ](https://amzn.to/2uB1J4f)

## Knuth's Algorithm Xの分かりやすい解説ページ

上記のポリオミノの敷き詰め問題はexact cover problemという問題で、これはKnuth's Algorithm Xで効率よく全探索できる。

* [Knuth's Algorithm XとDancing Linksの解説 - TopCoderとJ言語と時々F#](http://d.hatena.ne.jp/JAPLJ/20090902/1251901464)
* [Knuth's Algorithm X - Wikipedia](https://en.wikipedia.org/wiki/Knuth%27s_Algorithm_X)

## 2次元の問題

入力は下記の形式で与えられる

```txt
敷き詰め領域のYサイズ 敷き詰め領域のXサイズ

Y行X列の敷き詰め領域
-が空白
oが既に埋まっている箇所

ポリオミノの個数

ポリオミノの情報
Yサイズ　Xサイズ　名前
Y行X列のポリオミノの形状
```

```txt
3 3
---
---
---
3
2 3 A
ooo
o..
2 2 B
oo
o.
1 2 C
oo
```

ポリオミノは回転、裏返しを可能と考える。

## 実装しているアルゴリズム

### ポリオミノの敷き詰め問題（solve.py / dancinglinks.py）

敷き詰め問題をexact cover problemに変換し、Knuth's Algorithm X + Dancing Linksで全解を探索する。

### fixedなn-ominoの列挙（polyomino.py）

Redelmeier's algorithm（1981）で回転・反転を区別したn-ominoを重複なく列挙する。
個数は[OEIS A001168](https://oeis.org/A001168)と一致する。

### free / one-sidedなn-ominoの列挙（free_polyomino.py）

Redelmeier's algorithmで列挙したfixedなポリオミノを、回転・反転の正規形
（8通りの変換のうち辞書順最小の形）で分類する。

* free（回転・反転を同一視）: [OEIS A000105](https://oeis.org/A000105)
* one-sided（回転のみ同一視）: [OEIS A000988](https://oeis.org/A000988)

### ドミノタイリングの数え上げ（domino_tiling.py）

盤面を1x2のドミノで敷き詰める方法の総数を2つの方法で数える。

* 輪郭線DP（broken profile DP）: O(h * w * 2^w)。穴あき盤面など任意の領域に使える。
* Kasteleynの公式（1961）: 長方形限定だが三角関数の積だけで計算できる閉じた式。
  統計力学のダイマー模型の研究から生まれた。

8x8のチェス盤の敷き詰め方が12,988,816通りであることや、
対角の隅を2つ取り除いたチェス盤が敷き詰め不可能であること
（mutilated chessboard problem）がテストで確認できる。
