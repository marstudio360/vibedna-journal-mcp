"""Still valid? One answer for the owner brief and for the rules the exact tests quote. No AI, a few milliseconds.

Why: the brief's lines are written by a cheap model and were served as they came. A line that said a server was
offline stayed in the brief a day after a newer entry closed it, and a stop quoted a rule from months ago as if it
were current while a newer entry said otherwise. "The newest entry wins" now lives in this one module.

  brief_lines(lines, journal_text, now)  the brief's lines after the rules: an OPEN line a newer entry closed is
                                         dropped, one a newer owner order on the same thing replaced is marked
                                         superseded, a live state from an earlier day is marked unverified, and the
                                         newest line of each kind comes first.
  rule_note(where, rule)                 for a rule an exact test quotes: the date of its source line and, when it
                                         is older than a week, the newest entry of another journal on the same thing.
"""
from __future__ import annotations

import re
import time

LIVE_WORDS = (r"ca[ií]d[oa]s?|offline|down|unreachable|inaccesible|no responde|apagad[oa]s?|bloquead[oa]s?|blocked|"
              r"suspendid[oa]s?|suspended|congelad[oa]s?|frozen|pausad[oa]s?|paused|stopped|frenad[oa]s?")
_LIVE_WORD = re.compile(rf"\b(?:{LIVE_WORDS}|running|corriendo|outage|incident)\b", re.I)


# ---- the owner brief ----

_LINE = re.compile(r"^-\s*(RULE|LOST|OPEN)\s*\[(\d{1,2})/(\d{1,2})\]\s*(.*)$")
_HEAD = re.compile(r"^## (\d{4}-\d{2}-\d{2})(?: (\d{2}:\d{2}))?[^\n]*$", re.M)
_TAGS = re.compile(r"\[([\w+-]+)\]")
_CLOSE_TAGS = {"fix", "fixed", "closed", "close", "resolved", "done", "cancelled", "canceled", "superseded",
               "retired", "removed", "recovered"}
_CLOSE_WORDS = re.compile(r"\b(?:is over|are over|closed|resolved|fixed|back (?:up|online)|is up|superseded|"
                          r"cancel+ed|retired|no longer (?:open|down|offline|blocked|needed|pending|running)|ended|"
                          r"restored|recovered|works again|live again|close the open)\b", re.I)
_ORDER_TAGS = {"owner-order", "decision", "correction", "rule", "pivot", "direction"}
_GENERIC = set("""that this with from have been were will would what when where which there their them they into
onto over under after before since until about also just only more most some such than then very each every other
owner owners session sessions entry entries journal line lines open card cards still today awaiting waiting sent
said says asked order orders done make made does dont cannot need needs live check checked read reads time utc
against pending product products engine next total first last full real test tests
para pero porque como cuando donde desde hasta sobre entre todo toda todos todas esta este esto estos estas
""".split())


_DATE_TOK = re.compile(r"^\d{4}-\d{2}(?:-\d{2})?$|^\d{1,2}-\d{1,2}$")


def _tokens(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9][a-z0-9-]{2,}", s.lower()) if len(w) >= 4 and w not in _GENERIC
            and not w.isdigit() and not _DATE_TOK.match(w)}


def _title(head: str) -> str:
    """A heading without its parenthetical tail (who said what, quotes): the closing word must be in the title."""
    return re.split(r"\s\(", head, maxsplit=1)[0][:160]


def _entries(text: str, since: str) -> list[tuple[str, str, set, str, str]]:
    """(date, heading, tags, heading + first part of the body) of the dated entries on or after `since`."""
    heads = list(_HEAD.finditer(text))
    out = []
    for i, m in enumerate(heads):
        if m.group(1) < since:
            continue
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        head = m.group(0)
        body = text[m.end():min(end, m.end() + 2500)]
        out.append((m.group(1), head, {t.lower() for t in _TAGS.findall(head)}, head + "\n" + body, head[3:]))
    return out


def _line_date(a: str, b: str, now: float) -> str:
    """The most recent real date the two numbers can mean, not after tomorrow. The brief asks for dd/mm, but the
    model sometimes writes mm/dd ("[12/02]" for 2 December, "[10/30]"); read as dd/mm that became 12 February and
    every entry since February could close the line."""
    y = time.localtime(now).tm_year
    top = time.strftime("%Y-%m-%d", time.localtime(now + 86400))
    best = ""
    for dd, mm in ((int(a), int(b)), (int(b), int(a))):
        if not (1 <= mm <= 12 and 1 <= dd <= 31):
            continue
        for yy in (y, y - 1):
            d = f"{yy:04d}-{mm:02d}-{dd:02d}"
            if d <= top:
                best = max(best, d)
                break
    return best or f"{y:04d}-01-01"


