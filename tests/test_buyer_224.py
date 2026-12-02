"""What 2.2.4 changes, with invented names: a quoted rule is found by its text, not by a line number that drifted."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fresh  # noqa: E402

NOW = time.mktime((2026, 12, 2, 17, 0, 0, 0, 0, -1))


def test_a_rule_whose_line_moved_still_gets_its_own_date(tmp_path, monkeypatch):
    rules = tmp_path / "RULES_JOURNAL.md"
    rules.write_text("# R\n- **Water the ferns every morning** (2026-06-11).\n"
                     "- **Every push carries the key itself, no login window** (first said 2026-06-11; newest 2026-10-29).\n",
                     encoding="utf-8")
    monkeypatch.setitem(fresh._files, "paths", {"RULES_JOURNAL.md": rules})
    monkeypatch.setenv("JOURNAL_HOME", str(tmp_path / "none"))
    fresh._notes.clear()
    # compiled when the rule was on line 2; a line was added above it since
    note = fresh.rule_note("RULES_JOURNAL.md:2", "[Files] Every push carries the key itself, no login window", NOW)
    assert "rule line dated 2026-10-29" in note
    fresh._notes.clear()
    assert fresh.rule_note("RULES_JOURNAL.md:2", "[Files] A rule that was rewritten and is gone", NOW) == ""


def test_a_behind_handoff_lists_at_most_twelve_owner_decisions():
    import server
    heads = "\n".join(f"## 2026-11-{10 + i // 10:02d} {i % 10:02d}:00 [decision] FERN DECISION {i}" for i in range(60))
    out = server._behind_note(heads, "## Handoff (2026-11-01 10:00)\n- old")
    lines = [ln for ln in out.splitlines() if ln.startswith("- ")]
    assert len(lines) <= 21 and "FERN DECISION 59" in out and "FERN DECISION 47" not in out
    assert "and 48 older" in out
