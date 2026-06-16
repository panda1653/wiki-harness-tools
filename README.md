# LLM Wiki Harness

An executable source-code project that combines:

- a reusable **agent harness**
- a file-backed **LLM Wiki**
- an **MCP server** for agent tool access
- a local **wiki viewer**

This repository is designed so a new user can clone it, add one source file, generate a first wiki page, and view it in a browser within 30 minutes.

## Quick Start: Make Your First Wiki Page

### 1. Requirements

- Python 3.10+
- Optional for PDF extraction: `pypdf`

No API key is required.

### 2. Add One Source File

Put one `.txt`, `.md`, or `.pdf` file into:

```text
raw/items/
```

Example:

```powershell
Copy-Item .\my-note.txt .\raw\items\
```

### 3. Build The Wiki

```powershell
python .\scripts\ingest.py
```

This creates or updates:

- `raw/extracted/*.txt`
- `wiki/sources/*.md`
- `wiki/index.md`
- `wiki/log.md`
- `manifest.json`

### 4. Validate

```powershell
python .\scripts\validate.py
```

Expected output:

```text
OK: final wiki harness is valid
```

### 5. Run Viewer

```powershell
python .\tools\viewer\server.py
```

Open:

```text
http://127.0.0.1:8765
```

You should see the generated wiki page in the left page list and can search it from the top bar.

## MCP Tools

The MCP server is:

```text
tools/mcp_server/server.py
```

Run it with:

```powershell
python .\tools\mcp_server\server.py
```

It exposes these tools to an agent:

| Tool | What It Does |
| --- | --- |
| `list_pages` | Lists Markdown wiki pages |
| `search_wiki` | Searches wiki pages by keyword |
| `get_page` | Reads one wiki page by relative path |
| `render_graph` | Produces a Mermaid graph of source-concept links |

## Source Ingestion To Viewer Flow

```mermaid
flowchart LR
    Raw["raw/items/*"] --> Ingest["scripts/ingest.py"]
    Ingest --> Wiki["wiki/*.md"]
    Wiki --> MCP["tools/mcp_server"]
    Wiki --> Viewer["tools/viewer"]
    Agent["AI Agent"] --> MCP
    User["User Browser"] --> Viewer
```

## Harness Package

Harness files:

- `AGENTS.md`: agent operating guide
- `RULES.md`: repository rules
- `harness/skills/wiki-maintainer/SKILL.md`: reusable skill
- `harness/hooks/on_ingest.ps1`: validation hook

The skill/hook satisfy the final assignment requirement for one reusable harness extension.

## Project Layout

```text
.
├── AGENTS.md
├── RULES.md
├── README.md
├── manifest.json
├── raw/
│   ├── items/
│   └── extracted/
├── wiki/
│   ├── index.md
│   ├── schema.md
│   ├── sources/
│   └── concepts/
├── tools/
│   ├── mcp_server/
│   └── viewer/
├── harness/
│   ├── skills/
│   └── hooks/
├── scripts/
└── demo/
```

## Verification

Run:

```powershell
python .\scripts\validate.py
python .\scripts\smoke_test.py
```

## GitHub Publication Checklist

1. Create a public GitHub repository.
2. Avoid sensitive course/location keywords in the repo name if you do not want it to be searchable.
3. Push this folder as the repository root.
4. Confirm the repository is public. Private repositories receive 0 points.
5. Submit the required text:

```text
<student id>
<name>
<github repository URL>
<public: yes / no>
```

See `PUBLISHING.md` for exact git commands.
