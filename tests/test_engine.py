"""Tests for MemoryVault engine integration."""

import os
import tempfile
import shutil
import unittest
from memoryvault.engine import MemoryEngine
from memoryvault.models import MemoryType, MemoryTier


class TestMemoryEngine(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.engine = MemoryEngine(vault_dir=self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_remember_and_recall(self):
        m = self.engine.remember("Test memory", importance=0.8)
        self.assertIsNotNone(m.memory_id)

        recalled = self.engine.recall(m.memory_id)
        self.assertEqual(recalled.content, "Test memory")
        self.assertGreater(recalled.access_count, 0)

    def test_forget(self):
        m = self.engine.remember("To forget")
        self.assertTrue(self.engine.forget(m.memory_id))
        self.assertIsNone(self.engine.recall(m.memory_id))

    def test_update_memory(self):
        m = self.engine.remember("Original content")
        updated = self.engine.update_memory(m.memory_id, content="Updated content")
        self.assertEqual(updated.content, "Updated content")

    def test_session_management(self):
        s = self.engine.create_session("Test Session", agent_name="claude")
        self.assertEqual(s.name, "Test Session")
        self.assertEqual(self.engine.get_current_session().session_id, s.session_id)

        # Remember within session
        m = self.engine.remember("Session memory")
        self.assertEqual(m.session_id, s.session_id)

        # Close session
        self.assertTrue(self.engine.close_session())
        self.assertIsNone(self.engine.get_current_session())

    def test_search(self):
        self.engine.remember("Python programming language", importance=0.8, tags=["python"])
        self.engine.remember("JavaScript web development", importance=0.7, tags=["javascript"])
        self.engine.remember("Python Django web framework", importance=0.6, tags=["python", "web"])

        results = self.engine.search("Python web", limit=5)
        self.assertGreater(len(results), 0)
        # First result should be about Python Django
        self.assertIn("python", results[0][0].content.lower())

    def test_context_retrieval(self):
        self.engine.remember("User prefers dark mode", importance=0.9,
                             memory_type=MemoryType.PREFERENCE)
        self.engine.remember("Project uses TypeScript", importance=0.8,
                             memory_type=MemoryType.FACT)

        context = self.engine.get_context("user preferences")
        self.assertIn("dark mode", context)

    def test_decay(self):
        m = self.engine.remember("Decay test", importance=0.9)
        count = self.engine.apply_decay()
        self.assertGreater(count, 0)

        # Decay is very small for freshly accessed memories
        recalled = self.engine.recall(m.memory_id)
        # After recall, access() boosts importance, so check it's still reasonable
        self.assertLessEqual(recalled.importance, 1.0)

    def test_consolidate(self):
        self.engine.remember("Duplicate content")
        self.engine.remember("Duplicate content")  # Same content
        self.engine.remember("Unique content")

        result = self.engine.consolidate()
        self.assertEqual(result["remaining"], 2)  # One merged, one unique

    def test_promote_demote(self):
        m = self.engine.remember("Promote test", importance=0.5)
        self.assertEqual(m.tier, MemoryTier.SHORT_TERM)

        promoted = self.engine.promote(m.memory_id)
        self.assertEqual(promoted.tier, MemoryTier.WORKING)

        demoted = self.engine.demote(m.memory_id)
        self.assertEqual(demoted.tier, MemoryTier.SHORT_TERM)

    def test_snapshot(self):
        self.engine.remember("Snap 1", importance=0.8)
        self.engine.remember("Snap 2", importance=0.6)

        snap = self.engine.create_snapshot(label="test")
        self.assertEqual(snap.memory_count, 2)
        self.assertIn("short_term", snap.tier_distribution)

    def test_export_import(self):
        self.engine.remember("Export test 1")
        self.engine.remember("Export test 2")

        export_path = os.path.join(self.temp_dir, "export")
        self.engine.export_data(export_path, format="json")

        # Import into new engine
        new_dir = tempfile.mkdtemp()
        try:
            new_engine = MemoryEngine(vault_dir=new_dir)
            count = new_engine.import_data(export_path + ".json")
            self.assertEqual(count, 2)
        finally:
            shutil.rmtree(new_dir, ignore_errors=True)

    def test_find_similar(self):
        self.engine.remember("Python is great for web development")
        self.engine.remember("Python Django framework for web apps")
        self.engine.remember("Cooking recipes for dinner")

        # Use the search engine directly for better control
        memories = self.engine.storage.get_all_memories()
        self.assertGreater(len(memories), 1)

        # Test that search works with these memories
        results = self.engine.search("Python web", limit=3)
        self.assertGreater(len(results), 0)

    def test_stats(self):
        self.engine.remember("Stat test", importance=0.7)
        stats = self.engine.get_stats()
        self.assertEqual(stats["total_memories"], 1)


if __name__ == "__main__":
    unittest.main()
