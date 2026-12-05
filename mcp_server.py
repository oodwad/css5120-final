"""A read-only MCP server over the Fix List, in one file and no dependencies.

The course requires an extension we designed and implemented ourselves, so the
protocol is implemented here rather than imported: JSON-RPC 2.0 messages, one
per line, on stdin and stdout (the stdio transport every MCP client speaks).
Nothing is written to stdout except replies, because stdout is the wire.

Three tools, all read-only, all served from the two files `src/fixlist.py`
writes; no API key, no network, no corpus scan at call time:

    top_issues(limit, window)      the ranked fix list, overall or per window
    issue_share(category, window)  one category's share across the windows
    by_version(window)             the window table, or one window's full ranking

    python mcp_server.py            serve on stdin/stdout
    python mcp_server.py --selftest run the four client calls and print replies

Registering it with a client (either shape works):

    {"command": "python", "args": ["mcp_server.py"]}
    claude mcp add fixlist -- python C:\\path\\to\\mcp_server.py

Why a server instead of a script: the same three questions are asked twice - by
the coding agent while building the app, and by the app's own Fix List tab. One
read-only service answers both, and neither can drift from `out/fix_list.csv`.
"""

from __future__ import annotations

import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
FIX_LIST = ROOT / "out" / "fix_list.csv"
WINDOWS = ROOT / "out" / "windows.csv"

PROTOCOL = "2025-06-18"
SERVER_INFO = {"name": "spotify-fixlist", "version": "1.0.0"}

ISSUES = [
    "stability",
    "usability",
    "function_content",
    "monetisation",
    "service_governance",
]

TOOLS = [
    {
        "name": "top_issues",
        "description": (
            "The ranked list of what to fix next. Priority is share x mean severity, "
            "so a frequent and serious complaint outranks a frequent trivial one. "
            "Returns share (of the reviews in scope), mean_severity, priority, and "
            "whether the category is concentrated in the latest release. "
            "Call this first: it answers 'what should we fix in the next release?'."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "How many categories to return (default 5, max 5).",
                },
                "window": {
                    "type": "string",
                    "description": (
                        "A window label from by_version, e.g. 'W5 (latest)'. "
                        "Omit for the whole corpus."
                    ),
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "issue_share",
        "description": (
            "One category's share in every version window, so you can see whether a "
            "complaint is rising, falling or flat across the release history. "
            "Omit `category` to get all five at once. Includes n and a `read` note "
            "when a cell is too small to interpret."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ISSUES,
                    "description": "One of the five issue categories.",
                }
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "by_version",
        "description": (
            "The five version windows and their sizes, or - when a window is given - "
            "that window's full ranking. Answers 'which release is this complaint "
            "coming from?' without inventing a time series: the corpus has no dates, "
            "so build numbers stand in for time."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "window": {
                    "type": "string",
                    "description": "A window id such as W3, or its label from this tool's output.",
                }
            },
            "additionalProperties": False,
        },
    },
]


class ToolError(RuntimeError):
    """Bad input to a tool; reported back to the client instead of crashing."""


def _read(path: pathlib.Path) -> list[dict[str, str]]:
    if not path.exists():
        raise ToolError(
            f"{path.name} is missing - run `python -m src.fixlist` first "
            "(it reads out/rows.csv and writes both files)"
        )
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def fix_rows() -> list[dict[str, str]]:
    return _read(FIX_LIST)


def window_rows() -> list[dict[str, str]]:
    return _read(WINDOWS)


def _match_window(value: str) -> str:
    """Accept 'W5', 'W5 (latest)' or the label as printed."""
    rows = window_rows()
    wanted = value.strip().lower()
    for row in rows:
        if wanted in (row["window"].lower(), row["label"].lower()):
            return row["window"]
    known = ", ".join(f"{r['label']} [{r['window']}]" for r in rows)
    raise ToolError(f"unknown window {value!r}; known windows: {known}")


def _table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(out)


