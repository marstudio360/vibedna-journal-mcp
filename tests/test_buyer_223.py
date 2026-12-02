"""What 2.2.3 changes, with invented names: the brief's lines go through the newest-wins rules before they are shown,
and a rule an exact test quotes carries its date and the newer entry on the same thing."""
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fresh  # noqa: E402

NOW = time.mktime((2026, 12, 2, 17, 0, 0, 0, 0, -1))

JOURNAL = """# GREENHOUSE JOURNAL

## 2026-12-01 03:00 [incident] PIPHOST-7 OFFLINE SINCE 02:20 UTC; TICKET QX-4411 SENT
- ssh times out.

## 2026-11-23 10:00 [ship] TULIP SHOP BANNER FIXED: NEW FONT
- the newsletter lane is not touched.

## 2026-11-21 02:52 [owner-order] YES TO THE FOUR FERN CLUB WELCOME MAILS AS SHOWN
- owner: yes to the fern club welcome mails; monthly 9 and yearly 90 stay.

## 2026-12-02 16:52 [fix] PIPHOST-7 OUTAGE IS OVER: CLOSE THE OPEN CARD
- ssh piphost-7 answers; ticket QX-4411 closed; the OPEN line "piphost-7 server offline" is stale.
"""

BRIEF = [
    "- RULE [14/11] Dashboard grouped by money first.",
    "- OPEN [01/12] piphost-7 server offline since 02:20 UTC. Ticket QX-4411 sent. Awaiting: provider restore.",
    "- OPEN [11/20] Newsletter lane stopped; needs a font license check, then restart.",
    "- OPEN [19/11] Fern club welcome mails (monthly 9, yearly 90; four mails after joining): pending.",
    "- RULE [20/11] Monitoring runs on the server only.",
]


def test_a_newer_closing_entry_drops_the_open_line():
    out = fresh.brief_lines(BRIEF, JOURNAL, NOW)
    assert not any("piphost-7 server offline" in x for x in out)


def test_an_entry_about_another_thing_does_not_close_a_line():
    out = fresh.brief_lines(BRIEF, JOURNAL, NOW)
    assert any("Newsletter lane stopped" in x for x in out)


def test_a_newer_owner_order_marks_the_line_superseded_and_old_live_states_unverified():
    out = fresh.brief_lines(BRIEF, JOURNAL, NOW)
    assert "SUPERSEDED: newer owner word 2026-11-21" in [x for x in out if "Fern club" in x][0]
    assert "[unverified since" in [x for x in out if "Newsletter lane" in x][0]


def test_month_first_dates_and_newest_first():
    assert fresh._line_date("12", "02", NOW) == "2026-12-02" and fresh._line_date("11", "20", NOW) == "2026-11-20"
    out = fresh.brief_lines(BRIEF, JOURNAL, NOW)
    assert out[0].startswith("- RULE [20/11]")


def test_a_quoted_rule_carries_its_date_and_the_newer_entry(tmp_path, monkeypatch):
    home = tmp_path / "jh"
    home.mkdir()
    c = sqlite3.connect(str(home / "index.sqlite"))
    c.execute("CREATE TABLE journals (path TEXT, name TEXT)")
    c.execute("CREATE VIRTUAL TABLE entries_fts USING fts5(path, line, heading, body)")
    for path, heading, body in (
            ("/j/RULES_JOURNAL.md", "2026-11-30 [correction] Greenhouse Fernhost Moss", "own file"),
            ("/j/HOSTS_JOURNAL.md", "2026-11-29 20:15 [fix] GREENHOUSE NO LONGER RUNS ON FERNHOST", "moved to moss-2"),
            ("/j/OTHER_JOURNAL.md", "2026-11-30 [ship] SEED CATALOG", "Greenhouse Fernhost in the body only")):
        c.execute("INSERT INTO journals VALUES (?, ?)", (path, path.rsplit("/", 1)[-1]))
        c.execute("INSERT INTO entries_fts VALUES (?, 1, ?, ?)", (path, heading, body))
    for i in range(300):   # a real index has thousands of entries: a word is rare against them
        c.execute("INSERT INTO entries_fts VALUES (?, 1, ?, ?)", ("/j/FILL_JOURNAL.md", f"2026-01-01 [note] fill {i}",
                                                                  "the greenhouse box runs every day"))
    c.commit()
    c.close()
    monkeypatch.setenv("JOURNAL_HOME", str(home))
    rules = tmp_path / "RULES_JOURNAL.md"
    rules.write_text("# R\n- **The greenhouse runs on Fernhost only, so target the Fernhost box** (2026-08-07).\n",
                     encoding="utf-8")
    monkeypatch.setitem(fresh._files, "paths", {"RULES_JOURNAL.md": rules})
    fresh._notes.clear()
    note = fresh.rule_note("RULES_JOURNAL.md:2", "The greenhouse runs on Fernhost only, so target the Fernhost box", NOW)
    assert "rule line dated 2026-08-07" in note and "HOSTS_JOURNAL.md" in note
    fresh._notes.clear()
    assert fresh.rule_note("RULES_JOURNAL.md:99", "anything", NOW) == ""


def test_the_brief_and_the_stops_are_wired():
    pkg = Path(__file__).resolve().parents[1]
    assert "fresh.brief_lines(lines" in (pkg / "owner_brief.py").read_text(encoding="utf-8")
    assert "_rule_note(d)" in (pkg / "quick_hook.py").read_text(encoding="utf-8")
    assert "fresh.rule_note(" in (pkg / "cmdguard.py").read_text(encoding="utf-8")
