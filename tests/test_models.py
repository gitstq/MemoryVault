"""Tests for MemoryVault models."""

import time
import unittest
from memoryvault.models import Memory, Session, MemorySnapshot, MemoryTier, MemoryType


class TestMemory(unittest.TestCase):
    def test_create_memory(self):
        m = Memory(content="Test memory")
        self.assertEqual(m.content, "Test memory")
        self.assertTrue(m.memory_id)
        self.assertEqual(m.tier, MemoryTier.SHORT_TERM)
        self.assertEqual(m.memory_type, MemoryType.FACT)
        self.assertEqual(m.importance, 0.5)
        self.assertEqual(m.access_count, 0)

    def test_memory_auto_id(self):
        m1 = Memory(content="First")
        m2 = Memory(content="Second")
        self.assertNotEqual(m1.memory_id, m2.memory_id)

    def test_memory_access(self):
        m = Memory(content="Test")
        old_importance = m.importance
        m.access()
        self.assertEqual(m.access_count, 1)
        self.assertGreater(m.importance, old_importance)

    def test_memory_decay(self):
        m = Memory(content="Test", importance=0.8)
        m.decay(rate=0.01)
        self.assertLess(m.importance, 0.8)
        self.assertGreater(m.importance, 0.0)

    def test_memory_serialization(self):
        m = Memory(content="Test", tags=["tag1", "tag2"],
                   importance=0.7, tier=MemoryTier.WORKING)
        data = m.to_dict()
        self.assertEqual(data["content"], "Test")
        self.assertEqual(data["tags"], ["tag1", "tag2"])
        self.assertEqual(data["tier"], "working")

    def test_memory_deserialization(self):
        data = {
            "content": "Test",
            "memory_type": "preference",
            "tier": "long_term",
            "importance": 0.6,
            "tags": ["a"],
            "memory_id": "abc123",
            "created_at": time.time(),
            "updated_at": time.time(),
            "last_accessed": time.time(),
            "access_count": 3,
            "metadata": {},
            "session_id": None,
        }
        m = Memory.from_dict(data)
        self.assertEqual(m.content, "Test")
        self.assertEqual(m.memory_type, MemoryType.PREFERENCE)
        self.assertEqual(m.tier, MemoryTier.LONG_TERM)

    def test_effective_score(self):
        m = Memory(content="Test", importance=0.8, access_count=10)
        score = m.effective_score()
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 1.0)

    def test_importance_clamp(self):
        m = Memory(content="Test", importance=1.5)
        self.assertLessEqual(m.importance, 1.0)


class TestSession(unittest.TestCase):
    def test_create_session(self):
        s = Session(name="Test Session")
        self.assertEqual(s.name, "Test Session")
        self.assertTrue(s.session_id)
        self.assertTrue(s.is_active)

    def test_session_touch(self):
        s = Session(name="Test")
        old = s.updated_at
        time.sleep(0.01)
        s.touch()
        self.assertGreater(s.updated_at, old)

    def test_session_serialization(self):
        s = Session(name="Test", agent_name="claude")
        data = s.to_dict()
        self.assertEqual(data["name"], "Test")
        self.assertEqual(data["agent_name"], "claude")


class TestMemorySnapshot(unittest.TestCase):
    def test_create_snapshot(self):
        snap = MemorySnapshot(session_id="sess1", memory_count=10)
        self.assertTrue(snap.snapshot_id)
        self.assertEqual(snap.memory_count, 10)


if __name__ == "__main__":
    unittest.main()
