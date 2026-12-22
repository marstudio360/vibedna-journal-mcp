"""The old name of the Neural DNA server, kept alive while anything still uses it.

Until version 2.2.6 the server was registered in the AI app as "journal", so its tools were called
mcp__journal__journal_quick and so on. It is now "neural-dna" (mcp__neural-dna__journal_quick). This small program is what
the name "journal" runs after an update: it lists the same tools and passes every call to the real tool (server.py next to
this file), so a rule, a permission or a habit that names the old one keeps working. It starts the real tool only when a
call arrives and closes it after ten quiet minutes, so the old name costs next to nothing while nobody uses it.

    python old_name.py             the MCP server (stdio), run by the AI app
    python old_name.py --warm      read the tool list once and keep it (install_mod.py does this)
    python old_name.py --report    who still uses the old name, per day (JOURNAL_HOME/old_name_calls.jsonl)

Only the standard library. It reads and writes nothing but two small files in JOURNAL_HOME (~/.journal).
"""
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVER = HERE / "server.py"
NEW_NAME = "neural-dna"
PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
IDLE_S = float(os.environ.get("JOURNAL_OLD_NAME_IDLE_S") or 600)
LOG_MAX = 1_000_000


def home() -> Path:
    return Path(os.environ.get("JOURNAL_HOME") or str(Path.home() / ".journal")).expanduser()


def _stamp() -> str:
    """The tool list belongs to this exact server.py: another version is read again."""
    return hashlib.sha256(SERVER.read_bytes()).hexdigest()


def load_tools() -> list:
    try:
        d = json.loads((home() / "old_name_tools.json").read_text(encoding="utf-8"))
        return d["tools"] if d.get("server") == _stamp() and d.get("tools") else []
    except (OSError, ValueError, KeyError, AttributeError):
        return []


def save_tools(tools: list) -> None:
    try:
        home().mkdir(parents=True, exist_ok=True)
        tmp = home() / f"old_name_tools.{os.getpid()}.tmp"
        tmp.write_text(json.dumps({"server": _stamp(), "tools": tools}, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, home() / "old_name_tools.json")
    except OSError:
        pass


def renamed(tools: list) -> list:
    """The same tools with a first line that says where they live now; the arguments are untouched."""
    out = []
    for t in tools:
        first = next((ln.strip() for ln in str(t.get("description") or "").splitlines() if ln.strip()), "")
        out.append({**t, "description": f"Old name of {t.get('name')} in the {NEW_NAME} server, the same tool "
                                        f"(prefer that one when it is listed). {first}".strip()})
    return out


def note_call(tool: str) -> None:
    """One line per call made under the old name, so it is known when nothing uses it any more."""
    try:
        f = home() / "old_name_calls.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        if f.exists() and f.stat().st_size > LOG_MAX:
            os.replace(f, f.with_suffix(".1.jsonl"))
        with f.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "tool": tool,
                                 "folder": os.getcwd(), "app_pid": os.getppid()}, ensure_ascii=False) + "\n")
    except OSError:
        pass


