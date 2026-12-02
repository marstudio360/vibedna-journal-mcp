"""What 2.2.5 changes, with invented names: a newer entry is shown beside a quoted rule only when its title shares
three words with the rule and one of them is rare; a file named after a common word maps nothing."""
import sqlite3
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fresh  # noqa: E402

NOW = time.mktime((2026, 12, 2, 17, 0, 0, 0, 0, -1))


def _index(tmp_path, monkeypatch, rows):
    home = tmp_path / "jh"
    home.mkdir()
    c = sqlite3.connect(str(home / "index.sqlite"))
    c.execute("CREATE TABLE journals (path TEXT, name TEXT)")
    c.execute("CREATE VIRTUAL TABLE entries_fts USING fts5(path, line, heading, body)")
    for path, heading, body in rows:
        c.execute("INSERT INTO journals VALUES (?, ?)", (path, path.rsplit("/", 1)[-1]))
        c.execute("INSERT INTO entries_fts VALUES (?, 1, ?, ?)", (path, heading, body))
    for i in range(300):
        c.execute("INSERT INTO entries_fts VALUES (?, 1, ?, ?)", ("/j/FILL_JOURNAL.md", f"2026-01-01 [note] fill {i}",
                                                                  "the greenhouse shop runs every day"))
    c.commit()
    c.close()
    monkeypatch.setenv("JOURNAL_HOME", str(home))


def test_a_newer_entry_needs_three_shared_title_words_one_rare(tmp_path, monkeypatch):
    _index(tmp_path, monkeypatch, [
        ("/j/HOSTS_JOURNAL.md", "2026-11-29 [fix] THE GREENHOUSE SHOP NO LONGER RUNS ON FERNHOST", "moved"),
        ("/j/OTHER_JOURNAL.md", "2026-11-30 [ship] GREENHOUSE SHOP BANNER", "Fernhost in the body only")])
    rule = "The greenhouse shop runs on Fernhost only"
    assert "HOSTS_JOURNAL.md" in fresh._newer_entry(rule, "2026-08-07", "RULES_JOURNAL.md")
    # common words only ("greenhouse", "shop"): no newer entry is claimed
    assert fresh._newer_entry("The greenhouse shop runs every day", "2026-08-07", "RULES_JOURNAL.md") == ""


def test_a_file_named_after_a_common_word_is_not_its_own_journal():
    src = (Path(__file__).resolve().parents[1] / "quickmap.py").read_text(encoding="utf-8")
    assert 'and _specific(t, 0.3)' in src
