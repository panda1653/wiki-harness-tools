# Harness Rules

## Rule 1: Files Are The Database

The wiki database is the file system:

- `raw/items/` stores source material.
- `wiki/sources/` stores generated source pages.
- `wiki/concepts/` stores synthesized concept pages.
- `wiki/index.md` is the viewer and query entry point.

## Rule 2: Source Material Wins

If a generated wiki page conflicts with a raw file, trust the raw file.

## Rule 3: No Embedded API Keys

This project intentionally avoids direct LLM API keys. Agents may use subprocesses, MCP tools, hooks, or local scripts.

## Rule 4: Minimum Reproducible Loop

A new user must be able to complete this loop in under 30 minutes:

```text
add one file -> ingest -> validate -> run viewer -> inspect first wiki page
```

## Rule 5: Maintenance Is Visible

Every ingest appends to `wiki/log.md` and updates `manifest.json`.

