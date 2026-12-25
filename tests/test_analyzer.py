import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "src"))
from analyzer import TicketAnalyzer

def seeded():
    a = TicketAnalyzer(); a.seed(); return a

def test_top_category():
    assert seeded().top_categories()[0]["tickets"] == 2

def test_sla_breaches_found():
    titles = [r["title"] for r in seeded().sla_breaches()]
    assert "Slow dashboard query" in titles and "SSO certificate expired" in titles

def test_open_tickets():
    assert sum(r["tickets"] for r in seeded().open_by_priority()) == 2

def test_avg_resolution():
    assert seeded().avg_resolution_hours() > 0
