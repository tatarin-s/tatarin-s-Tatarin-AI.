"""Дополнительная проверка импорта модулей проекта."""

import unittest
import rules
import strategy
import game_analyzer


class ProjectImportTests(unittest.TestCase):
    def test_modules_import(self):
        self.assertTrue(hasattr(rules, "make_deck"))
        self.assertTrue(hasattr(strategy, "recommend_move"))
        self.assertTrue(hasattr(game_analyzer, "GameAnalyzer"))


if __name__ == "__main__":
    unittest.main()
