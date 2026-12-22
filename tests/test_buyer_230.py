"""2.3.0: the server is called neural-dna, the old name keeps answering, an update loses nothing, and the two faster
pieces answer what the slow ones answered."""
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG))


def _env(tmp_path: Path) -> dict:
    home = tmp_path / "home"
    notes = tmp_path / "notes" / "SHOP"
    home.mkdir(parents=True, exist_ok=True)
    notes.mkdir(parents=True, exist_ok=True)
    f = notes / "SHOP_JOURNAL.md"
    if not f.exists():
        f.write_text("# SHOP journal\n\n## Current state\n- open\n\n## 2026-01-05 10:00 [work] checkout page\nThe checkout works.\n",
                     encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("JOURNAL_", "CLAUDE_"))}
    env.update(HOME=str(home), USERPROFILE=str(home), JOURNAL_HOME=str(home / ".journal"),
               JOURNAL_ROOTS=str(tmp_path / "notes"), JOURNAL_MEANING_OFF="1", PYTHONIOENCODING="utf-8")
    return env


class Client:
    """A bare MCP client over stdio."""

    def __init__(self, program: str, env: dict):
        self.p = subprocess.Popen([sys.executable, str(PKG / program)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, env=env, cwd=str(PKG))
        self.got, self.new = {}, threading.Condition()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in iter(self.p.stdout.readline, b""):
            m = json.loads(line)
            with self.new:
                self.got[m.get("id")] = m
                self.new.notify_all()

    def send(self, **m):
        self.p.stdin.write((json.dumps({"jsonrpc": "2.0", **m}) + "\n").encode())
        self.p.stdin.flush()

    def wait(self, i, timeout=90):
        with self.new:
            assert self.new.wait_for(lambda: i in self.got, timeout), f"no answer to {i}"
            return self.got[i]

    def ask(self, i, method, params=None):
        self.send(id=i, method=method, params=params or {})
        return self.wait(i)

    def hello(self):
        r = self.ask("h", "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}})
        self.send(method="notifications/initialized")
        return r["result"]

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=20)


def _children(pid: int) -> list:
    return subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split()


def test_the_server_says_its_product_name_and_version(tmp_path):
    c = Client("server.py", _env(tmp_path))
    info = c.hello()["serverInfo"]
    assert info["name"] == "neural-dna" and info["version"] == (PKG / "VERSION").read_text(encoding="utf-8").strip()
    c.close()


def test_the_old_name_lists_the_same_tools_and_answers_the_same(tmp_path):
    env = _env(tmp_path)
    new, old = Client("server.py", env), Client("old_name.py", env)
    assert old.hello()["serverInfo"]["name"] == "journal"
    new.hello()
    a, b = (c.ask(1, "tools/list")["result"]["tools"] for c in (new, old))
    assert [t["name"] for t in a] == [t["name"] for t in b] and len(a) == 35
    assert [t["inputSchema"] for t in a] == [t["inputSchema"] for t in b]
    assert all(t["description"].startswith("Old name of ") and "neural-dna" in t["description"] for t in b)
    call = {"name": "journal_read", "arguments": {"name_or_path": "SHOP_JOURNAL.md"}}
    ra, rb = (c.ask(2, "tools/call", call)["result"] for c in (new, old))
    assert ra["content"] == rb["content"] and "The checkout works." in json.dumps(ra)
    # it writes too, and the new name sees it
    old.ask(3, "tools/call", {"name": "journal_append", "arguments": {"name_or_path": "SHOP_JOURNAL.md", "entry": "written by the old name"}})
    assert "written by the old name" in json.dumps(new.ask(4, "tools/call", call))
    # many calls at once come back each with its own answer
    for i in range(10, 22):
        old.send(id=i, method="tools/call", params={"name": "vibedna_info", "arguments": {}})
    assert all("Neural DNA" in json.dumps(old.wait(i)) for i in range(10, 22))
    bad = old.ask(30, "tools/call", {"name": "no_such_tool", "arguments": {}})
    assert "error" in bad or bad["result"].get("isError")
    new.close(), old.close()
    log = [json.loads(x) for x in (Path(env["JOURNAL_HOME"]) / "old_name_calls.jsonl").read_text(encoding="utf-8").splitlines()]
    assert log[0]["tool"] == "journal_read" and "arguments" not in log[0] and len(log) == 15


@pytest.mark.skipif(os.name == "nt", reason="pgrep")
def test_the_old_name_costs_nothing_until_it_is_called_and_rests_again(tmp_path):
    env = {**_env(tmp_path), "JOURNAL_OLD_NAME_IDLE_S": "1"}
    subprocess.run([sys.executable, "old_name.py", "--warm"], env=env, cwd=str(PKG), check=True, capture_output=True)
    c = Client("old_name.py", env)
    c.hello(), c.ask("p", "ping")
    assert len(c.ask(1, "tools/list")["result"]["tools"]) == 35
    assert _children(c.p.pid) == []                                   # listed from what was kept
    call = {"name": "vibedna_info", "arguments": {}}
    c.ask(2, "tools/call", call)
    assert len(_children(c.p.pid)) == 1
    for _ in range(100):
        if not _children(c.p.pid):
            break
        time.sleep(0.2)
    assert _children(c.p.pid) == []                                   # closed after the quiet time
    assert "Neural DNA" in json.dumps(c.ask(3, "tools/call", call))   # and started again by the next call
    c.close()


@pytest.mark.skipif(os.name == "nt", reason="pgrep")
def test_the_old_name_starts_the_tool_again_when_it_dies(tmp_path):
    c = Client("old_name.py", _env(tmp_path))
    c.hello()
    call = {"name": "vibedna_info", "arguments": {}}
    c.ask(1, "tools/call", call)
    os.kill(int(_children(c.p.pid)[0]), 9)
    time.sleep(0.5)
    assert "Neural DNA" in json.dumps(c.ask(2, "tools/call", call))
    c.close()


def test_another_version_of_the_server_is_not_answered_from_the_kept_list(tmp_path, monkeypatch):
    import old_name
    monkeypatch.setenv("JOURNAL_HOME", str(tmp_path))
    old_name.save_tools([{"name": "x"}])
    assert old_name.load_tools() == [{"name": "x"}]
    monkeypatch.setattr(old_name, "_stamp", lambda: "another")
    assert old_name.load_tools() == []


# The installer, with a claude command that keeps its servers in ~/.claude.json like the real one.
FAKE = r'''
import json, sys
from pathlib import Path
f = Path.home() / ".claude.json"
d = json.loads(f.read_text()) if f.exists() else {}
s = d.setdefault("mcpServers", {})
a = sys.argv[1:]
if a[:2] == ["mcp", "get"]:
    if a[2] not in s: print("No MCP server found with name: " + a[2]); sys.exit(1)
    print(json.dumps(s[a[2]]))
elif a[:2] == ["mcp", "remove"]:
    if a[2] not in s: print("No user-scoped MCP server found with name: " + a[2]); sys.exit(1)
    del s[a[2]]
elif a[:2] == ["mcp", "add"]:
    if a[2] in s: print("already exists"); sys.exit(1)
    if (Path.home() / "add_fails").exists() and any(x.endswith("old_name.py") for x in a): print("disk full"); sys.exit(1)
    i = a.index("--"); env = dict(a[k + 1].split("=", 1) for k in range(i) if a[k] == "-e")
    s[a[2]] = {"type": "stdio", "command": a[i + 1], "args": a[i + 2:], "env": env}
elif a[:2] == ["plugin", "list"]: print("journals@journals-dna")
f.write_text(json.dumps(d))
'''


def _install(tmp_path, *args):
    env = _env(tmp_path)
    env.pop("JOURNAL_ROOTS")   # the person's own settings decide, not this test's
    fake = tmp_path / "bin"
    fake.mkdir(exist_ok=True)
    script = fake / "fake_claude.py"
    script.write_text(FAKE, encoding="utf-8")
    if os.name == "nt":
        (fake / "claude.cmd").write_text(f'@"{sys.executable}" "{script}" %*\r\n', encoding="utf-8")
    else:
        (fake / "claude").write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        (fake / "claude").chmod(0o755)
    env["PATH"] = str(fake) + os.pathsep + env["PATH"]
    return subprocess.run([sys.executable, str(PKG / "install_mod.py"), *args], env=env, cwd=str(tmp_path), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)


def _servers(tmp_path) -> dict:
    return json.loads((tmp_path / "home" / ".claude.json").read_text(encoding="utf-8"))["mcpServers"]


def _old_copy(tmp_path) -> Path:
    d = tmp_path / "old" / "journal-mcp"
    d.mkdir(parents=True)
    (d / "server.py").write_text('PRODUCT_SLUG = "journal"\n', encoding="utf-8")
    (d / "quick_hook.py").write_text("", encoding="utf-8")
    return d


def test_a_new_install_adds_only_the_new_name(tmp_path):
    r = _install(tmp_path, "--yes")
    assert r.returncode == 0, r.stdout + r.stderr
    assert list(_servers(tmp_path)) == ["neural-dna"] and "the old name" not in r.stdout
    r = _install(tmp_path, "--check")
    assert "is registered in Claude Code" in r.stdout and "the old name" not in r.stdout, r.stdout
    assert _install(tmp_path, "--yes").returncode == 0 and list(_servers(tmp_path)) == ["neural-dna"]


def test_with_the_connector_app_a_new_install_keeps_the_name_the_app_looks_for(tmp_path):
    (tmp_path / "home" / ".vibedna-connector").mkdir(parents=True)
    assert _install(tmp_path, "--yes").returncode == 0
    s = _servers(tmp_path)
    assert s["neural-dna"]["args"] == [str(PKG / "server.py")] and s["journal"]["args"] == [str(PKG / "old_name.py")]
    assert _install(tmp_path, "--drop-old-name").returncode == 0 and _install(tmp_path, "--yes").returncode == 0
    assert list(_servers(tmp_path)) == ["neural-dna"]   # taken out on purpose: it stays out


def test_an_update_keeps_the_old_name_its_settings_and_the_permissions(tmp_path):
    home, old = tmp_path / "home", _old_copy(tmp_path)
    (home / ".claude").mkdir(parents=True)
    entry = {"type": "stdio", "command": "py-old", "args": [str(old / "server.py")], "env": {"JOURNAL_EXTRA": "a b=c"}}
    other = {"type": "stdio", "command": "node", "args": ["x.js"]}
    (home / ".claude.json").write_text(json.dumps({"mcpServers": {"journal": entry, "other": other}, "keep": 1}), encoding="utf-8")
    mine = {"permissions": {"allow": ["Bash(ls)", "mcp__journal__*"], "deny": ["mcp__journal__journal_backup_to_drive"]}}
    (home / ".claude" / "settings.json").write_text(json.dumps(mine), encoding="utf-8")

    r = _install(tmp_path, "--dry-run")
    assert r.returncode == 0 and "the old name 'journal' keeps answering" in r.stdout and "mcp__neural-dna__*" in r.stdout, r.stdout
    assert "Found from an earlier install" not in r.stdout   # the installer takes care of it
    assert _servers(tmp_path) == {"journal": entry, "other": other}
    assert json.loads((home / ".claude" / "settings.json").read_text(encoding="utf-8")) == mine

    r = _install(tmp_path, "--yes")
    assert r.returncode == 0, r.stdout + r.stderr
    s = _servers(tmp_path)
    assert s["other"] == other and set(s) == {"journal", "other", "neural-dna"}
    assert s["neural-dna"]["args"] == [str(PKG / "server.py")] and s["journal"]["args"] == [str(PKG / "old_name.py")]
    assert s["neural-dna"]["env"] == s["journal"]["env"] == {"JOURNAL_EXTRA": "a b=c"}
    perms = json.loads((home / ".claude" / "settings.json").read_text(encoding="utf-8"))["permissions"]
    assert perms == {"allow": ["Bash(ls)", "mcp__journal__*", "mcp__neural-dna__*"],
                     "deny": ["mcp__journal__journal_backup_to_drive", "mcp__neural-dna__journal_backup_to_drive"]}
    r = _install(tmp_path, "--check")
    assert "ok    the old name 'journal' answers too" in r.stdout and "another copy" not in r.stdout, r.stdout
    assert "already registered" in _install(tmp_path, "--dry-run").stdout   # a second run has nothing to do

    r = _install(tmp_path, "--drop-old-name")
    assert r.returncode == 0 and set(_servers(tmp_path)) == {"other", "neural-dna"}, r.stdout
    assert _install(tmp_path, "--yes").returncode == 0 and set(_servers(tmp_path)) == {"other", "neural-dna"}
    r = _install(tmp_path, "--uninstall")
    assert r.returncode == 0 and set(_servers(tmp_path)) == {"other"}, r.stdout
    assert json.loads((home / ".claude" / "settings.json").read_text(encoding="utf-8")) == mine


def test_a_step_that_fails_puts_the_old_entry_back_and_a_stranger_is_never_touched(tmp_path):
    home, old = tmp_path / "home", _old_copy(tmp_path)
    home.mkdir()
    entry = {"type": "stdio", "command": "py-old", "args": [str(old / "server.py")], "env": {}}
    (home / ".claude.json").write_text(json.dumps({"mcpServers": {"journal": entry}}), encoding="utf-8")
    (home / "add_fails").write_text("")
    r = _install(tmp_path, "--yes")
    s = _servers(tmp_path)
    assert s["journal"] == entry and "neural-dna" in s and "Steps left for you" in r.stdout, r.stdout

    (home / "add_fails").unlink()
    diary = {"type": "stdio", "command": "node", "args": ["my-diary/server.py"], "env": {}}
    (home / ".claude.json").write_text(json.dumps({"mcpServers": {"journal": diary}}), encoding="utf-8")
    assert _install(tmp_path, "--yes").returncode == 0
    assert _servers(tmp_path)["journal"] == diary and "neural-dna" in _servers(tmp_path)
    assert _install(tmp_path, "--uninstall").returncode == 0 and _servers(tmp_path) == {"journal": diary}


def test_the_mod_and_the_hooks_know_every_name():
    import quick_hook
    ts = (PKG / "mod" / "journals" / "hooks" / "register.ts").read_text(encoding="utf-8")
    rx = {k: re.compile(re.search(rf"const {k} = /(.+)/i?\r?\n", ts).group(1), re.I if k == "DATA" else 0)
          for k in ("JOURNAL_READ_TOOL", "JOURNAL_SAVE_TOOL", "DATA")}
    for p in ("mcp__journal__", "mcp__neural-dna__", "mcp__neuraldna__", "mcp__vibedna__local_journal_", "mcp__vibedna__local_neuraldna_"):
        assert rx["JOURNAL_READ_TOOL"].match(p + "journal_quick") and rx["JOURNAL_SAVE_TOOL"].match(p + "journal_append")
        assert quick_hook._jtool(p + "journal_read_section") == "journal_read_section"
    assert not rx["DATA"].match("mcp__neural-dna__journal_query") and rx["DATA"].match("mcp__db__run_sql")
    assert not rx["JOURNAL_READ_TOOL"].match("mcp__other__journal_quick")


COMPARE = r'''
import io, json, contextlib, re, server, quickmap
c = server._conn(); quickmap._sync_changed(c); c.close(); server._index_refresh_internal()
def slow(name, phrase, words, mem, cap=3):   # as it was until 2.2.6
    c = quickmap._conn()
    ents = {(p, int(ln)): (quickmap._fold(h or ""), [quickmap._fold(s) for s in re.split(r"(?<=[.!?])\s+|\n+", b or "")])
            for p, ln, h, b in c.execute("SELECT path, line, heading, body FROM entries_fts WHERE entries_fts MATCH ? LIMIT 300",
                                         (f"({phrase}) AND {quickmap._VERDICT_FTS}",)).fetchall()}
    c.close()
    lit = re.compile(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])")
    def named(v):
        head, sents = ents.get((v["path"], int(v["line"])), ("", []))
        if lit.search(head) or lit.search(quickmap._fold(v["said"])): return True
        key = quickmap._fold(v["said"])[:40]
        i = next((k for k, s in enumerate(sents) if key and key in s), -1)
        return i >= 0 and any(lit.search(s) for s in sents[max(0, i - 1):i + 2])
    return [v for v in quickmap._verdicts(phrase, words, cap=cap) if v.get("owner") and named(v)]
def run(out):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): hit = quickmap.output_check({"output": out, "tool_input": {}}, set())
    return [sorted(hit), b.getvalue()]
outs = ["failed: mail_importer_%d mail_importer_%d other-name_here" % (i, (i + 3) % 7) for i in range(7)] + ["nothing here", ""]
new, again = [run(o) for o in outs], [run(o) for o in outs]
quickmap._named_verdicts = slow
print(json.dumps([new, again, [run(o) for o in outs]]))
'''


def test_the_faster_check_after_a_command_says_what_the_slow_one_said(tmp_path):
    said = ["Owner verdict: {} is rejected, it is slow.", "Seen down: {}. Owner said these are not outages.", "{} works well now.",
            "STILL OPEN: the owner's verdict on {}.", "The owner prefers blue. We moved {} to the new server."]
    env = _env(tmp_path)
    for n in range(3):
        d = tmp_path / "notes" / f"P{n}"
        d.mkdir(parents=True)
        parts = [f"# P{n} journal\n"]
        for i in range(40):
            name = f"mail_importer_{i % 7}"
            parts.append(f"\n## 2026-0{1 + i % 9}-1{i % 9} 1{i % 9}:00 {['[ship]', '[decision]', '[work]'][i % 3]} entry {i} about "
                         f"{name if i % 2 else 'the page'}\nSome text {i}. {said[i % 5].format(name)}\nMore text on checkout and mail.\n")
        (d / f"P{n}_JOURNAL.md").write_text("".join(parts), encoding="utf-8")
    r = subprocess.run([sys.executable, "-c", COMPARE], env=env, cwd=str(PKG), capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    new, again, old = json.loads(r.stdout.strip().splitlines()[-1])
    assert new == old == again and sum(1 for n in new if n[1]) >= 3
    assert (Path(env["JOURNAL_HOME"]) / "verdict_cuts.sqlite").exists()


def _f_string_parts(code: str) -> list:
    """The parts between braces of the f-strings of a file, as Python 3.12 and newer split them (empty before 3.12)."""
    import io
    import tokenize
    start, end = getattr(tokenize, "FSTRING_START", -1), getattr(tokenize, "FSTRING_END", -1)
    parts, depth, lines = [], [], code.splitlines(keepends=True)
    for t in tokenize.generate_tokens(io.StringIO(code).readline):
        if t.type == start:
            depth.append((t.string.lstrip("rRfFbB"), []))
        elif t.type == end and depth:
            quote, inner = depth.pop()
            parts += [(quote, x) for x in inner]
        elif depth and t.type == tokenize.STRING:
            depth[-1][1].append((t.start[0], t.string))
    return parts


def test_every_file_is_python_3_10(tmp_path):
    """The docs promise Python 3.10: no file may use the f-string syntax that only 3.12 reads (a backslash or the same
    quote inside the braces). One such line kept fresh.py from loading on 3.10 and 3.11, with no word about it."""
    import ast
    for f in sorted(PKG.rglob("*.py")):
        if ".venv" in f.parts:
            continue
        code = f.read_text(encoding="utf-8")
        ast.parse(code, str(f), feature_version=(3, 10))
        for quote, (line, text) in _f_string_parts(code):
            assert "\\" not in text and not text.endswith(quote), f"{f.name}:{line}: {text}"


def test_the_requirements_give_python_3_10_its_own_pins():
    lines = [ln for ln in (PKG / "requirements.txt").read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]
    assert all("==" in ln for ln in lines)
    old = {ln.split("==")[0] for ln in lines if 'python_version < "3.11"' in ln}
    new = {ln.split("==")[0] for ln in lines if 'python_version >= "3.11"' in ln}
    assert old - new == {"exceptiongroup"} and new <= old and len(new) == 6


def test_the_first_call_of_a_new_install_finds_the_journal(tmp_path):
    for call in ('journal_read("SHOP_JOURNAL.md")', 'journal_handoff_brief("SHOP")'):
        env = _env(tmp_path / call[8:12])
        r = subprocess.run([sys.executable, "-c", f"import server; print(server.{call})"], env=env, cwd=str(PKG),
                           capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0 and "checkout page" in r.stdout and "not found" not in r.stdout, r.stdout + r.stderr


def test_the_search_reads_text_only_for_what_it_shows(tmp_path):
    env = _env(tmp_path)
    d = tmp_path / "notes" / "BIG"
    d.mkdir()
    (d / "BIG_JOURNAL.md").write_text("# BIG\n" + "".join(
        f"\n## 2026-02-01 10:{i % 60:02d} [work] item {i}\nThe checkout {'mail ' * (i % 5)}line {i}.\n" for i in range(300)), encoding="utf-8")
    code = 'import json, server\nprint(json.dumps(server.journal_search("checkout mail", limit=5)["matches"]))'
    r = subprocess.run([sys.executable, "-c", code], env=env, cwd=str(PKG), capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    m = json.loads(r.stdout.strip().splitlines()[-1])
    assert m[0]["name"] == "BIG_JOURNAL.md" and len(m[0]["entries"]) == 3 and m[0]["terms_matched"] == "2/2"
    assert all("[checkout]" in e["snippet"].lower() for e in m[0]["entries"])
