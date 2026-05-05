#!/usr/bin/env python3
"""
Memory management engine - the core brain of MemoryVault.

Handles memory lifecycle: creation, tier promotion/demotion, decay,
consolidation, and intelligent context retrieval.
"""

import time
from typing import List, Dict, Any, Optional, Tuple
from .models import Memory, Session, MemorySnapshot, MemoryTier, MemoryType
from .storage import StorageEngine
from .search import TFIDFSearch


class MemoryEngine:
    """Core memory management engine."""

    # Tier thresholds for promotion/demotion
    TIER_THRESHOLDS = {
        MemoryTier.WORKING: 0.7,
        MemoryTier.SHORT_TERM: 0.4,
        MemoryTier.LONG_TERM: 0.15,
        MemoryTier.ARCHIVED: 0.0,
    }

    # Decay rates per tier (higher = faster decay)
    DECAY_RATES = {
        MemoryTier.WORKING: 0.005,
        MemoryTier.SHORT_TERM: 0.01,
        MemoryTier.LONG_TERM: 0.02,
        MemoryTier.ARCHIVED: 0.005,
    }

    # Max memories per tier
    TIER_LIMITS = {
        MemoryTier.WORKING: 50,
        MemoryTier.SHORT_TERM: 200,
        MemoryTier.LONG_TERM: 1000,
        MemoryTier.ARCHIVED: 5000,
    }

    def __init__(self, vault_dir: str = "~/.memoryvault"):
        self.storage = StorageEngine(vault_dir)
        self.search_engine = TFIDFSearch()
        self._current_session: Optional[Session] = None

    # --- Session Management ---

    def create_session(self, name: str, agent_name: str = "default",
                       metadata: Optional[Dict] = None) -> Session:
        """Create a new memory session."""
        session = Session(
            name=name,
            agent_name=agent_name,
            metadata=metadata or {},
        )
        self.storage.save_session(session)
        self._current_session = session
        return session

    def switch_session(self, session_id: str) -> Optional[Session]:
        """Switch to an existing session."""
        session = self.storage.load_session(session_id)
        if session:
            self._current_session = session
        return session

    def get_current_session(self) -> Optional[Session]:
        """Get the current active session."""
        return self._current_session

    def list_sessions(self, active_only: bool = False) -> List[Session]:
        """List all sessions."""
        return self.storage.list_sessions(active_only=active_only)

    def close_session(self, session_id: Optional[str] = None) -> bool:
        """Close a session."""
        sid = session_id or (self._current_session.session_id if self._current_session else None)
        if not sid:
            return False

        session = self.storage.load_session(sid)
        if session:
            session.is_active = False
            session.touch()
            self.storage.save_session(session)
            if self._current_session and self._current_session.session_id == sid:
                self._current_session = None
            return True
        return False

    # --- Memory CRUD ---

    def remember(self, content: str, memory_type: MemoryType = MemoryType.FACT,
                 importance: float = 0.5, tags: Optional[List[str]] = None,
                 metadata: Optional[Dict] = None) -> Memory:
        """Store a new memory."""
        memory = Memory(
            content=content,
            memory_type=memory_type,
            importance=max(0.0, min(1.0, importance)),
            tags=tags or [],
            session_id=self._current_session.session_id if self._current_session else None,
            metadata=metadata or {},
        )

        # Auto-assign tier based on importance
        memory.tier = self._auto_tier(memory.importance)

        self.storage.save_memory(memory)
        self.search_engine.mark_dirty()

        # Update session memory count
        if self._current_session:
            self._current_session.memory_count += 1
            self._current_session.touch()
            self.storage.save_session(self._current_session)

        return memory

    def recall(self, memory_id: str) -> Optional[Memory]:
        """Recall a specific memory by ID."""
        memory = self.storage.load_memory(memory_id)
        if memory:
            memory.access()
            self.storage.save_memory(memory)
        return memory

    def forget(self, memory_id: str) -> bool:
        """Delete a specific memory."""
        self.search_engine.mark_dirty()
        return self.storage.delete_memory(memory_id)

    def update_memory(self, memory_id: str, content: Optional[str] = None,
                      tags: Optional[List[str]] = None,
                      importance: Optional[float] = None) -> Optional[Memory]:
        """Update an existing memory."""
        memory = self.storage.load_memory(memory_id)
        if not memory:
            return None

        if content is not None:
            memory.content = content
        if tags is not None:
            memory.tags = tags
        if importance is not None:
            memory.importance = max(0.0, min(1.0, importance))

        memory.updated_at = time.time()
        memory.access()

        self.storage.save_memory(memory)
        self.search_engine.mark_dirty()
        return memory

    # --- Search & Retrieval ---

    def search(self, query: str, limit: int = 10,
               threshold: float = 0.0) -> List[Tuple[Memory, float]]:
        """Search memories by query."""
        memories = self.storage.get_all_memories()
        return self.search_engine.search(query, memories, limit, threshold)

    def find_similar(self, memory_id: str, limit: int = 5) -> List[Tuple[Memory, float]]:
        """Find memories similar to a given memory."""
        memory = self.storage.load_memory(memory_id)
        if not memory:
            return []
        all_memories = self.storage.get_all_memories()
        return self.search_engine.find_similar(memory, all_memories, limit)

    def get_context(self, query: str, max_tokens: int = 2000) -> str:
        """Get relevant context for a query, formatted for AI agent consumption."""
        results = self.search(query, limit=20, threshold=0.1)
        if not results:
            return ""

        context_parts = []
        total_chars = 0
        char_limit = max_tokens * 4  # Rough estimate: 4 chars per token

        for memory, score in results:
            entry = f"[{memory.memory_type.value}] {memory.content}"
            if total_chars + len(entry) > char_limit:
                break
            context_parts.append(entry)
            total_chars += len(entry)

        return "\n".join(context_parts)

    # --- Memory Lifecycle ---

    def _auto_tier(self, importance: float) -> MemoryTier:
        """Determine tier based on importance score."""
        if importance >= self.TIER_THRESHOLDS[MemoryTier.WORKING]:
            return MemoryTier.WORKING
        elif importance >= self.TIER_THRESHOLDS[MemoryTier.SHORT_TERM]:
            return MemoryTier.SHORT_TERM
        elif importance >= self.TIER_THRESHOLDS[MemoryTier.LONG_TERM]:
            return MemoryTier.LONG_TERM
        return MemoryTier.ARCHIVED

    def apply_decay(self):
        """Apply time-based decay to all memories and adjust tiers."""
        memories = self.storage.get_all_memories()
        changed = False

        for memory in memories:
            old_tier = memory.tier
            rate = self.DECAY_RATES.get(memory.tier, 0.01)
            memory.decay(rate)

            # Check for tier demotion
            new_tier = self._auto_tier(memory.importance)
            if new_tier.value != old_tier.value:
                # Only demote, never auto-promote
                tier_order = [MemoryTier.WORKING, MemoryTier.SHORT_TERM,
                              MemoryTier.LONG_TERM, MemoryTier.ARCHIVED]
                old_idx = tier_order.index(old_tier)
                new_idx = tier_order.index(new_tier)
                if new_idx > old_idx:
                    memory.tier = new_tier
                    changed = True

            self.storage.save_memory(memory)

        if changed:
            self.search_engine.mark_dirty()

        return len(memories)

    def consolidate(self, tier: Optional[MemoryTier] = None) -> Dict[str, Any]:
        """Consolidate memories: remove duplicates, merge similar ones."""
        memories = self.storage.get_all_memories()
        if tier:
            memories = [m for m in memories if m.tier == tier]

        merged_count = 0
        removed_count = 0
        seen_content: Dict[str, Memory] = {}

        for memory in memories:
            # Normalize content for comparison
            normalized = memory.content.strip().lower()

            if normalized in seen_content:
                # Merge: keep the one with higher importance
                existing = seen_content[normalized]
                if memory.importance > existing.importance:
                    existing.importance = memory.importance
                    existing.access_count = max(existing.access_count, memory.access_count)
                    existing.tags = list(set(existing.tags + memory.tags))
                    existing.updated_at = time.time()
                    self.storage.save_memory(existing)
                    self.storage.delete_memory(memory.memory_id)
                    merged_count += 1
                else:
                    self.storage.delete_memory(memory.memory_id)
                    removed_count += 1
            else:
                seen_content[normalized] = memory

        if merged_count > 0 or removed_count > 0:
            self.search_engine.mark_dirty()

        return {
            "merged": merged_count,
            "removed": removed_count,
            "remaining": len(seen_content),
        }

    def promote(self, memory_id: str) -> Optional[Memory]:
        """Manually promote a memory to a higher tier."""
        memory = self.storage.load_memory(memory_id)
        if not memory:
            return None

        tier_order = [MemoryTier.ARCHIVED, MemoryTier.LONG_TERM,
                      MemoryTier.SHORT_TERM, MemoryTier.WORKING]
        current_idx = tier_order.index(memory.tier)

        if current_idx < len(tier_order) - 1:
            memory.tier = tier_order[current_idx + 1]
            memory.importance = min(1.0, memory.importance + 0.1)
            memory.updated_at = time.time()
            self.storage.save_memory(memory)

        return memory

    def demote(self, memory_id: str) -> Optional[Memory]:
        """Manually demote a memory to a lower tier."""
        memory = self.storage.load_memory(memory_id)
        if not memory:
            return None

        tier_order = [MemoryTier.ARCHIVED, MemoryTier.LONG_TERM,
                      MemoryTier.SHORT_TERM, MemoryTier.WORKING]
        current_idx = tier_order.index(memory.tier)

        if current_idx > 0:
            memory.tier = tier_order[current_idx - 1]
            memory.importance = max(0.0, memory.importance - 0.1)
            memory.updated_at = time.time()
            self.storage.save_memory(memory)

        return memory

    # --- Snapshots ---

    def create_snapshot(self, label: str = "") -> MemorySnapshot:
        """Create a point-in-time snapshot of memory state."""
        memories = self.storage.get_all_memories()
        tier_dist = {}
        total_importance = 0.0

        for m in memories:
            tier_dist[m.tier.value] = tier_dist.get(m.tier.value, 0) + 1
            total_importance += m.importance

        snapshot = MemorySnapshot(
            session_id=self._current_session.session_id if self._current_session else "",
            memory_count=len(memories),
            tier_distribution=tier_dist,
            total_importance=total_importance,
            metadata={"label": label} if label else {},
        )

        self.storage.save_snapshot(snapshot)
        return snapshot

    # --- Statistics ---

    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive vault statistics."""
        return self.storage.get_stats()

    def get_vault_path(self) -> str:
        """Get the vault directory path."""
        return self.storage.get_vault_path()

    # --- Export/Import ---

    def export_data(self, output_path: str, format: str = "json") -> str:
        """Export all vault data."""
        return self.storage.export_vault(output_path, format)

    def import_data(self, input_path: str) -> int:
        """Import memories from a file."""
        count = self.storage.import_vault(input_path)
        if count > 0:
            self.search_engine.mark_dirty()
        return count
