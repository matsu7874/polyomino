"""
自由ポリオミノ・片面ポリオミノの列挙

Redelmeier's algorithmで列挙したfixedなポリオミノを
回転・反転に関する正規形（canonical form）で分類する。

* fixed: 回転も反転も別物として数える (OEIS A001168)
* one-sided: 回転は同一視するが反転は別物として数える (OEIS A000988)
* free: 回転も反転も同一視する (OEIS A000105)

正規形は「8通り（片面は4通り）の変換結果のうち辞書順最小のもの」とする。
"""

import unittest

from polyomino import Polyomino, enumerate_n_omino


def _to_tuple(form):
    return tuple(tuple(row) for row in form)


def _rotate(form):
    """formを時計回りに90度回転したものを返す。"""
    y_size = len(form)
    x_size = len(form[0])
    return tuple(tuple(form[y_size - 1 - x][y] for x in range(y_size))
                 for y in range(x_size))


def _mirror(form):
    """formを左右反転したものを返す。"""
    return tuple(tuple(reversed(row)) for row in form)


def canonical_form(form, one_sided=False):
    """
    回転（one_sided=Falseなら反転も）で移り合う形のうち
    辞書順最小のものを正規形として返す。
    """
    candidates = []
    f = _to_tuple(form)
    for _rot in range(4):
        f = _rotate(f)
        candidates.append(f)
    if not one_sided:
        f = _mirror(f)
        for _rot in range(4):
            f = _rotate(f)
            candidates.append(f)
    return min(candidates)


def _enumerate_canonical_n_omino(n: int, one_sided: bool):
    canonicals = set()
    for omino in enumerate_n_omino(n):
        canonicals.add(canonical_form(omino.form, one_sided))
    return [Polyomino([list(row) for row in f]) for f in sorted(canonicals)]


def enumerate_free_n_omino(n: int):
    """
    freeなn-omino（回転・反転を同一視）を列挙する。
    """
    return _enumerate_canonical_n_omino(n, one_sided=False)


def enumerate_one_sided_n_omino(n: int):
    """
    one-sidedなn-omino（回転のみ同一視、反転は区別）を列挙する。
    """
    return _enumerate_canonical_n_omino(n, one_sided=True)


class TestEnumerateFreeNOmino(unittest.TestCase):
    def test_enumerate_free_n_omino(self):
        # OEIS A000105
        cases = ((1, 1), (2, 1), (3, 2), (4, 5), (5, 12),
                 (6, 35), (7, 108), (8, 369))
        for n, expect in cases:
            with self.subTest(n=n, expect=expect):
                self.assertEqual(len(enumerate_free_n_omino(n)), expect)

    def test_enumerate_one_sided_n_omino(self):
        # OEIS A000988
        cases = ((1, 1), (2, 1), (3, 2), (4, 7), (5, 18),
                 (6, 60), (7, 196), (8, 704))
        for n, expect in cases:
            with self.subTest(n=n, expect=expect):
                self.assertEqual(len(enumerate_one_sided_n_omino(n)), expect)

    def test_free_tetromino_shapes(self):
        # テトロミノはI, O, T, S, Lの5種類
        names = []
        for omino in enumerate_free_n_omino(4):
            cells = sum(sum(row) for row in omino.form)
            self.assertEqual(cells, 4)
            names.append(str(omino))
        self.assertEqual(len(names), 5)


if __name__ == '__main__':
    unittest.main()
