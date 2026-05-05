"""Tests for MemoryVault storage engine."""

import os
import tempfile
import shutil
import unittest
from memoryvault.storage import StorageEngine
from memoryvault.models import Memory, Session, MemoryTier, MemoryType


class TestStorageEngine(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.storage = StorageEngine(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_init_creates_structure(self):
        expected_dirs = ["memories", "sessions", "snapshots", "exports", "config"]
        for d in expected_dirs:
            self.assertTrue(os.path.isdir(os.path.join(self.temp_dir, d)))

    def test_save_and_load_memory(self):
        memory = Memory(content="Test content", importance=0.7)
        self.storage.save_memory(memory)
        loaded = self.storage.load_memory(memory.memory_id)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.content, "Test content")
        self.assertAlmostEqual(loaded.importance, 0.7)

    def test_delete_memory(self):
        memory = Memory(content="To delete")
        self.storage.save_memory(memory)
        self.assertTrue(self.storage.delete_memory(memory.memory_id))
        self.assertIsNone(self.storage.load_memory(memory.memory_id))

    def test_list_memories(self):
        for i in range(5):
            m = Memory(content=f"Memory {i}", tier=MemoryTier.WORKING if i < 2 else MemoryTier.SHORT_TERM)
            self.storage.save_memory(m)

        all_mems = self.storage.list_memories()
        self.assertEqual(len(all_mems), 5)

        working = self.storage.list_memories(tier=MemoryTier.WORKING)
        self.assertEqual(len(working), 2)

    def test_count_memories(self):
        for i in range(3):
            self.storage.save_memory(Memory(content=f"Mem {i}"))
        self.assertEqual(self.storage.count_memories(), 3)

    def test_session_crud(self):
        session = Session(name="Test Session", agent_name="claude")
        self.storage.save_session(session)

        loaded = self.storage.load_session(session.session_id)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.name, "Test Session")

        sessions = self.storage.list_sessions()
        self.assertEqual(len(sessions), 1)

        self.assertTrue(self.storage.delete_session(session.session_id))
        self.assertIsNone(self.storage.load_session(session.session_id))

    def test_export_import(self):
        for i in range(3):
            self.storage.save_memory(Memory(content=f"Export {i}"))

        export_path = os.path.join(self.temp_dir, "test_export")
        self.storage.export_vault(export_path, format="json")

        # Create new storage and import
        new_dir = tempfile.mkdtemp()
        try:
            new_storage = StorageEngine(new_dir)
            count = new_storage.import_vault(export_path + ".json")
            self.assertEqual(count, 3)
            self.assertEqual(new_storage.count_memories(), 3)
        finally:
            shutil.rmtree(new_dir, ignore_errors=True)

    def test_stats(self):
        self.storage.save_memory(Memory(content="Fact", memory_type=MemoryType.FACT))
        self.storage.save_memory(Memory(content="Pref", memory_type=MemoryType.PREFERENCE, tags=["config"]))

        stats = self.storage.get_stats()
        self.assertEqual(stats["total_memories"], 2)
        self.assertIn("fact", stats["type_distribution"])
        self.assertGreater(len(stats["top_tags"]), 0)

    def test_clear_vault(self):
        self.storage.save_memory(Memory(content="Test"))
        self.storage.save_session(Session(name="Test"))
        self.storage.clear_vault(confirm=True)
        self.assertEqual(self.storage.count_memories(), 0)
        self.assertEqual(len(self.storage.list_sessions()), 0)


if __name__ == "__main__":
    unittest.main()
