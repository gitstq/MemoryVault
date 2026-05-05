"""Tests for MemoryVault search engine."""

import unittest
from memoryvault.models import Memory, MemoryType, MemoryTier
from memoryvault.search import TFIDFSearch, FuzzyMatcher


class TestTFIDFSearch(unittest.TestCase):
    def setUp(self):
        self.search = TFIDFSearch()
        self.memories = [
            Memory(content="Python is a programming language", importance=0.8),
            Memory(content="JavaScript is used for web development", importance=0.7),
            Memory(content="Machine learning uses neural networks", importance=0.9),
            Memory(content="Python web frameworks include Django and Flask", importance=0.6),
            Memory(content="Neural networks are inspired by biological neurons", importance=0.5),
        ]

    def test_search_relevant(self):
        results = self.search.search("Python programming", self.memories, limit=3)
        self.assertGreater(len(results), 0)
        # First result should be about Python
        self.assertIn("python", results[0][0].content.lower())

    def test_search_no_results(self):
        results = self.search.search("xyznonexistent", self.memories)
        # May return results with low scores but should be empty with threshold
        results_threshold = self.search.search("xyznonexistent", self.memories, threshold=0.5)
        self.assertEqual(len(results_threshold), 0)

    def test_search_empty_query(self):
        results = self.search.search("", self.memories)
        self.assertEqual(len(results), 0)

    def test_find_similar(self):
        target = self.memories[0]  # Python programming language
        similar = self.search.find_similar(target, self.memories, limit=2)
        self.assertGreater(len(similar), 0)
        # Should find the Django/Flask one as similar
        contents = [m.content for m, s in similar]
        self.assertTrue(any("django" in c.lower() or "flask" in c.lower() for c in contents))

    def test_chinese_tokenization(self):
        memories = [
            Memory(content="人工智能是未来的发展方向", importance=0.8),
            Memory(content="机器学习是人工智能的一个分支", importance=0.7),
            Memory(content="Python编程语言很流行", importance=0.6),
        ]
        results = self.search.search("人工智能", memories, limit=2)
        self.assertGreater(len(results), 0)

    def test_tag_boosting(self):
        memories = [
            Memory(content="Generic info", importance=0.5, tags=["python", "important"]),
            Memory(content="Python specific details about web frameworks", importance=0.5),
        ]
        results = self.search.search("python web", memories, limit=2)
        self.assertGreater(len(results), 0)


class TestFuzzyMatcher(unittest.TestCase):
    def test_exact_match(self):
        self.assertEqual(FuzzyMatcher.ratio("hello", "hello"), 1.0)

    def test_contains_match(self):
        score = FuzzyMatcher.ratio("hello", "hello world")
        self.assertGreater(score, 0.8)

    def test_no_match(self):
        score = FuzzyMatcher.ratio("abc", "xyz")
        self.assertLess(score, 0.5)

    def test_empty_strings(self):
        self.assertEqual(FuzzyMatcher.ratio("", "test"), 0.0)
        self.assertEqual(FuzzyMatcher.ratio("", ""), 0.0)

    def test_find_best_match(self):
        candidates = ["python", "javascript", "rust", "golang"]
        result = FuzzyMatcher.find_best_match("pyton", candidates, threshold=0.5)
        self.assertEqual(result, "python")

    def test_find_best_match_below_threshold(self):
        candidates = ["abc", "def", "ghi"]
        result = FuzzyMatcher.find_best_match("xyz", candidates, threshold=0.8)
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
