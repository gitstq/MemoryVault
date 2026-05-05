#!/usr/bin/env python3
"""
MemoryVault CLI - Command-line interface for the memory management engine.

Usage:
    mvault remember "content" [--type TYPE] [--importance N] [--tags tag1,tag2]
    mvault recall <memory_id>
    mvault forget <memory_id>
    mvault search <query> [--limit N] [--threshold N]
    mvault context <query> [--max-tokens N]
    mvault session create <name> [--agent NAME]
    mvault session list [--active]
    mvault session switch <session_id>
    mvault session close [session_id]
    mvault stats [--format FORMAT]
    mvault list [--tier TIER] [--type TYPE] [--limit N] [--tags TAG]
    mvault promote <memory_id>
    mvault demote <memory_id>
    mvault decay
    mvault consolidate [--tier TIER]
    mvault snapshot [--label LABEL]
    mvault export <output_path> [--format FORMAT]
    mvault import <input_path>
    mvault similar <memory_id> [--limit N]
    mvault info
"""

import sys
import argparse
import json
from typing import List, Optional

from .models import MemoryType, MemoryTier
from .engine import MemoryEngine
from .reports import ReportGenerator


class CLI:
    """MemoryVault command-line interface."""

    def __init__(self):
        self.engine = MemoryEngine()
        self.reporter = ReportGenerator(self.engine)

    def run(self, args: Optional[List[str]] = None):
        """Main CLI entry point."""
        parser = self._build_parser()
        parsed = parser.parse_args(args)

        if not hasattr(parsed, "func"):
            parser.print_help()
            return

        try:
            parsed.func(parsed)
        except KeyboardInterrupt:
            print("\n⚠️  Operation cancelled.")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ Error: {e}", file=sys.stderr)
            sys.exit(1)

    def _build_parser(self) -> argparse.ArgumentParser:
        """Build the argument parser."""
        parser = argparse.ArgumentParser(
            prog="mvault",
            description="🧠 MemoryVault - Lightweight AI Agent Memory & Context Management Engine",
            epilog="Zero dependencies | Python 3.8+ | Multi-tier memory management",
        )
        parser.add_argument("-v", "--version", action="version",
                            version=f"MemoryVault v{self.engine.__module__.split('.')[0] and '1.0.0'}")

        sub = parser.add_subparsers(dest="command", help="Available commands")

        # remember
        p = sub.add_parser("remember", help="💾 Store a new memory",
                           aliases=["add", "store"])
        p.add_argument("content", help="Memory content to store")
        p.add_argument("--type", "-t", choices=[e.value for e in MemoryType],
                       default="fact", help="Memory type (default: fact)")
        p.add_argument("--importance", "-i", type=float, default=0.5,
                       help="Importance score 0.0-1.0 (default: 0.5)")
        p.add_argument("--tags", help="Comma-separated tags")
        p.set_defaults(func=self._cmd_remember)

        # recall
        p = sub.add_parser("recall", help="🔍 Recall a specific memory",
                           aliases=["get"])
        p.add_argument("memory_id", help="Memory ID to recall")
        p.set_defaults(func=self._cmd_recall)

        # forget
        p = sub.add_parser("forget", help="🗑️ Delete a memory",
                           aliases=["delete", "remove"])
        p.add_argument("memory_id", help="Memory ID to delete")
        p.set_defaults(func=self._cmd_forget)

        # search
        p = sub.add_parser("search", help="🔎 Search memories")
        p.add_argument("query", help="Search query")
        p.add_argument("--limit", "-n", type=int, default=10, help="Max results")
        p.add_argument("--threshold", type=float, default=0.0,
                       help="Minimum similarity threshold")
        p.set_defaults(func=self._cmd_search)

        # context
        p = sub.add_parser("context", help="📋 Get context for AI agent")
        p.add_argument("query", help="Context query")
        p.add_argument("--max-tokens", type=int, default=2000,
                       help="Max token budget (default: 2000)")
        p.set_defaults(func=self._cmd_context)

        # session
        sess = sub.add_parser("session", help="📂 Session management")
        sess_sub = sess.add_subparsers(dest="session_cmd")

        p = sess_sub.add_parser("create", help="Create new session")
        p.add_argument("name", help="Session name")
        p.add_argument("--agent", default="default", help="Agent name")
        p.set_defaults(func=self._cmd_session_create)

        p = sess_sub.add_parser("list", help="List sessions")
        p.add_argument("--active", action="store_true", help="Active only")
        p.set_defaults(func=self._cmd_session_list)

        p = sess_sub.add_parser("switch", help="Switch session")
        p.add_argument("session_id", help="Session ID")
        p.set_defaults(func=self._cmd_session_switch)

        p = sess_sub.add_parser("close", help="Close session")
        p.add_argument("session_id", nargs="?", help="Session ID (optional)")
        p.set_defaults(func=self._cmd_session_close)

        # stats
        p = sub.add_parser("stats", help="📊 Vault statistics")
        p.add_argument("--format", "-f", choices=["json", "markdown", "html"],
                       default="markdown", help="Output format")
        p.set_defaults(func=self._cmd_stats)

        # list
        p = sub.add_parser("list", help="📋 List memories",
                           aliases=["ls"])
        p.add_argument("--tier", choices=[e.value for e in MemoryTier],
                       help="Filter by tier")
        p.add_argument("--type", choices=[e.value for e in MemoryType],
                       help="Filter by type")
        p.add_argument("--limit", "-n", type=int, default=20, help="Max results")
        p.add_argument("--tags", help="Filter by tag")
        p.set_defaults(func=self._cmd_list)

        # promote
        p = sub.add_parser("promote", help="⬆️ Promote memory tier")
        p.add_argument("memory_id", help="Memory ID")
        p.set_defaults(func=self._cmd_promote)

        # demote
        p = sub.add_parser("demote", help="⬇️ Demote memory tier")
        p.add_argument("memory_id", help="Memory ID")
        p.set_defaults(func=self._cmd_demote)

        # decay
        p = sub.add_parser("decay", help="⏰ Apply time-based decay")
        p.set_defaults(func=self._cmd_decay)

        # consolidate
        p = sub.add_parser("consolidate", help="🔄 Consolidate memories")
        p.add_argument("--tier", choices=[e.value for e in MemoryTier],
                       help="Target tier")
        p.set_defaults(func=self._cmd_consolidate)

        # snapshot
        p = sub.add_parser("snapshot", help="📸 Create memory snapshot")
        p.add_argument("--label", default="", help="Snapshot label")
        p.set_defaults(func=self._cmd_snapshot)

        # export
        p = sub.add_parser("export", help="📤 Export vault data")
        p.add_argument("output", help="Output file path")
        p.add_argument("--format", "-f", choices=["json", "markdown"],
                       default="json", help="Export format")
        p.set_defaults(func=self._cmd_export)

        # import
        p = sub.add_parser("import", help="📥 Import vault data")
        p.add_argument("input", help="Input file path")
        p.set_defaults(func=self._cmd_import)

        # similar
        p = sub.add_parser("similar", help="🔗 Find similar memories")
        p.add_argument("memory_id", help="Memory ID")
        p.add_argument("--limit", "-n", type=int, default=5, help="Max results")
        p.set_defaults(func=self._cmd_similar)

        # info
        p = sub.add_parser("info", help="ℹ️ Vault information")
        p.set_defaults(func=self._cmd_info)

        return parser

    # --- Command Handlers ---

    def _cmd_remember(self, args):
        tags = [t.strip() for t in args.tags.split(",")] if args.tags else []
        memory = self.engine.remember(
            content=args.content,
            memory_type=MemoryType(args.type),
            importance=args.importance,
            tags=tags,
        )
        tier_e = {"working": "🔥", "short_term": "⚡", "long_term": "📚", "archived": "📦"}
        print(f"✅ Memory stored successfully!")
        print(f"   🆔 ID: {memory.memory_id}")
        print(f"   📊 Tier: {tier_e.get(memory.tier.value, '📌')} {memory.tier.value}")
        print(f"   📈 Importance: {memory.importance:.3f}")
        if tags:
            print(f"   🏷️  Tags: {', '.join(tags)}")

    def _cmd_recall(self, args):
        memory = self.engine.recall(args.memory_id)
        if not memory:
            print(f"❌ Memory '{args.memory_id}' not found.")
            return
        print(f"🧠 {memory.content}")
        print(f"   📊 Tier: {memory.tier.value} | Type: {memory.memory_type.value}")
        print(f"   📈 Importance: {memory.importance:.3f} | Score: {memory.effective_score():.3f}")
        print(f"   🔢 Accesses: {memory.access_count}")

    def _cmd_forget(self, args):
        if self.engine.forget(args.memory_id):
            print(f"🗑️  Memory '{args.memory_id}' deleted.")
        else:
            print(f"❌ Memory '{args.memory_id}' not found.")

    def _cmd_search(self, args):
        results = self.engine.search(args.query, limit=args.limit,
                                     threshold=args.threshold)
        if not results:
            print(f"🔍 No memories found for '{args.query}'")
            return
        print(f"🔍 Found {len(results)} memories for '{args.query}':\n")
        for memory, score in results:
            bar_len = int(score * 20)
            bar = "█" * bar_len + "░" * (20 - bar_len)
            print(f"  [{score:.3f}] {bar} {memory.content[:60]}")
            print(f"          🆔 {memory.memory_id} | {memory.tier.value} | {memory.memory_type.value}")
            if memory.tags:
                print(f"          🏷️  {', '.join(memory.tags)}")
            print()

    def _cmd_context(self, args):
        context = self.engine.get_context(args.query, max_tokens=args.max_tokens)
        if not context:
            print("📋 No relevant context found.")
            return
        print("📋 Relevant context:\n")
        print(context)
        print(f"\n---\n📊 Context tokens: ~{len(context) // 4}")

    def _cmd_session_create(self, args):
        session = self.engine.create_session(name=args.name, agent_name=args.agent)
        print(f"📂 Session created!")
        print(f"   🆔 ID: {session.session_id}")
        print(f"   📝 Name: {session.name}")
        print(f"   🤖 Agent: {session.agent_name}")

    def _cmd_session_list(self, args):
        sessions = self.engine.list_sessions(active_only=args.active)
        if not sessions:
            print("📂 No sessions found.")
            return
        print(f"📂 Sessions ({len(sessions)}):\n")
        for s in sessions:
            status = "🟢" if s.is_active else "🔴"
            current = " ⬅️ current" if (self.engine.get_current_session() and
                                         self.engine.get_current_session().session_id == s.session_id) else ""
            print(f"  {status} {s.session_id} | {s.name or 'unnamed'} | "
                  f"Agent: {s.agent_name} | Memories: {s.memory_count}{current}")

    def _cmd_session_switch(self, args):
        session = self.engine.switch_session(args.session_id)
        if session:
            print(f"✅ Switched to session: {session.name or session.session_id}")
        else:
            print(f"❌ Session '{args.session_id}' not found.")

    def _cmd_session_close(self, args):
        sid = args.session_id
        if self.engine.close_session(sid):
            print(f"🔴 Session closed.")
        else:
            print(f"❌ Session not found.")

    def _cmd_stats(self, args):
        report = self.reporter.generate_stats_report(format=args.format)
        print(report)

    def _cmd_list(self, args):
        tier = MemoryTier(args.tier) if args.tier else None
        memories = self.engine.storage.list_memories(
            tier=tier, tag=args.tags, limit=args.limit
        )
        if not memories:
            print("📋 No memories found.")
            return

        tier_e = {"working": "🔥", "short_term": "⚡", "long_term": "📚", "archived": "📦"}
        type_e = {"fact": "💡", "preference": "⚙️", "context": "💬",
                  "decision": "✅", "error": "❌", "skill": "🎯"}

        print(f"📋 Memories ({len(memories)}):\n")
        for m in memories:
            te = tier_e.get(m.tier.value, "📌")
            me = type_e.get(m.memory_type.value, "📌")
            print(f"  {te} {me} [{m.importance:.2f}] {m.content[:70]}")
            print(f"     🆔 {m.memory_id} | Accesses: {m.access_count}")
            if m.tags:
                print(f"     🏷️  {', '.join(m.tags)}")
            print()

    def _cmd_promote(self, args):
        memory = self.engine.promote(args.memory_id)
        if memory:
            print(f"⬆️  Promoted to: {memory.tier.value} (importance: {memory.importance:.3f})")
        else:
            print(f"❌ Memory '{args.memory_id}' not found.")

    def _cmd_demote(self, args):
        memory = self.engine.demote(args.memory_id)
        if memory:
            print(f"⬇️  Demoted to: {memory.tier.value} (importance: {memory.importance:.3f})")
        else:
            print(f"❌ Memory '{args.memory_id}' not found.")

    def _cmd_decay(self, args):
        count = self.engine.apply_decay()
        print(f"⏰ Decay applied to {count} memories.")

    def _cmd_consolidate(self, args):
        tier = MemoryTier(args.tier) if args.tier else None
        result = self.engine.consolidate(tier=tier)
        print(f"🔄 Consolidation complete:")
        print(f"   ✅ Merged: {result['merged']}")
        print(f"   🗑️  Removed: {result['removed']}")
        print(f"   📋 Remaining: {result['remaining']}")

    def _cmd_snapshot(self, args):
        snapshot = self.engine.create_snapshot(label=args.label)
        print(f"📸 Snapshot created!")
        print(f"   🆔 ID: {snapshot.snapshot_id}")
        print(f"   📊 Memories: {snapshot.memory_count}")
        print(f"   📈 Total Importance: {snapshot.total_importance:.3f}")
        for tier, count in snapshot.tier_distribution.items():
            print(f"   {tier}: {count}")

    def _cmd_export(self, args):
        path = self.engine.export_data(args.output, format=args.format)
        print(f"📤 Data exported to: {path}")

    def _cmd_import(self, args):
        count = self.engine.import_data(args.input)
        print(f"📥 Imported {count} memories.")

    def _cmd_similar(self, args):
        results = self.engine.find_similar(args.memory_id, limit=args.limit)
        if not results:
            print("🔗 No similar memories found.")
            return
        print(f"🔗 Similar memories:\n")
        for memory, score in results:
            print(f"  [{score:.3f}] {memory.content[:60]}")
            print(f"          🆔 {memory.memory_id}")

    def _cmd_info(self, args):
        stats = self.engine.get_stats()
        session = self.engine.get_current_session()
        print("🧠 MemoryVault Information")
        print(f"   📁 Vault: {self.engine.get_vault_path()}")
        print(f"   📊 Memories: {stats['total_memories']}")
        print(f"   📂 Sessions: {stats['total_sessions']}")
        if session:
            print(f"   🎯 Current: {session.name or session.session_id}")


def main():
    """CLI entry point."""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
