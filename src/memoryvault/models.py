#!/usr/bin/env python3
"""
Memory models for MemoryVault.

Defines the core data structures for memories, sessions, and memory tiers.
"""

import json
import time
import hashlib
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any
from enum import Enum


class MemoryTier(Enum):
    """Memory tier classification based on importance and recency."""
    WORKING = "working"      # Active context, highest priority
    SHORT_TERM = "short_term"  # Recent interactions, medium priority
    LONG_TERM = "long_term"    # Archived knowledge, lower priority
    ARCHIVED = "archived"      # Rarely accessed, lowest priority


class MemoryType(Enum):
    """Type of memory content."""
    FACT = "fact"              # Factual information
    PREFERENCE = "preference"  # User preferences/settings
    CONTEXT = "context"        # Conversation context
    DECISION = "decision"      # Decisions made
    ERROR = "error"            # Error patterns/solutions
    SKILL = "skill"            # Learned skills/patterns


@dataclass
class Memory:
    """Core memory unit with metadata and scoring."""
    content: str
    memory_type: MemoryType = MemoryType.FACT
    tier: MemoryTier = MemoryTier.SHORT_TERM
    importance: float = 0.5
    access_count: int = 0
    tags: List[str] = field(default_factory=list)
    session_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    last_accessed: float = field(default_factory=time.time)
    memory_id: str = ""

    def __post_init__(self):
        if not self.memory_id:
            raw = f"{self.content}{self.created_at}"
            self.memory_id = hashlib.sha256(raw.encode()).hexdigest()[:16]
        # Clamp importance to valid range
        self.importance = max(0.0, min(1.0, self.importance))

    def access(self):
        """Record an access event, boosting importance."""
        self.access_count += 1
        self.last_accessed = time.time()
        self.updated_at = time.time()
        # Boost importance slightly on each access
        self.importance = min(1.0, self.importance + 0.02)

    def decay(self, rate: float = 0.01):
        """Apply time-based decay to importance score."""
        hours_since_access = (time.time() - self.last_accessed) / 3600
        decay_factor = max(0.1, 1.0 - (hours_since_access * rate))
        self.importance = max(0.05, self.importance * decay_factor)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize memory to dictionary."""
        data = asdict(self)
        data["memory_type"] = self.memory_type.value
        data["tier"] = self.tier.value
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Memory":
        """Deserialize memory from dictionary."""
        data = data.copy()
        data["memory_type"] = MemoryType(data.get("memory_type", "fact"))
        data["tier"] = MemoryTier(data.get("tier", "short_term"))
        return cls(**data)

    def effective_score(self) -> float:
        """Calculate effective relevance score combining importance and recency."""
        recency = max(0.0, 1.0 - (time.time() - self.last_accessed) / 86400)
        return (self.importance * 0.7) + (recency * 0.2) + (min(self.access_count / 10, 1.0) * 0.1)


@dataclass
class Session:
    """A conversation session with associated memories."""
    session_id: str = ""
    name: str = ""
    agent_name: str = "default"
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    memory_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    is_active: bool = True

    def __post_init__(self):
        if not self.session_id:
            self.session_id = hashlib.sha256(
                f"{self.name}{self.created_at}".encode()
            ).hexdigest()[:12]

    def touch(self):
        """Update the session timestamp."""
        self.updated_at = time.time()

    def to_dict(self) -> Dict[str, Any]:
        """Serialize session to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Session":
        """Deserialize session from dictionary."""
        return cls(**data)


@dataclass
class MemorySnapshot:
    """A point-in-time snapshot of memory state."""
    snapshot_id: str = ""
    session_id: str = ""
    created_at: float = field(default_factory=time.time)
    memory_count: int = 0
    tier_distribution: Dict[str, int] = field(default_factory=dict)
    total_importance: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.snapshot_id:
            self.snapshot_id = hashlib.sha256(
                f"{self.session_id}{self.created_at}".encode()
            ).hexdigest()[:12]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemorySnapshot":
        return cls(**data)
