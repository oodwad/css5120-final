# Extension demo — the self-written MCP server

The course's sixth point is an extension we **designed and implemented**, not an
existing one. `mcp_server.py` is written from the protocol up: JSON-RPC 2.0 over
stdio, no dependencies, three read-only tools. This page is the 60-second demo
of it — what to run, what it prints, and the one sentence to say.

## Setup (once, before the talk)

```bat
cd C:\Users\bamboo\Desktop\Term3\5120\final
.venv\Scripts\activate
claude mcp add fixlist -- python mcp_server.py
claude mcp list
```

Expected: `claude mcp list` shows `fixlist` as connected. The repository also
ships `.mcp.json` (project scope), so a teammate or a judge can connect the same
way without inventing the command.

## The 60-second live demo

In a Claude Code session, ask:

> "Using the fixlist server, what should Spotify fix next, and which row is the least trustworthy?"

Three things happen, in order — point at each:

1. the client starts `mcp_server.py` and they shake hands (`initialize`);
2. `tools/list` comes back with `top_issues`, `issue_share`, `by_version`;
3. `top_issues` returns the ranked table — `product_experience` 58.6% first —
   and the AI answers in plain English **from data it did not have before**.

## Fallback (no Claude Code, no network, nothing to install)

```bat
python demo\mcp_client_check.py
```

This is a real second client: it starts the server as a subprocess and speaks to
it over stdio, printing the same handshake and the same two answers. Exit code 0
proves the wire protocol works end to end, not just the server's own self-test.

## The one sentence to say on stage

> The server is read-only and dependency-free, and the app and the coding agent
> ask the same three questions and get the same answer — because both read the
> same committed file.

## Where the three tools get their answers

| Tool | Question it answers | Source |
|---|---|---|
| `top_issues(limit, window)` | what to fix next, overall or per release | `out/fix_list.csv` |
| `issue_share(category)` | is one complaint rising, falling or flat | `out/fix_list.csv` |
| `by_version(window)` | which release a complaint comes from | `out/windows.csv` |

All three are read-only: no API key, no network, no write path, so there is
nothing a client can do through this server except ask.
