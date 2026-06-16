from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Page:
    path: str
    title: str
    content: str


class WikiStore:
    def __init__(self, root: Path):
        self.root = root

    def _page_paths(self) -> list[Path]:
        return sorted(path for path in self.root.rglob("*.md") if path.is_file())

    def list_pages(self) -> list[Page]:
        pages = []
        for path in self._page_paths():
            content = path.read_text(encoding="utf-8")
            title = self._title(content, path)
            pages.append(Page(self._relative(path), title, content))
        return pages

    def get_page(self, relative_path: str) -> Page:
        safe_path = self._safe_path(relative_path)
        content = safe_path.read_text(encoding="utf-8")
        return Page(self._relative(safe_path), self._title(content, safe_path), content)

    def search(self, query: str, limit: int = 8) -> list[dict[str, str]]:
        query = query.strip().lower()
        if not query:
            return []
        terms = [term for term in re.split(r"\s+", query) if term]
        results = []
        for page in self.list_pages():
            haystack = f"{page.title}\n{page.content}".lower()
            score = sum(haystack.count(term) for term in terms)
            if score:
                results.append({
                    "path": page.path,
                    "title": page.title,
                    "score": score,
                    "snippet": self._snippet(page.content, terms),
                })
        results.sort(key=lambda item: (-int(item["score"]), item["path"]))
        return results[:limit]

    def render_graph(self) -> str:
        lines = ["flowchart LR"]
        pages = self.list_pages()
        sources = [page for page in pages if page.path.startswith("sources/")]
        concepts = [page for page in pages if page.path.startswith("concepts/")]
        lines.append('    IDX["index.md"]')
        for source in sources:
            source_id = self._node_id(source.path)
            lines.append(f'    {source_id}["{self._escape(source.title)}"]')
            lines.append(f"    IDX --> {source_id}")
        for concept in concepts:
            concept_id = self._node_id(concept.path)
            lines.append(f'    {concept_id}["{self._escape(concept.title)}"]')
            for match in re.findall(r"\.\./sources/([^)]+\.md)", concept.content):
                source_path = f"sources/{match}"
                lines.append(f"    {self._node_id(source_path)} --> {concept_id}")
        return "\n".join(dict.fromkeys(lines))

    def _safe_path(self, relative_path: str) -> Path:
        clean = relative_path.replace("\\", "/").lstrip("/")
        path = (self.root / clean).resolve()
        root = self.root.resolve()
        if not str(path).startswith(str(root)) or not path.exists() or path.suffix != ".md":
            raise FileNotFoundError(relative_path)
        return path

    def _relative(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def _title(self, content: str, path: Path) -> str:
        for line in content.splitlines():
            if line.startswith("# "):
                return line[2:].strip()
        return path.stem

    def _snippet(self, content: str, terms: list[str]) -> str:
        compact = " ".join(content.split())
        lower = compact.lower()
        positions = [lower.find(term) for term in terms if lower.find(term) >= 0]
        if not positions:
            return compact[:180]
        start = max(min(positions) - 80, 0)
        return compact[start:start + 220]

    def _node_id(self, path: str) -> str:
        return "N_" + re.sub(r"[^a-zA-Z0-9]", "_", path)

    def _escape(self, text: str) -> str:
        return text.replace('"', "'")

