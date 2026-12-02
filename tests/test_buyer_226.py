"""What 2.2.6 changes, with invented names: a work entry's title that quotes the owner's go is not his word, a to-do
or "waits for the verdict" line is not a verdict, and a path that is only data inside an inline script is not a read."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import quick_hook as qh  # noqa: E402
import quickmap as q  # noqa: E402


def test_a_work_entry_title_is_not_the_owners_word():
    assert q._WORK_TAG_RE.search("2026-12-02 17:45 [ship] FERN SHOP 2.0 LIVE (owner: \"yes\" to shipping)")
    assert q._WORK_TAG_RE.search("2026-11-27 FERN CATALOG (site 50e7e78, [ship:018fc9f7a664])")
    assert not q._WORK_TAG_RE.search("2026-11-27 14:37 [owner-said] FERNS FIRST, MOSS LATER")


def test_a_waiting_line_is_not_a_verdict():
    for s in ("- STILL OPEN, in order: the owner's verdict on the fern landing", "the fern ad waits for the owner verdict",
              "pending the owner verdict"):
        assert q._AWAIT_VERDICT.search(s), s
    for s in ("Owner verdict: the fern landing is good", "Veredicto del dueño: no va"):
        assert not q._AWAIT_VERDICT.search(s), s


def test_words_inside_an_inline_script_do_not_call_reminders():
    import cmdguard
    cmd = "python - <<'EOF'\nprint('the fern shop lane and the moss market')\nEOF\nssh box uptime"
    out = cmdguard._HEREDOC_BODY.sub(lambda h: h.group(1) + h.group(4), cmd)
    assert "fern" not in out and "moss" not in out and "ssh box uptime" in out and "<<'EOF'" in out


def test_a_path_inside_an_inline_script_is_found_as_data():
    cmd = "python - <<'EOF'\nfor tg in ['GREENHOUSE/fern_bot.py']:\n    print(tg)\nEOF\n"
    spans = [(h.start(2), h.end(2)) for h in qh.HEREDOC.finditer(cmd)]
    assert spans and cmd[spans[0][0]:spans[0][1]].startswith("for tg")