class Real:
    """The real tool, started on the first call and closed when it is quiet. Messages go through as they are."""

    def __init__(self, send, hello: dict | None = None):
        self.send, self.hello, self.proc, self.lock = send, hello or {}, None, threading.RLock()
        self.waiting: dict = {}      # id of a request the real tool still has to answer -> True
        self.last = time.time()
        self.closing = False

    def _write(self, proc, msg: dict) -> None:
        proc.stdin.write((json.dumps(msg, ensure_ascii=False) + "\n").encode("utf-8"))
        proc.stdin.flush()

    def start(self):
        """The running process, starting it (with this app's own greeting) when there is none."""
        with self.lock:
            if self.proc and self.proc.poll() is None:
                return self.proc
            proc = subprocess.Popen([sys.executable, str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            params = self.hello or {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "neural-dna-old-name", "version": "1"}}
            self._write(proc, {"jsonrpc": "2.0", "id": "old-name-hello", "method": "initialize", "params": params})
            while True:
                line = proc.stdout.readline()
                if not line:
                    raise RuntimeError("the Neural DNA server did not start")
                try:
                    msg = json.loads(line)
                except ValueError:
                    continue
                if msg.get("id") == "old-name-hello":
                    if "error" in msg:
                        raise RuntimeError(str(msg["error"].get("message") or "the Neural DNA server refused to start"))
                    break
            self._write(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
            self.proc = proc
            threading.Thread(target=self._pump, args=(proc,), daemon=True).start()
            return proc

    def _pump(self, proc) -> None:
        for line in iter(proc.stdout.readline, b""):
            try:
                msg = json.loads(line)
            except ValueError:
                continue
            if "method" not in msg:
                self.waiting.pop(json.dumps(msg.get("id")), None)
            self.last = time.time()
            self.send(msg)
        with self.lock:   # it ended by itself: whoever still waits gets an answer instead of silence
            if self.proc is not proc:
                return
            self.proc = None
            lost, self.waiting = list(self.waiting), {}
        for key in lost:
            self.send({"jsonrpc": "2.0", "id": json.loads(key), "error": {
                "code": -32000, "message": "The Neural DNA server stopped before it answered. Call it again."}})

    def pass_on(self, msg: dict) -> None:
        with self.lock:
            self.last = time.time()
            if "method" in msg and "id" in msg:
                self.waiting[json.dumps(msg["id"])] = True
            try:
                self._write(self.start(), msg)
            except (OSError, RuntimeError, ValueError) as e:
                self.proc = None
                if self.waiting.pop(json.dumps(msg.get("id")), None):
                    self.send({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32000, "message": f"Neural DNA: {e}"}})

    def alive(self) -> bool:
        return bool(self.proc and self.proc.poll() is None)

    def close_when_quiet(self) -> None:
        while not self.closing:
            time.sleep(min(30.0, max(0.2, IDLE_S / 4)))
            with self.lock:
                if self.alive() and not self.waiting and time.time() - self.last > IDLE_S:
                    self.stop()

    def stop(self) -> None:
        with self.lock:
            proc, self.proc = self.proc, None
        if proc and proc.poll() is None:
            try:
                proc.stdin.close()
                proc.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                proc.kill()


def ask_tools() -> list:
    """The tool list, from the real tool itself."""
    got, done = [], threading.Event()

    def take(msg: dict) -> None:
        if msg.get("id") == "old-name-tools":
            got.extend((msg.get("result") or {}).get("tools") or [])
            done.set()

    real = Real(take)
    try:
        real.pass_on({"jsonrpc": "2.0", "id": "old-name-tools", "method": "tools/list", "params": {}})
        done.wait(60)
    finally:
        real.stop()
    if got:
        save_tools(got)
    return got


def serve() -> int:
    out, lock = sys.stdout.buffer, threading.Lock()

    def send(msg: dict) -> None:
        with lock:
            try:
                out.write((json.dumps(msg, ensure_ascii=False) + "\n").encode("utf-8"))
                out.flush()
            except (OSError, ValueError):
                pass

    real = Real(send)
    threading.Thread(target=real.close_when_quiet, daemon=True).start()
    for line in iter(sys.stdin.buffer.readline, b""):
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        if not isinstance(msg, dict):
            continue
        method, mid = msg.get("method"), msg.get("id")
        if method == "initialize":
            real.hello = msg.get("params") or {}
            want = str(real.hello.get("protocolVersion") or "")
            send({"jsonrpc": "2.0", "id": mid, "result": {
                "protocolVersion": want if want in PROTOCOLS else PROTOCOLS[-1],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "journal", "version": "old name of " + NEW_NAME},
                "instructions": f"This is the old name of the {NEW_NAME} server. Its tools are the same ones: use "
                                f"mcp__{NEW_NAME}__journal_* when they are listed; mcp__journal__journal_* keeps working."}})
        elif method == "ping":
            send({"jsonrpc": "2.0", "id": mid, "result": {}})
        elif method == "tools/list":
            tools = load_tools() or ask_tools()
            if tools:
                send({"jsonrpc": "2.0", "id": mid, "result": {"tools": renamed(tools)}})
            else:
                send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": "Neural DNA: the server did not list its tools"}})
        elif method and mid is None:                      # a notification: only the running tool cares
            if real.alive() and method != "notifications/initialized":
                real.pass_on(msg)
        elif method:
            if method == "tools/call":
                note_call(str((msg.get("params") or {}).get("name") or ""))
            real.pass_on(msg)
        elif real.alive():                                # the app's answer to something the real tool asked it
            real.pass_on(msg)
    real.closing = True
    real.stop()
    return 0


def report(days: int = 14) -> int:
    since, seen = time.strftime("%Y-%m-%d", time.gmtime(time.time() - days * 86400)), {}
    for f in (home() / "old_name_calls.1.jsonl", home() / "old_name_calls.jsonl"):
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for ln in lines:
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if r.get("at", "") >= since:
                key = (r["at"][:10], r.get("tool", ""), r.get("folder", ""))
                seen[key] = seen.get(key, 0) + 1
    if not seen:
        print(f"No call under the old name in the last {days} days: \"install_mod.py --drop-old-name\" can remove it.")
        return 0
    for (day, tool, folder), n in sorted(seen.items()):
        print(f"{day}  {n:4d}  {tool}  ({folder})")
    return 0


if __name__ == "__main__":
    if "--warm" in sys.argv:
        n = len(load_tools() or ask_tools())
        print(f"{n} tools kept for the old name")
        sys.exit(0 if n else 1)
    if "--report" in sys.argv:
        rest = [a for a in sys.argv[1:] if a.isdigit()]
        sys.exit(report(int(rest[0]) if rest else 14))
    sys.exit(serve())
