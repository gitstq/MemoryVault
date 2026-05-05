#!/usr/bin/env python3
"""
Report generator for MemoryVault.

Generates multi-format reports: JSON, Markdown, and HTML.
"""

import json
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from .models import Memory, Session, MemoryTier, MemoryType


class ReportGenerator:
    """Generate formatted reports from vault data."""

    def __init__(self, engine):
        self.engine = engine

    @staticmethod
    def _format_time(ts: float) -> str:
        """Format timestamp to readable string."""
        import datetime
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def _format_duration(seconds: float) -> str:
        """Format duration in human-readable form."""
        if seconds < 60:
            return f"{seconds:.0f}s"
        elif seconds < 3600:
            return f"{seconds / 60:.1f}m"
        elif seconds < 86400:
            return f"{seconds / 3600:.1f}h"
        else:
            return f"{seconds / 86400:.1f}d"

    @staticmethod
    def _importance_bar(value: float, width: int = 20) -> str:
        """Create a visual importance bar."""
        filled = int(value * width)
        empty = width - filled
        return "█" * filled + "░" * empty

    @staticmethod
    def _tier_emoji(tier: str) -> str:
        """Get emoji for memory tier."""
        emojis = {
            "working": "🔥",
            "short_term": "⚡",
            "long_term": "📚",
            "archived": "📦",
        }
        return emojis.get(tier, "📌")

    @staticmethod
    def _type_emoji(mem_type: str) -> str:
        """Get emoji for memory type."""
        emojis = {
            "fact": "💡",
            "preference": "⚙️",
            "context": "💬",
            "decision": "✅",
            "error": "❌",
            "skill": "🎯",
        }
        return emojis.get(mem_type, "📌")

    def generate_stats_report(self, format: str = "markdown") -> str:
        """Generate a statistics report."""
        stats = self.engine.get_stats()
        sessions = self.engine.list_sessions()

        if format == "json":
            return json.dumps(stats, indent=2, ensure_ascii=False)

        elif format == "markdown":
            return self._stats_markdown(stats, sessions)

        elif format == "html":
            return self._stats_html(stats, sessions)

        return str(stats)

    def _stats_markdown(self, stats: Dict, sessions: List[Session]) -> str:
        """Generate markdown statistics report."""
        lines = [
            "# 🧠 MemoryVault Statistics Report",
            f"\n> Generated at: {self._format_time(time.time())}\n",
            "## 📊 Overview\n",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| **Total Memories** | {stats['total_memories']} |",
            f"| **Total Sessions** | {stats['total_sessions']} |",
            f"| **Active Sessions** | {stats['active_sessions']} |",
            f"| **Avg Importance** | {stats['avg_importance']:.3f} |",
            f"| **Total Accesses** | {stats['total_accesses']} |",
            "\n## 🏗️ Tier Distribution\n",
            "| Tier | Count | Visual |",
            "|------|-------|--------|",
        ]

        total = max(stats['total_memories'], 1)
        for tier, count in sorted(stats.get('tier_distribution', {}).items()):
            emoji = self._tier_emoji(tier)
            bar_len = int(count / total * 30)
            bar = "█" * bar_len + "░" * (30 - bar_len)
            lines.append(f"| {emoji} {tier.replace('_', ' ').title()} | {count} | {bar} |")

        lines.append("\n## 📋 Type Distribution\n")
        lines.append("| Type | Count |")
        lines.append("|------|-------|")
        for mtype, count in sorted(stats.get('type_distribution', {}).items()):
            emoji = self._type_emoji(mtype)
            lines.append(f"| {emoji} {mtype.title()} | {count} |")

        if stats.get('top_tags'):
            lines.append("\n## 🏷️ Top Tags\n")
            lines.append("| Tag | Count |")
            lines.append("|-----|-------|")
            for tag, count in stats['top_tags'][:15]:
                lines.append(f"| `{tag}` | {count} |")

        if sessions:
            lines.append("\n## 📂 Sessions\n")
            lines.append("| Name | Agent | Memories | Status | Last Updated |")
            lines.append("|------|-------|----------|--------|-------------|")
            for s in sessions[:20]:
                status = "🟢 Active" if s.is_active else "🔴 Closed"
                lines.append(
                    f"| {s.name or s.session_id} | {s.agent_name} | "
                    f"{s.memory_count} | {status} | {self._format_time(s.updated_at)} |"
                )

        return "\n".join(lines)

    def _stats_html(self, stats: Dict, sessions: List[Session]) -> str:
        """Generate HTML statistics report."""
        tier_colors = {
            "working": "#ef4444",
            "short_term": "#f59e0b",
            "long_term": "#3b82f6",
            "archived": "#6b7280",
        }

        tier_rows = ""
        total = max(stats['total_memories'], 1)
        for tier, count in sorted(stats.get('tier_distribution', {}).items()):
            pct = count / total * 100
            color = tier_colors.get(tier, "#6b7280")
            tier_rows += f"""
            <tr>
                <td><span style="color:{color}">●</span> {tier.replace('_', ' ').title()}</td>
                <td>{count}</td>
                <td>
                    <div style="background:#e5e7eb;border-radius:4px;height:20px;overflow:hidden">
                        <div style="background:{color};height:100%;width:{pct:.1f}%"></div>
                    </div>
                </td>
                <td>{pct:.1f}%</td>
            </tr>"""

        session_rows = ""
        for s in sessions[:20]:
            status_color = "#22c55e" if s.is_active else "#ef4444"
            status_text = "Active" if s.is_active else "Closed"
            session_rows += f"""
            <tr>
                <td>{s.name or s.session_id}</td>
                <td>{s.agent_name}</td>
                <td>{s.memory_count}</td>
                <td><span style="color:{status_color}">●</span> {status_text}</td>
                <td>{self._format_time(s.updated_at)}</td>
            </tr>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MemoryVault Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                background: #f8fafc; color: #1e293b; padding: 2rem; }}
        .container {{ max-width: 900px; margin: 0 auto; }}
        h1 {{ font-size: 1.8rem; margin-bottom: 0.5rem; }}
        .timestamp {{ color: #64748b; margin-bottom: 2rem; }}
        .card {{ background: white; border-radius: 12px; padding: 1.5rem;
                 margin-bottom: 1.5rem; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
        .card h2 {{ font-size: 1.2rem; margin-bottom: 1rem; }}
        .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
                    gap: 1rem; }}
        .metric {{ text-align: center; padding: 1rem; background: #f1f5f9; border-radius: 8px; }}
        .metric .value {{ font-size: 1.8rem; font-weight: 700; color: #3b82f6; }}
        .metric .label {{ font-size: 0.85rem; color: #64748b; margin-top: 0.25rem; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 0.75rem 1rem; text-align: left; border-bottom: 1px solid #e2e8f0; }}
        th {{ font-weight: 600; color: #475569; font-size: 0.85rem; text-transform: uppercase; }}
        tr:hover {{ background: #f8fafc; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🧠 MemoryVault Report</h1>
        <p class="timestamp">Generated: {self._format_time(time.time())}</p>

        <div class="card">
            <h2>📊 Overview</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{stats['total_memories']}</div>
                    <div class="label">Total Memories</div>
                </div>
                <div class="metric">
                    <div class="value">{stats['total_sessions']}</div>
                    <div class="label">Total Sessions</div>
                </div>
                <div class="metric">
                    <div class="value">{stats['active_sessions']}</div>
                    <div class="label">Active Sessions</div>
                </div>
                <div class="metric">
                    <div class="value">{stats['avg_importance']:.2f}</div>
                    <div class="label">Avg Importance</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>🏗️ Tier Distribution</h2>
            <table>
                <thead><tr><th>Tier</th><th>Count</th><th>Distribution</th><th>Percentage</th></tr></thead>
                <tbody>{tier_rows}</tbody>
            </table>
        </div>

        {"<div class='card'><h2>📂 Sessions</h2><table><thead><tr><th>Name</th><th>Agent</th><th>Memories</th><th>Status</th><th>Updated</th></tr></thead><tbody>" + session_rows + "</tbody></table></div>" if sessions else ""}
    </div>
</body>
</html>"""
        return html

    def generate_memory_report(self, memories: List[Memory],
                               format: str = "markdown") -> str:
        """Generate a detailed report for specific memories."""
        if format == "json":
            return json.dumps([m.to_dict() for m in memories], indent=2, ensure_ascii=False)

        elif format == "markdown":
            lines = [
                f"# 🧠 Memory Details ({len(memories)} memories)\n",
            ]
            for m in memories:
                tier_e = self._tier_emoji(m.tier.value)
                type_e = self._type_emoji(m.memory_type.value)
                bar = self._importance_bar(m.importance)
                lines.extend([
                    f"## {tier_e} {m.content[:80]}{'...' if len(m.content) > 80 else ''}",
                    f"",
                    f"| Property | Value |",
                    f"|----------|-------|",
                    f"| **ID** | `{m.memory_id}` |",
                    f"| **Type** | {type_e} {m.memory_type.value} |",
                    f"| **Tier** | {tier_e} {m.tier.value} |",
                    f"| **Importance** | {m.importance:.3f} {bar} |",
                    f"| **Access Count** | {m.access_count} |",
                    f"| **Effective Score** | {m.effective_score():.3f} |",
                    f"| **Tags** | {', '.join(f'`{t}`' for t in m.tags) or 'None'} |",
                    f"| **Session** | {m.session_id or 'None'} |",
                    f"| **Created** | {self._format_time(m.created_at)} |",
                    f"| **Last Accessed** | {self._format_time(m.last_accessed)} |",
                    f"",
                ])

            return "\n".join(lines)

        return str([m.to_dict() for m in memories])
