"""
ドミノタイリングの数え上げ

盤面を1x2のドミノで敷き詰める方法の総数を2つのアルゴリズムで数える。

1. 輪郭線DP（broken profile dynamic programming）
   セルを行優先で1つずつ処理し、「これから処理するセルのうち
   直近w個が埋まっているかどうか」のビットマスクを状態に持つDP。
   時間計算量はO(h * w * 2^w)で、穴あき盤面など任意の領域に使える。

2. Kasteleynの公式（Kasteleyn 1961, Temperley & Fisher 1961）
   統計力学のダイマー模型の研究から生まれた閉じた式。
   h x w の長方形に対して

       Z(h, w) = prod_{j=1}^{ceil(h/2)} prod_{k=1}^{ceil(w/2)}
                 (4cos^2(j*pi/(h+1)) + 4cos^2(k*pi/(w+1)))

   で敷き詰めの総数が求まる。指数的な探索なしに積だけで計算できる。
   浮動小数点で計算して丸めるため、極端に大きな盤面では誤差に注意。

有名な応用として「チェス盤から対角の隅を2つ取り除いた盤面は
ドミノで敷き詰められない」（mutilated chessboard problem）が
輪郭線DPで確かめられる。
"""

import math
import unittest
from collections import defaultdict


def count_domino_tilings_dp(grid):
    """
    輪郭線DPでドミノタイリングを数える。

    grid: List[List[bool]] Trueのセルが敷き詰め対象。
    敷き詰め方の総数を返す。
    """
    h = len(grid)
    w = len(grid[0])

    # 状態: セル(y, x)を処理する直前に、ビットjが
    # 「行優先でj個先のセルが配置済みドミノで埋まっているか」を表す
    dp = defaultdict(int)
    dp[0] = 1
    for y in range(h):
        for x in range(w):
            ndp = defaultdict(int)
            for mask, count in dp.items():
                if mask & 1:
                    # このセルは縦/横ドミノで埋まっている
                    ndp[mask >> 1] += count
                elif not grid[y][x]:
                    # 敷き詰め対象外のセルはそのまま飛ばす
                    ndp[mask >> 1] += count
                else:
                    # 縦置き: (y+1, x)を埋める
                    if y + 1 < h and grid[y + 1][x]:
                        ndp[(mask >> 1) | (1 << (w - 1))] += count
                    # 横置き: (y, x+1)を埋める
                    if x + 1 < w and grid[y][x + 1] and not (mask & 2):
                        ndp[(mask >> 1) | 1] += count
            dp = ndp
    return dp[0]


def count_domino_tilings_rectangle_dp(h: int, w: int):
    """h x w の長方形のドミノタイリングを輪郭線DPで数える。"""
    if w > h:
        # 状態数2^wを小さくするため幅の短い向きにする
        h, w = w, h
    return count_domino_tilings_dp([[True] * w for _y in range(h)])


def count_domino_tilings_kasteleyn(h: int, w: int):
    """h x w の長方形のドミノタイリングをKasteleynの公式で数える。"""
    if h * w % 2 == 1:
        return 0
    product = 1.0
    for j in range(1, (h + 1) // 2 + 1):
        cos_j2 = 4 * math.cos(math.pi * j / (h + 1)) ** 2
        for k in range(1, (w + 1) // 2 + 1):
            cos_k2 = 4 * math.cos(math.pi * k / (w + 1)) ** 2
            product *= cos_j2 + cos_k2
    return round(product)


def mutilated_chessboard(size=8):
    """対角の隅を2つ取り除いたチェス盤を返す。"""
    grid = [[True] * size for _y in range(size)]
    grid[0][0] = False
    grid[size - 1][size - 1] = False
    return grid


class TestCountDominoTilings(unittest.TestCase):
    def test_2xn_is_fibonacci(self):
        # 2 x n の敷き詰め方はフィボナッチ数列になる
        expects = (1, 2, 3, 5, 8, 13, 21, 34, 55, 89)
        for n, expect in enumerate(expects, start=1):
            with self.subTest(n=n, expect=expect):
                self.assertEqual(count_domino_tilings_rectangle_dp(2, n), expect)
                self.assertEqual(count_domino_tilings_kasteleyn(2, n), expect)

    def test_odd_area_has_no_tiling(self):
        for h, w in ((1, 1), (3, 3), (5, 7)):
            with self.subTest(h=h, w=w):
                self.assertEqual(count_domino_tilings_rectangle_dp(h, w), 0)
                self.assertEqual(count_domino_tilings_kasteleyn(h, w), 0)

    def test_chessboard(self):
        # 8x8のチェス盤の敷き詰め方は12988816通り（Fisher 1961）
        self.assertEqual(count_domino_tilings_rectangle_dp(8, 8), 12988816)
        self.assertEqual(count_domino_tilings_kasteleyn(8, 8), 12988816)

    def test_dp_matches_kasteleyn(self):
        for h in range(1, 8):
            for w in range(1, 8):
                with self.subTest(h=h, w=w):
                    self.assertEqual(
                        count_domino_tilings_rectangle_dp(h, w),
                        count_domino_tilings_kasteleyn(h, w))

    def test_mutilated_chessboard(self):
        # 対角の隅を取り除いたチェス盤は敷き詰め不可能
        # （同色のマスだけが2つ減るため）
        for size in (4, 6, 8):
            with self.subTest(size=size):
                self.assertEqual(
                    count_domino_tilings_dp(mutilated_chessboard(size)), 0)

    def test_grid_with_hole(self):
        # 異色の2マスを取り除いた4x4は敷き詰め可能
        grid = [[True] * 4 for _y in range(4)]
        grid[1][1] = False
        grid[2][1] = False
        self.assertEqual(count_domino_tilings_dp(grid),
                         count_domino_tilings_dp(
                             [list(reversed(row)) for row in grid]))
        self.assertGreater(count_domino_tilings_dp(grid), 0)

    def test_same_color_holes_have_no_tiling(self):
        # 同色の2マスを取り除くと敷き詰め不可能
        grid = [[True] * 4 for _y in range(4)]
        grid[1][1] = False
        grid[2][2] = False
        self.assertEqual(count_domino_tilings_dp(grid), 0)


if __name__ == '__main__':
    unittest.main()
