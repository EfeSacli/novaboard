# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vocabulary_game import VocabularyGameFrame


class PoolSummaryTest(unittest.TestCase):
    def test_own_and_review(self):
        qs = [{"own": True}] * 12 + [{"own": False}] * 80
        self.assertEqual(
            VocabularyGameFrame.pool_summary(qs),
            "Önce bu ünitenin 12 sorusu, ardından 80 tekrar sorusu gelir.",
        )

    def test_only_own(self):
        self.assertEqual(VocabularyGameFrame.pool_summary([{"own": True}] * 5), "Bu ünitede 5 soru var.")


if __name__ == "__main__":
    unittest.main()