def _score(a: set, b: set, df: dict, n: int) -> int:
    """Shared words, the rare ones counting more: a word with a digit (a host name, a ticket number) 3, a word in at most a
    tenth of the entries 2, any other 1."""
    s = 0
    for w in a & b:
        if any(ch.isdigit() for ch in w):
            s += 3
        elif df.get(w, 0) <= max(2, n // 10):
            s += 2
        else:
            s += 1
    return s


CLOSE_AT = 6     # a closing entry must share this much with the OPEN line
HEAD_AT = 3      # ...and its title this much
ORDER_AT = 7     # a newer owner order must share this much to mark a line superseded
ORDER_HEAD_AT = 4  # ...and its title this much (a wrong "superseded" misleads more than none)


def brief_lines(lines: list[str], text: str, now: float | None = None) -> list[str]:
    """The brief's lines after the newest-wins rules (see the module doc). Lines without a date pass as they are."""
    now = now or time.time()
    today = time.strftime("%Y-%m-%d", time.localtime(now))
    parsed = []
    for ln in lines:
        m = _LINE.match(ln.strip())
        parsed.append((ln, m, _line_date(m.group(2), m.group(3), now) if m else ""))
    dates = [d for _, m, d in parsed if m]
    if not dates or not text:
        return lines
    ents = _entries(text, min(dates))
    df: dict = {}
    toks = []
    for e in ents:
        t = _tokens(e[3])
        toks.append(t)
        for w in t:
            df[w] = df.get(w, 0) + 1
    n = len(ents)
    kept = []
    for ln, m, d in parsed:
        if not m:
            kept.append((ln, "", ""))
            continue
        kind, body = m.group(1), m.group(4)
        lt = _tokens(body)
        out = ln
        if kind == "OPEN":
            closed = superseded = None
            for e, t in zip(ents, toks):
                if e[0] <= d:
                    continue   # the line's own day: those entries are where the line came from, never its closer
                closing = bool(e[2] & _CLOSE_TAGS) or bool(_CLOSE_WORDS.search(_title(e[1])))
                sc = _score(lt, t, df, n)
                # the closer's own TITLE must name the same thing: a body that only shares words is about
                # something else (a replay over 1,146 real brief lines closed lines that way)
                if closing and sc >= CLOSE_AT and _score(lt, _tokens(e[1]), df, n) >= HEAD_AT:
                    closed = e
                elif e[2] & _ORDER_TAGS and sc >= ORDER_AT and _score(lt, _tokens(_title(e[1])), df, n) >= ORDER_HEAD_AT:
                    superseded = e
            if closed:
                continue   # a newer entry closed it: history, not the open thread
            if superseded:
                out = f"{ln} (SUPERSEDED: newer owner word {superseded[0]}: {superseded[4][:110].strip()})"
            if d < today and _LIVE_WORD.search(body):
                out += f" [unverified since {m.group(2)}/{m.group(3)}: read it live before repeating it]"
        kept.append((out, kind, d))
    order = {"RULE": 0, "LOST": 1, "OPEN": 2, "": 3}
    dated = sorted([k for k in kept if k[1]], key=lambda k: (order[k[1]], "~" if not k[2] else "", k[2]),
                   reverse=False)
    # newest first inside each kind
    by_kind: dict = {}
    for k in dated:
        by_kind.setdefault(k[1], []).append(k)
    out_lines = []
    for kind in ("RULE", "LOST", "OPEN"):
        out_lines += [k[0] for k in sorted(by_kind.get(kind, []), key=lambda k: k[2], reverse=True)]
    return out_lines + [k[0] for k in kept if not k[1]]


# ---- a rule quoted from a journal when an exact test stops or reminds ----
# A stop quoted a hosting rule from months ago as current; the newer lines that named the real host were not shown.
# Every quoted rule now carries its date and, when a newer journal entry names the same rare things, that entry.

_DATE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
_files: dict = {}
_notes: dict = {}


def _rule_path(name: str):
    if "paths" not in _files:
        try:
            import actioncheck
            _files["paths"] = {p.name: p for p in actioncheck._rule_files()}
        except Exception:
            _files["paths"] = {}
    return _files["paths"].get(name)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\*\*|`", "", s)).lower().strip()


def _source_line(where: str, rule: str = "") -> str:
    """The rule's own line. The line number in `where` was right when the test was compiled and drifts as the file
    grows (in one real install 253 of 260 quoted rules pointed one or more lines off), so the line is found by the rule's
    text: the given line, then the nearest line that holds it. '' when the text is gone."""
    m = re.match(r"^(.+?):(\d+)$", str(where or ""))
    p = _rule_path(m.group(1)) if m else None
    if not p:
        return ""
    try:
        mt = p.stat().st_mtime
        if _files.get(str(p), (None,))[0] != mt:
            _files[str(p)] = (mt, p.read_text(encoding="utf-8", errors="replace").splitlines())
        lines = _files[str(p)][1]
        n = int(m.group(2))
        key = _norm(re.sub(r"^\[[^\]]*\]\s*", "", rule or ""))[:50]
        if not key:
            return lines[n - 1] if 0 < n <= len(lines) else ""
        hits = [i for i, ln in enumerate(lines, 1) if key in _norm(ln)]
        return lines[min(hits, key=lambda i: abs(i - n)) - 1] if hits else ""
    except Exception:
        return ""


def _newer_entry(rule: str, since: str, skip: str = "") -> str:
    """'<date> <journal>: <title>' of the newest dated entry after `since`, in another journal than `skip`, whose text
    names the rule's two rarest words, or ''. Opens the index read-only and directly: importing server.py costs ~1 s."""
    import os
    import sqlite3
    from pathlib import Path
    words = sorted(_tokens(rule))
    if len(words) < 2:
        return ""
    db = Path(os.environ.get("JOURNAL_HOME") or str(Path.home() / ".journal")) / "index.sqlite"
    try:
        c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True, timeout=2)
    except Exception:
        return ""
    try:
        df = []
        for w in words[:24]:
            k = c.execute("SELECT count(*) FROM entries_fts WHERE entries_fts MATCH ?", (f'"{w}"',)).fetchone()[0]
            if k:
                df.append((k, w))
        df.sort()
        if len(df) < 2:
            return ""
        q = f'"{df[0][1]}" AND "{df[1][1]}"'
        names = dict(c.execute("SELECT path, name FROM journals").fetchall())
        rows = c.execute("SELECT path, heading FROM entries_fts WHERE entries_fts MATCH ? LIMIT 400", (q,)).fetchall()
        total = c.execute("SELECT count(*) FROM entries_fts").fetchone()[0] or 1
    except Exception:
        return ""
    finally:
        c.close()
    rt = _tokens(rule)
    dfm = {w: k for k, w in df}
    best = ("", "", "")
    for path, heading in rows:
        if skip and re.split(r"[\/]", str(names.get(path) or path))[-1] == skip:
            continue
        m = re.match(r"^(\d{4}-\d{2}-\d{2})", heading or "")
        # The TITLE must name the same thing: three shared words, one of them rare (in under 1.25 % of entries).
        # Replayed on 283 quoted rules of a real install: with two shared words about 3 in 14 pairings were right
        # (a brand name plus "never" paired unrelated things); this bar keeps the right ones and drops most others.
        sh = rt & _tokens(heading or "")
        rare = any(dfm.get(w, total) < 0.0125 * total for w in sh)
        if m and m.group(1) > since and m.group(1) > best[0] and len(sh) >= 3 and rare:
            best = (m.group(1), names.get(path) or str(path), heading)
    if not best[0]:
        return ""
    title = re.sub(r"^\d{4}-\d{2}-\d{2}(?: \d{2}:\d{2})?\s*", "", best[2])[:140].strip()
    name = re.split(r"[\\/]", best[1])[-1]
    return f"{best[0]} {name}: {title}"


def rule_note(where: str, rule: str = "", now: float | None = None) -> str:
    """' [rule line dated 2026-08-07, 117 days old; a NEWER entry may be about the same thing: 2026-11-29 X.md: <title>...]' for a
    quoted rule, or ''. Cached per source line for the process; a few ms on a miss."""
    key = (where, rule)
    if key in _notes:
        return _notes[key]
    note = ""
    try:
        line = _source_line(where, rule)
        dates = _DATE.findall(line)
        if dates:
            d = max(dates)
            now = now or time.time()
            age = int((now - time.mktime(time.strptime(d, "%Y-%m-%d"))) // 86400)
            newer = _newer_entry(rule or line, d, str(where).rsplit(":", 1)[0]) if age > 7 else ""
            note = f" [rule line dated {d}, {age} days old"
            note += (f"; a NEWER entry may be about the same thing: {newer}; read it, and where they disagree the newer wins]"
                     if newer else "]")
    except Exception:
        note = ""
    _notes[key] = note
    return note
