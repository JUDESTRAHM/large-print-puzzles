import os
import random
import tempfile
import unittest

from large_print_puzzles import sudoku, wordsearch
from large_print_puzzles.cli import main


class WordSearchTests(unittest.TestCase):
    def test_every_word_once_and_placed(self):
        for theme, words in wordsearch.THEMES.items():
            p = wordsearch.generate(words[:12], seed=7)
            for w in p["words"]:
                self.assertEqual(wordsearch.count_occurrences(p["grid"], w), 1, (theme, w))
                r, c, dr, dc = p["pos"][w]
                self.assertEqual("".join(p["grid"][r + dr * i][c + dc * i] for i in range(len(w))), w)

    def test_seed_reproducible(self):
        a = wordsearch.generate(wordsearch.THEMES["garden"][:10], seed=3)
        b = wordsearch.generate(wordsearch.THEMES["garden"][:10], seed=3)
        self.assertEqual(a["grid"], b["grid"])

    def test_too_few_words(self):
        with self.assertRaises(ValueError):
            wordsearch.generate(["HI"], seed=1)

    def test_themes_fit_default_grid(self):
        for words in wordsearch.THEMES.values():
            self.assertTrue(all(3 <= len(w) <= 15 for w in words))


class SudokuTests(unittest.TestCase):
    def _valid(self, g):
        for u in sudoku.UNITS:
            self.assertEqual(sorted(g[i] for i in u), list(range(1, 10)))

    def test_levels_unique_and_consistent(self):
        for level in ("easy", "medium"):
            p = sudoku.generate(level, seed=11)
            self._valid(p["solution"])
            self.assertEqual(sudoku.count_solutions(p["puzzle"]), 1)
            for a, b in zip(p["puzzle"], p["solution"]):
                self.assertTrue(a == 0 or a == b)
            self.assertEqual(sum(1 for v in p["puzzle"] if v), p["clues"])

    def test_easy_needs_no_guessing(self):
        self.assertTrue(sudoku.singles_solvable(sudoku.generate("easy", seed=5)["puzzle"]))

    def test_bad_level(self):
        with self.assertRaises(ValueError):
            sudoku.generate("insane")


class CliTests(unittest.TestCase):
    def test_html_and_svg(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(["wordsearch", "-n", "2", "--seed", "1", "-o", d]), 0)
            html = open(os.path.join(d, "wordsearch-puzzles.html"), encoding="utf-8").read()
            self.assertEqual(html.count('<section class="pg">'), 4)  # 2 puzzles + 2 answer pages
            self.assertIn("ANSWERS", html)
            self.assertEqual(main(["sudoku", "-n", "1", "--seed", "1", "--format", "svg", "-o", d]), 0)
            self.assertTrue(os.path.exists(os.path.join(d, "sudoku-01-answers.svg")))

    def test_custom_words_error(self):
        self.assertEqual(main(["wordsearch", "--words", "a,b", "-o", tempfile.gettempdir()]), 2)


if __name__ == "__main__":
    unittest.main()
