from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse


ROOT = Path(__file__).resolve().parents[2]
WIKI = ROOT / "wiki"
STATIC = Path(__file__).resolve().parent / "static"


def safe_wiki_path(relative: str) -> Path:
    clean = relative.replace("\\", "/").lstrip("/")
    path = (WIKI / clean).resolve()
    if not str(path).startswith(str(WIKI.resolve())) or path.suffix != ".md" or not path.exists():
        raise FileNotFoundError(relative)
    return path


def page_title(content: str, fallback: str) -> str:
    for line in content.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def list_pages() -> list[dict[str, str]]:
    pages = []
    for path in sorted(WIKI.rglob("*.md")):
        content = path.read_text(encoding="utf-8")
        pages.append({
            "path": path.relative_to(WIKI).as_posix(),
            "title": page_title(content, path.stem),
        })
    return pages


def search(query: str) -> list[dict[str, str]]:
    query = query.strip().lower()
    if not query:
        return []
    results = []
    for page in list_pages():
        content = safe_wiki_path(page["path"]).read_text(encoding="utf-8")
        haystack = f"{page['title']}\n{content}".lower()
        if query in haystack:
            compact = " ".join(content.split())
            position = max(haystack.find(query) - 60, 0)
            results.append({**page, "snippet": compact[position:position + 220]})
    return results[:20]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            return self.send_file(STATIC / "index.html")
        if parsed.path == "/api/pages":
            return self.send_json({"pages": list_pages()})
        if parsed.path == "/api/page":
            params = parse_qs(parsed.query)
            path = unquote(params.get("path", ["index.md"])[0])
            try:
                file_path = safe_wiki_path(path)
                content = file_path.read_text(encoding="utf-8")
                return self.send_json({"path": path, "title": page_title(content, file_path.stem), "content": content})
            except FileNotFoundError:
                return self.send_json({"error": "page not found"}, status=404)
        if parsed.path == "/api/search":
            params = parse_qs(parsed.query)
            return self.send_json({"results": search(params.get("q", [""])[0])})
        static_path = (STATIC / parsed.path.lstrip("/")).resolve()
        if str(static_path).startswith(str(STATIC.resolve())) and static_path.exists():
            return self.send_file(static_path)
        self.send_response(404)
        self.end_headers()

    def send_json(self, payload: dict, status: int = 200) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_file(self, path: Path) -> None:
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(path.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("Viewer running at http://127.0.0.1:8765")
    server.serve_forever()


if __name__ == "__main__":
    main()

