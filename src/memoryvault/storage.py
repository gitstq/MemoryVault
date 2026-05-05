#!/usr/bin/env python3
"""
Storage engine for MemoryVault.

Handles persistence of memories, sessions, and snapshots using JSON files.
"""

import json
import os
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from .models import Memory, Session, MemorySnapshot, MemoryTier


class StorageEngine:
    """File-based storage engine for memory persistence."""

    def __init__(self, vault_dir: str = "~/.memoryvault"):
        self.vault_dir = Path(vault_dir).expanduser()
        self._ensure_structure()

    def _ensure_structure(self):
        """Create vault directory structure."""
        dirs = [
            self.vault_dir,
            self.vault_dir / "memories",
            self.vault_dir / "sessions",
            self.vault_dir / "snapshots",
            self.vault_dir / "exports",
            self.vault_dir / "config",
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)

        # Initialize index if not exists
        index_path = self.vault_dir / "index.json"
        if not index_path.exists():
            self._write_json(index_path, {
                "version": "1.0.0",
                "total_memories": 0,
                "total_sessions": 0,
                "created_at": self._now(),
            })

    @staticmethod
    def _now() -> float:
        import time
        return time.time()

    @staticmethod
    def _write_json(path: Path, data: Any):
        """Write data to JSON file atomically."""
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        tmp.replace(path)

    @staticmethod
    def _read_json(path: Path) -> Any:
        """Read data from JSON file."""
        if not path.exists():
            return None
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    # --- Memory Operations ---

    def save_memory(self, memory: Memory):
        """Save a single memory to storage."""
        path = self.vault_dir / "memories" / f"{memory.memory_id}.json"
        self._write_json(path, memory.to_dict())
        self._update_index()

    def load_memory(self, memory_id: str) -> Optional[Memory]:
        """Load a single memory by ID."""
        path = self.vault_dir / "memories" / f"{memory_id}.json"
        data = self._read_json(path)
        if data:
            return Memory.from_dict(data)
        return None

    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory by ID."""
        path = self.vault_dir / "memories" / f"{memory_id}.json"
        if path.exists():
            path.unlink()
            self._update_index()
            return True
        return False

    def list_memories(self, tier: Optional[MemoryTier] = None,
                      session_id: Optional[str] = None,
                      tag: Optional[str] = None,
                      limit: int = 100) -> List[Memory]:
        """List memories with optional filters."""
        memories = []
        mem_dir = self.vault_dir / "memories"

        if not mem_dir.exists():
            return memories

        for f in sorted(mem_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
            if len(memories) >= limit:
                break
            data = self._read_json(f)
            if not data:
                continue
            if tier and data.get("tier") != tier.value:
                continue
            if session_id and data.get("session_id") != session_id:
                continue
            if tag and tag not in data.get("tags", []):
                continue
            memories.append(Memory.from_dict(data))

        return memories

    def get_all_memories(self) -> List[Memory]:
        """Get all memories without filtering."""
        return self.list_memories(limit=10000)

    def count_memories(self) -> int:
        """Count total memories in storage."""
        mem_dir = self.vault_dir / "memories"
        return len(list(mem_dir.glob("*.json"))) if mem_dir.exists() else 0

    # --- Session Operations ---

    def save_session(self, session: Session):
        """Save a session to storage."""
        path = self.vault_dir / "sessions" / f"{session.session_id}.json"
        self._write_json(path, session.to_dict())
        self._update_index()

    def load_session(self, session_id: str) -> Optional[Session]:
        """Load a session by ID."""
        path = self.vault_dir / "sessions" / f"{session_id}.json"
        data = self._read_json(path)
        if data:
            return Session.from_dict(data)
        return None

    def list_sessions(self, active_only: bool = False) -> List[Session]:
        """List all sessions."""
        sessions = []
        sess_dir = self.vault_dir / "sessions"

        if not sess_dir.exists():
            return sessions

        for f in sorted(sess_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
            data = self._read_json(f)
            if not data:
                continue
            if active_only and not data.get("is_active", True):
                continue
            sessions.append(Session.from_dict(data))

        return sessions

    def delete_session(self, session_id: str) -> bool:
        """Delete a session and its associated memories."""
        # Delete session file
        sess_path = self.vault_dir / "sessions" / f"{session_id}.json"
        deleted = False
        if sess_path.exists():
            sess_path.unlink()
            deleted = True

        # Delete associated memories
        for mem in self.list_memories(session_id=session_id, limit=10000):
            self.delete_memory(mem.memory_id)

        self._update_index()
        return deleted

    # --- Snapshot Operations ---

    def save_snapshot(self, snapshot: MemorySnapshot):
        """Save a memory snapshot."""
        path = self.vault_dir / "snapshots" / f"{snapshot.snapshot_id}.json"
        self._write_json(path, snapshot.to_dict())

    def list_snapshots(self, session_id: Optional[str] = None) -> List[MemorySnapshot]:
        """List snapshots."""
        snapshots = []
        snap_dir = self.vault_dir / "snapshots"

        if not snap_dir.exists():
            return snapshots

        for f in sorted(snap_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
            data = self._read_json(f)
            if not data:
                continue
            if session_id and data.get("session_id") != session_id:
                continue
            snapshots.append(MemorySnapshot.from_dict(data))

        return snapshots

    # --- Index Operations ---

    def _update_index(self):
        """Update the vault index file."""
        index_path = self.vault_dir / "index.json"
        index = self._read_json(index_path) or {}
        index.update({
            "total_memories": self.count_memories(),
            "total_sessions": len(self.list_sessions()),
            "updated_at": self._now(),
        })
        self._write_json(index_path, index)

    def get_stats(self) -> Dict[str, Any]:
        """Get vault statistics."""
        memories = self.get_all_memories()
        sessions = self.list_sessions()

        tier_dist = {}
        type_dist = {}
        tag_dist = {}

        for m in memories:
            tier_dist[m.tier.value] = tier_dist.get(m.tier.value, 0) + 1
            type_dist[m.memory_type.value] = type_dist.get(m.memory_type.value, 0) + 1
            for t in m.tags:
                tag_dist[t] = tag_dist.get(t, 0) + 1

        return {
            "total_memories": len(memories),
            "total_sessions": len(sessions),
            "active_sessions": len([s for s in sessions if s.is_active]),
            "tier_distribution": tier_dist,
            "type_distribution": type_dist,
            "top_tags": sorted(tag_dist.items(), key=lambda x: x[1], reverse=True)[:20],
            "avg_importance": sum(m.importance for m in memories) / max(len(memories), 1),
            "total_accesses": sum(m.access_count for m in memories),
        }

    # --- Export/Import ---

    def export_vault(self, output_path: str, format: str = "json"):
        """Export all vault data."""
        data = {
            "memories": [m.to_dict() for m in self.get_all_memories()],
            "sessions": [s.to_dict() for s in self.list_sessions()],
            "stats": self.get_stats(),
            "exported_at": self._now(),
        }

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        if format == "json":
            self._write_json(output.with_suffix(".json"), data)
        elif format == "markdown":
            self._export_markdown(data, output.with_suffix(".md"))

        return str(output)

    def _export_markdown(self, data: Dict, path: Path):
        """Export vault data as Markdown."""
        lines = [
            "# MemoryVault Export",
            f"\n**Exported at**: {self._format_time(data['exported_at'])}",
            f"**Total Memories**: {data['stats']['total_memories']}",
            f"**Total Sessions**: {data['stats']['total_sessions']}",
            "\n---\n",
            "## Memories\n",
        ]

        for m in data["memories"]:
            lines.append(f"### [{m['memory_id']}] {m['memory_type'].upper()}")
            lines.append(f"- **Content**: {m['content']}")
            lines.append(f"- **Tier**: {m['tier']} | **Importance**: {m['importance']:.2f}")
            lines.append(f"- **Tags**: {', '.join(m['tags']) or 'None'}")
            lines.append(f"- **Access Count**: {m['access_count']}")
            lines.append(f"- **Created**: {self._format_time(m['created_at'])}")
            lines.append("")

        lines.append("\n---\n## Sessions\n")
        for s in data["sessions"]:
            lines.append(f"### {s['name']} ({s['session_id']})")
            lines.append(f"- **Agent**: {s['agent_name']} | **Active**: {s['is_active']}")
            lines.append(f"- **Memories**: {s['memory_count']}")
            lines.append("")

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    @staticmethod
    def _format_time(ts: float) -> str:
        """Format timestamp to readable string."""
        import datetime
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")

    def import_vault(self, input_path: str) -> int:
        """Import memories from a JSON export file."""
        path = Path(input_path)
        data = self._read_json(path)
        if not data or "memories" not in data:
            return 0

        count = 0
        for m_data in data["memories"]:
            memory = Memory.from_dict(m_data)
            self.save_memory(memory)
            count += 1

        for s_data in data.get("sessions", []):
            session = Session.from_dict(s_data)
            self.save_session(session)

        return count

    def clear_vault(self, confirm: bool = False):
        """Clear all vault data."""
        if not confirm:
            raise ValueError("Must confirm vault clearing with confirm=True")

        for subdir in ["memories", "sessions", "snapshots", "exports"]:
            d = self.vault_dir / subdir
            if d.exists():
                shutil.rmtree(d)
                d.mkdir()

        self._update_index()

    def get_vault_path(self) -> str:
        """Get the vault directory path."""
        return str(self.vault_dir)
