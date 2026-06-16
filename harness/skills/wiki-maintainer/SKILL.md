# Wiki Maintainer Skill

Use this skill when maintaining or extending this repository's LLM Wiki.

## Steps

1. Inspect `manifest.json` and `wiki/index.md`.
2. Check whether new files exist under `raw/items/`.
3. Run `python scripts/ingest.py`.
4. Run `python scripts/validate.py`.
5. Review changed source pages under `wiki/sources/`.
6. Use `tools/mcp_server/server.py` tools for search and retrieval.

## Output Expectations

- New raw items have source pages.
- `wiki/index.md` links to the new source pages.
- `wiki/log.md` records the ingest.
- The viewer can show the updated wiki.

