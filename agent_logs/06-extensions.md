# Extensions — Skill, MCP server, sub-agent

## 1 · Skill

- **Asked:** can the pipeline be written so someone else can rerun it on another product?
- **Changed:** `SKILL.md` has frontmatter stating when to use it; a five-step table where each step names its command and what it buys (codebook → gold → corpus → measure → rank); the record contract as one JSON object; eight rules that must not be skipped — the codebook is the prompt, one label per review, the quote is checked rather than trusted, `parse_error` is not a category, gold first and model second, shares never counts, `none` is an answer, windows declared then checked; and a "where it breaks" list of five failures that happened here.
- **Got:** a procedure that travels; its paths were updated when the repository moved.

## 2 · MCP server

- **Asked:** the guide recommends an MCP server, and none is installed — can we write one?
- **Changed:** `mcp_server.py` implements JSON-RPC 2.0 over stdio in about 150 lines with no dependencies: `initialize`, `tools/list`, `tools/call`, notification silence and error replies, serving three read-only tools — `top_issues`, `issue_share`, `by_version` — over the fix list and the windows. `.mcp.json` registers it at project scope, and a second client starts the server as a subprocess and speaks to it over stdio.
- **Got:** a client reached the ranking and the window shares over stdio, exit 0. Dropped from the submission: the data is two local CSVs an agent can already read, so the server adds a protocol rather than access, and nothing it serves is invisible without it.

## 3 · Sub-agent

- **Asked:** can an agent name the dominant disagreement without touching either label set?
- **Changed:** `label-auditor.md` is a markdown definition in three parts — metadata (name, when to use it, the tools it may call); a system prompt (which three files to read, how to pair a hand label with a model label, keep only modes seen at least twice, emit one fixed table); boundaries (never re-label, never build a mode from one item). It gets read-only tools and the file paths in the handoff, because it cannot see the conversation.
- **Got:** 14 disagreements, 9 of them `product_experience → stability`, every one a working feature whose behaviour was wrong. That mode became v0.7.
