"""A minimal, dependency-free MCP client over a real stdio pipe.

`mcp_server.py --selftest` calls its own handler in-process; this script is a
genuine second client: it starts the server as a subprocess and talks to it over
stdin/stdout exactly as Claude Code would — initialize, a notification, tools
list, then two tool calls — and prints the answers.

It is the fallback for the live demo: when a full MCP client is not installed,
this one command still shows the wire protocol working, not just a self-test.

    python demo/mcp_client_check.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1] / "mcp_server.py"


def send(proc, msg) -> None:
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()


def recv(proc) -> dict:
    while True:
        line = proc.stdout.readline()
        if not line:
            raise RuntimeError("server closed stdout unexpectedly")
        return json.loads(line)


def main() -> int:
    proc = subprocess.Popen(
        [sys.executable, str(SERVER)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )

    send(proc, {
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                   "clientInfo": {"name": "demo-client", "version": "0"}},
    })
    r = recv(proc)
    print(f"[initialize] {r['result']['serverInfo']['name']} "
          f"{r['result']['serverInfo']['version']} speaks {r['result']['protocolVersion']}")

    send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})

    send(proc, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tools = recv(proc)["result"]["tools"]
    print(f"[tools/list] {', '.join(t['name'] for t in tools)}")

    print("\n[Q] What should Spotify fix next?\n")
    send(proc, {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                "params": {"name": "top_issues", "arguments": {"limit": 3}}})
    r = recv(proc)
    print(r["result"]["content"][0]["text"])

    print("\n[Q] Is the stability complaint rising across releases?\n")
    send(proc, {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                "params": {"name": "issue_share", "arguments": {"category": "stability"}}})
    r = recv(proc)
    print(r["result"]["content"][0]["text"])

    proc.stdin.close()
    proc.wait(timeout=5)
    return proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())
