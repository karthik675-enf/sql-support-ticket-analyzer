# SQL Support Ticket Analyzer

A production-support style mini project: support tickets in SQLite, analysed
with real SQL (`GROUP BY`, aggregation, date maths, conditional sums).

## What it answers
- Open tickets by priority (P1–P4)
- Top ticket categories
- SLA breaches (resolution time vs SLA hours)
- Agent workload and unassigned tickets
- Average resolution time

## Run
```bash
python src/analyzer.py
python -m pytest tests -q   # or: python -m unittest discover tests
```

## Skills shown
SQL queries, Python, SQLite, SLA/incident analysis, root-cause style reporting.

Built by Karthik R — B.E. CSE (Honors in Cyber Security), 2026.
