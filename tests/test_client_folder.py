"""One shared process serving many chats (the Vibedna Connector for desktop's local door): the project-scope rule
goes to the folder of the chat that asked (params._meta.vibedna_folder), not to the folder the process started in."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import server  # noqa: E402
from mcp.server.lowlevel.server import request_ctx  # noqa: E402
from mcp.shared.context import RequestContext  # noqa: E402
from mcp.types import RequestParams  # noqa: E402


def _as(folder: str, fn, *a, **kw):
    meta = RequestParams.Meta(**({"vibedna_folder": folder} if folder else {}))
    tok = request_ctx.set(RequestContext(request_id=1, meta=meta, session=None, lifespan_context=None))
    try:
        return fn(*a, **kw)
    finally:
        request_ctx.reset(tok)


def test_project_rule_goes_to_the_chats_folder(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    assert _as(str(a), server.journal_install_rule, scope="project")["would_write_to"] == str(a / "CLAUDE.md")
    assert _as(str(b), server.journal_install_rule, scope="project")["would_write_to"] == str(b / "CLAUDE.md")


def test_no_folder_or_a_missing_one_keeps_the_process_folder(tmp_path):
    here = Path.cwd() / "CLAUDE.md"
    assert _as("", server.journal_install_rule, scope="project")["would_write_to"] == str(here)
    assert _as(str(tmp_path / "gone"), server.journal_install_rule, scope="project")["would_write_to"] == str(here)
    assert server.journal_install_rule(scope="project")["would_write_to"] == str(here)
