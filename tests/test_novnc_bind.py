"""The noVNC bridge must listen on loopback, whatever the environment says."""

from __future__ import annotations

import ast
import importlib.util
import os
import sys
from pathlib import Path

os.environ["DESKTOP_ACT_REAP_INTERVAL"] = "0"
os.environ["DESKTOP_ACT_RELEASE_ON_EXIT"] = "0"
# A widening attempt in the environment must not reach the argv.
os.environ["DESKTOP_ACT_NOVNC_BIND_HOST"] = "0.0.0.0"

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "mcp-server" / "server.py"

spec = importlib.util.spec_from_file_location("desktop_act_server_bind", SERVER)
assert spec and spec.loader
mod = importlib.util.module_from_spec(spec)
sys.modules["desktop_act_server_bind"] = mod

try:
    import fastmcp  # noqa: F401
except ImportError:  # pragma: no cover
    import types

    fake = types.ModuleType("fastmcp")

    class _FastMCP:
        def __init__(self, *a, **k):
            pass

        def tool(self, *a, **k):
            def deco(fn):
                return fn

            return deco

        def run(self):
            pass

    fake.FastMCP = _FastMCP
    sys.modules["fastmcp"] = fake

spec.loader.exec_module(mod)


def test_listen_argument_carries_loopback_host():
    mod.BIN["websockify"] = "/usr/bin/websockify"
    cmd = mod._websockify_cmd(6082, 5950)
    assert cmd == ["/usr/bin/websockify", "127.0.0.1:6082", "127.0.0.1:5950"]


def test_environment_cannot_widen_the_bind():
    assert mod.NOVNC_BIND_HOST == "127.0.0.1"
    assert mod._websockify_cmd(6080, 5900)[1].startswith("127.0.0.1:")


def test_every_websockify_spawn_uses_the_helper():
    """No callsite may build its own argv, which is how a bare port returns."""
    tree = ast.parse(SERVER.read_text())
    helper_calls = 0
    bare = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "_websockify_cmd":
                helper_calls += 1
        # BIN["websockify"] inside a list literal is a hand-built argv.
        if isinstance(node, ast.List):
            for elt in node.elts:
                if (
                    isinstance(elt, ast.Subscript)
                    and isinstance(elt.value, ast.Name)
                    and elt.value.id == "BIN"
                    and isinstance(elt.slice, ast.Constant)
                    and elt.slice.value == "websockify"
                ):
                    bare.append(node.lineno)
    # Linux pool and the macOS Screen Sharing bridge.
    assert helper_calls == 2
    # Only the helper itself builds the argv.
    assert len(bare) == 1