def tool_top_issues(arguments: dict) -> str:
    limit = arguments.get("limit", 5)
    if not isinstance(limit, int) or limit < 1:
        raise ToolError("limit must be a positive integer")
    limit = min(limit, 5)
    window = arguments.get("window")
    target = _match_window(window) if window else "all"

    rows = [
        r
        for r in fix_rows()
        if r["window"] == target and r["category"] in ISSUES and r["rank"]
    ]
    if not rows:
        raise ToolError(f"no ranked rows for window {window!r}")
    rows.sort(key=lambda r: int(r["rank"]))
    n_reviews = rows[0]["n_reviews"]

    body = []
    for r in rows[:limit]:
        latest = f"{float(r['share_from_latest']):.0%}" if r["share_from_latest"] else "-"
        body.append(
            [
                r["rank"],
                r["category"],
                f"{float(r['share']):.1%}",
                r["mean_severity"],
                r["priority"],
                latest,
                r["signal"] or "-",
                r["read"] or "-",
            ]
        )
    head = [
        "rank",
        "category",
        "share",
        "mean severity",
        "priority",
        "from latest",
        "signal",
        "caveat",
    ]
    scope = "the whole corpus" if target == "all" else rows[0]["window_label"]
    return (
        f"Fix list for {scope} ({n_reviews} reviews). Priority = share x mean severity.\n\n"
        + _table(head, body)
        + "\n\n`from latest` is the share of this category's reviews that come from the "
        "newest release window; `signal` says what that means against the corpus baseline."
    )


def tool_issue_share(arguments: dict) -> str:
    category = arguments.get("category")
    if category is not None and category not in ISSUES:
        raise ToolError(f"category must be one of: {', '.join(ISSUES)}")
    wanted = [category] if category else ISSUES

    rows = fix_rows()
    order = [r["window"] for r in window_rows()]
    body = []
    for name in wanted:
        line = [name]
        for window in ["all"] + order:
            hit = next(
                (r for r in rows if r["window"] == window and r["category"] == name), None
            )
            cell = "-" if hit is None else f"{float(hit['share']):.1%} (n={hit['n']})"
            line.append(cell)
        body.append(line)
    head = ["category", "all"] + [r["label"] for r in window_rows()]
    return (
        "Share of reviews by category and version window. Shares are within the window, "
        "so each column sums to 100% with `none` included.\n\n"
        + _table(head, body)
        + "\n\nA cell below n=10 is marked in the fix list; do not read a trend from it."
    )


def tool_by_version(arguments: dict) -> str:
    window = arguments.get("window")
    windows = window_rows()

    if not window:
        body = [
            [
                r["window"],
                r["label"],
                r["n_reviews"],
                f"{float(r['share']):.1%}",
                "yes" if r["is_latest"] == "True" else "no",
                r["versions"],
            ]
            for r in windows
        ]
        return (
            "The corpus has no dates, so build numbers stand in for time. 12 builds are "
            "grouped into 5 windows of at least 100 reviews each; the largest build holds "
            "271 reviews and the smallest holds 1, so a single build is not a usable unit.\n\n"
            + _table(
                ["window", "label", "n", "share of corpus", "latest?", "builds"], body
            )
        )

    target = _match_window(window)
    rows = [
        r for r in fix_rows() if r["window"] == target and r["category"] in ISSUES
    ]
    rows.sort(key=lambda r: int(r["rank"]))
    body = [
        [
            r["rank"],
            r["category"],
            f"{float(r['share']):.1%}",
            r["mean_severity"],
            r["priority"],
            r["read"] or "-",
        ]
        for r in rows
    ]
    label = next(w["label"] for w in windows if w["window"] == target)
    builds = next(w["versions"] for w in windows if w["window"] == target)
    return (
        f"Ranking inside {label} ({rows[0]['n_reviews']} reviews: {builds}).\n\n"
        + _table(["rank", "category", "share", "mean severity", "priority", "caveat"], body)
    )


