from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from wiki_store import WikiStore


ROOT = Path(__file__).resolve().parents[2]
STORE = WikiStore(ROOT / "wiki")


TOOLS = [
    {
        "name": "list_pages",
        "description": "List Markdown wiki pages available in the file-system wiki database.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "search_wiki",
        "description": "Search wiki pages by keyword.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "limit": {"type": "integer", "default": 8},
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_page",
        "description": "Read a single Markdown wiki page by relative path.",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "render_graph",
        "description": "Render a Mermaid graph of wiki source and concept pages.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def tool_result(payload: Any) -> dict[str, Any]:
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(payload, ensure_ascii=False, indent=2),
            }
        ]
    }


def handle(method: str, params: dict[str, Any] | None) -> Any:
    params = params or {}
    if method == "initialize":
        return {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "assignment2-mcp-wiki-tool", "version": "0.1.0"},
        }
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "list_pages":
            pages = STORE.list_pages()
            return tool_result({"count": len(pages), "pages": [{"path": p.path, "title": p.title} for p in pages]})
        if name == "search_wiki":
            return tool_result({"results": STORE.search(str(args.get("query", "")), int(args.get("limit", 8)))})
        if name == "get_page":
            page = STORE.get_page(str(args.get("path", "")))
            return tool_result({"path": page.path, "title": page.title, "content": page.content})
        if name == "render_graph":
            return tool_result({"mermaid": STORE.render_graph()})
        raise ValueError(f"Unknown tool: {name}")
    if method == "notifications/initialized":
        return None
    raise ValueError(f"Unknown method: {method}")


def read_message() -> dict[str, Any] | None:
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        line = line.decode("ascii").strip()
        if not line:
            break
        key, value = line.split(":", 1)
        headers[key.lower()] = value.strip()
    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None
    body = sys.stdin.buffer.read(length)
    return json.loads(body.decode("utf-8"))


def send_message(payload: dict[str, Any]) -> None:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(data)}\r\n\r\n".encode("ascii"))
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def main() -> None:
    while True:
        message = read_message()
        if message is None:
            break
        request_id = message.get("id")
        try:
            result = handle(message.get("method", ""), message.get("params"))
            if request_id is not None and result is not None:
                send_message({"jsonrpc": "2.0", "id": request_id, "result": result})
        except Exception as exc:
            if request_id is not None:
                send_message({
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32000, "message": str(exc)},
                })


if __name__ == "__main__":
    main()
