"""Analyse support tickets stored in SQLite.

A small production-support style tool: seed sample tickets, then answer
questions a support engineer asks every day (SLA breaches, top categories,
agent workload, resolution time) with SQL.
"""
import sqlite3
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
  id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  priority TEXT CHECK(priority IN ('P1','P2','P3','P4')),
  status TEXT CHECK(status IN ('open','in_progress','resolved','closed')),
  assignee TEXT,
  created_at TEXT NOT NULL,
  resolved_at TEXT,
  sla_hours INTEGER NOT NULL
);
"""

SAMPLE = [
    ("Login page returns 500", "application", "P1", "resolved", "karthik", "2026-12-20 09:00", "2026-12-20 11:30", 4),
    ("Slow dashboard query", "database", "P2", "resolved", "karthik", "2026-12-20 10:00", "2026-12-21 09:00", 8),
    ("Password reset loop", "access", "P3", "open", None, "2026-12-24 08:00", None, 24),
    ("Payment webhook failing", "application", "P1", "in_progress", "priya", "2026-12-25 07:00", None, 4),
    ("Report export timeout", "database", "P2", "resolved", "priya", "2026-12-22 12:00", "2026-12-22 15:00", 8),
    ("SSO certificate expired", "access", "P1", "resolved", "karthik", "2026-12-23 06:00", "2026-12-23 13:00", 4),
]

@dataclass
class TicketAnalyzer:
    db_path: str = ":memory:"
    def __post_init__(self):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
    def seed(self):
        self.conn.executemany(
            "INSERT INTO tickets(title,category,priority,status,assignee,created_at,resolved_at,sla_hours) VALUES(?,?,?,?,?,?,?,?)", SAMPLE)
        self.conn.commit()
    def _rows(self, sql, params=()):
        return [dict(r) for r in self.conn.execute(sql, params)]
    def open_by_priority(self):
        return self._rows("""SELECT priority, COUNT(*) AS tickets FROM tickets
            WHERE status IN ('open','in_progress') GROUP BY priority ORDER BY priority""")
    def top_categories(self):
        return self._rows("""SELECT category, COUNT(*) AS tickets FROM tickets
            GROUP BY category ORDER BY tickets DESC, category""")
    def sla_breaches(self):
        return self._rows("""SELECT id,title,priority,assignee,
            ROUND((julianday(resolved_at)-julianday(created_at))*24,1) AS hours_taken, sla_hours
            FROM tickets WHERE resolved_at IS NOT NULL
            AND (julianday(resolved_at)-julianday(created_at))*24 > sla_hours ORDER BY hours_taken DESC""")
    def agent_workload(self):
        return self._rows("""SELECT COALESCE(assignee,'unassigned') AS assignee, COUNT(*) AS tickets,
            SUM(status IN ('open','in_progress')) AS open_tickets FROM tickets
            GROUP BY assignee ORDER BY tickets DESC""")
    def avg_resolution_hours(self):
        row = self.conn.execute("""SELECT ROUND(AVG((julianday(resolved_at)-julianday(created_at))*24),2)
            FROM tickets WHERE resolved_at IS NOT NULL""").fetchone()
        return row[0]

if __name__ == "__main__":
    a = TicketAnalyzer(); a.seed()
    print("Open by priority:", a.open_by_priority())
    print("Top categories:", a.top_categories())
    print("SLA breaches:", a.sla_breaches())
    print("Agent workload:", a.agent_workload())
    print("Avg resolution hours:", a.avg_resolution_hours())