HANDLERS = {
    "top_issues": tool_top_issues,
    "issue_share": tool_issue_share,
    "by_version": tool_by_version,
}


def handle(message: dict) -> dict | None:
    """One request in, one reply out. Notifications return None."""
    method = message.get("method", "")
    ident = message.get("id")

    if ident is None and method.startswith("notifications/"):
        return None

    if method == "initialize":
        asked = message.get("params", {}).get("protocolVersion")
        return {
            "jsonrpc": "2.0",
            "id": ident,
            "result": {
                "protocolVersion": asked if isinstance(asked, str) and asked else PROTOCOL,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": ident, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": ident, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = message.get("params", {})
        name = params.get("name")
        arguments = params.get("arguments") or {}
        handler = HANDLERS.get(name)
        if handler is None:
            return _error(ident, -32602, f"unknown tool {name!r}; available: {', '.join(HANDLERS)}")
        try:
            text = handler(arguments)
        except ToolError as exc:
            return {
                "jsonrpc": "2.0",
                "id": ident,
                "result": {"content": [{"type": "text", "text": str(exc)}], "isError": True},
            }
        except Exception as exc:  # a broken file must not take the server down
            return {
                "jsonrpc": "2.0",
                "id": ident,
                "result": {"content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}], "isError": True},
            }
        return {
            "jsonrpc": "2.0",
            "id": ident,
            "result": {"content": [{"type": "text", "text": text}], "isError": False},
        }

    return _error(ident, -32601, f"method not found: {method!r}")


def _error(ident, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": ident, "error": {"code": code, "message": message}}


def serve(stdin, stdout) -> int:
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            print(json.dumps(_error(None, -32700, f"parse error: {exc}")), file=stdout, flush=True)
            continue
        if not isinstance(message, dict):
            print(json.dumps(_error(None, -32600, "expected one JSON object")), file=stdout, flush=True)
            continue
        reply = handle(message)
        if reply is not None:
            print(json.dumps(reply), file=stdout, flush=True)
    return 0


SELFTEST = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize",
     "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "selftest", "version": "0"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
     "params": {"name": "top_issues", "arguments": {"limit": 3}}},
    {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
     "params": {"name": "issue_share", "arguments": {"category": "stability"}}},
    {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
     "params": {"name": "by_version", "arguments": {}}},
    {"jsonrpc": "2.0", "id": 6, "method": "tools/call",
     "params": {"name": "issue_share", "arguments": {"category": "not_a_category"}}},
]


def selftest() -> int:
    print(f"[selftest] {len(SELFTEST)} client messages")
    for message in SELFTEST:
        reply = handle(message)
        if reply is None:
            print(f"  {message['method']:<28} -> no reply (notification)")
            continue
        if "error" in reply:
            print(f"  {message['method']:<28} #{message.get('id')} -> error {reply['error']['code']}")
            continue
        result = reply.get("result", {})
        if "tools" in result:
            names = ", ".join(t["name"] for t in result["tools"])
            print(f"  {message['method']:<28} #{message.get('id')} -> tools: {names}")
            continue
        if "protocolVersion" in result:
            info = result.get("serverInfo", {})
            print(
                f"  {message['method']:<28} #{message.get('id')} -> {info.get('name')} "
                f"{info.get('version')} speaks {result['protocolVersion']}, "
                f"capabilities {sorted(result.get('capabilities', {}))}"
            )
            continue
        if "content" not in result:
            print(f"  {message['method']:<28} #{message.get('id')} -> {reply}")
            continue
        text = result["content"][0]["text"]
        flag = "isError" if result.get("isError") else "ok"
        print(f"  {message['method']:<28} #{message.get('id')} -> {flag}, {len(text)} chars")
        for line in text.splitlines()[:4]:
            print(f"      {line}")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        raise SystemExit(selftest())
    raise SystemExit(serve(sys.stdin, sys.stdout))
