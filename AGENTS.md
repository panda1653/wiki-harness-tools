# Agent Operating Guide

This repository is an executable harness that combines:

- LLM Wiki storage
- MCP wiki tools
- a local viewer
- reusable agent rules, skill, and hook

## Canonical Flow

1. Put source files into `raw/items/`.
2. Run `python scripts/ingest.py`.
3. Run `python scripts/validate.py`.
4. Run `python tools/viewer/server.py`.
5. Open `http://127.0.0.1:8765`.
6. Use MCP tools from `tools/mcp_server/server.py` when an agent needs structured access.

## Agent Permissions

Allowed:

- Read `wiki/**/*.md`.
- Read `raw/items/*`.
- Run repository scripts.
- Add generated source pages under `wiki/sources/`.
- Update `wiki/index.md`, `wiki/log.md`, and `manifest.json`.

Not allowed:

- Delete raw user files.
- Store API keys in the repository.
- Depend on hidden chat memory as a knowledge base.
- Call external services during the default workflow.

## Query Policy

For user questions:

1. Search the wiki through MCP `search_wiki`.
2. Retrieve pages with `get_page`.
3. Cite Markdown paths in the answer.
4. If a reusable explanation appears, suggest adding it as a concept page.

