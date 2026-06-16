from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "raw" / "items"
WIKI_DIR = ROOT / "wiki"
SOURCE_DIR = WIKI_DIR / "sources"
EXTRACT_DIR = ROOT / "raw" / "extracted"
MANIFEST = ROOT / "manifest.json"


def slugify(name: str) -> str:
    value = name.lower()
    value = re.sub(r"\.[a-z0-9]+$", "", value)
    value = re.sub(r"^\d+\.\s*", "", value)
    value = re.sub(r"[^a-z0-9가-힣]+", "-", value)
    return value.strip("-") or "source"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except Exception:
        return "[PDF text extraction unavailable. Install pypdf or add a text/markdown file.]"
    reader = PdfReader(str(path))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        pages.append(f"--- Page {index} ---\n{page.extract_text() or ''}")
    return "\n\n".join(pages).strip()


def read_source(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return read_pdf(path)
    if path.suffix.lower() in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="replace")
    return f"[Unsupported file type: {path.suffix}]"


def clean(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def summary(text: str, limit: int = 420) -> str:
    compact = " ".join(text.split())
    if not compact:
        return "No extractable text was found. Review the raw source directly."
    return compact[:limit].rsplit(" ", 1)[0] + ("..." if len(compact) > limit else "")


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"project": "final-wiki-harness", "domain": "AI Agent Harness Patterns", "version": "0.1.0", "sources": []}


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

    manifest = load_manifest()
    seen = {}
    source_links = []
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw_files = sorted(p for p in RAW_DIR.iterdir() if p.is_file())
    active_slugs = {slugify(path.name) for path in raw_files}

    for stale in SOURCE_DIR.glob("*.md"):
        if stale.stem not in active_slugs:
            stale.unlink()
    for stale in EXTRACT_DIR.glob("*.txt"):
        if stale.stem not in active_slugs:
            stale.unlink()

    for path in raw_files:
        digest = sha256(path)
        slug = slugify(path.name)
        extracted = clean(read_source(path))
        extract_path = EXTRACT_DIR / f"{slug}.txt"
        source_page = SOURCE_DIR / f"{slug}.md"

        write(extract_path, extracted)
        write(source_page, f"""# {path.stem}

## Source Metadata

- Raw path: `raw/items/{path.name}`
- SHA-256: `{digest}`
- Extracted text: `raw/extracted/{slug}.txt`
- Ingested at: {now}

## Summary

{summary(extracted)}

## Key Ideas

- Review this section and promote durable ideas into `wiki/concepts/`.
- Use the raw source when extracted text is incomplete.

## Extract Preview

> {summary(extracted, 800)}
""")

        record = {
            "title": path.stem,
            "raw_path": f"raw/items/{path.name}",
            "wiki_page": f"wiki/sources/{slug}.md",
            "extract_path": f"raw/extracted/{slug}.txt",
            "sha256": digest,
            "updated_at": now,
        }
        seen[digest] = record
        source_links.append(f"- [{path.stem}](sources/{slug}.md)")

    manifest["sources"] = sorted(seen.values(), key=lambda item: item["raw_path"])
    manifest["updated_at"] = now
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    existing_concepts = sorted((WIKI_DIR / "concepts").glob("*.md")) if (WIKI_DIR / "concepts").exists() else []
    concept_links = "\n".join(f"- [{p.stem.replace('-', ' ').title()}](concepts/{p.name})" for p in existing_concepts)
    write(WIKI_DIR / "index.md", f"""# LLM Wiki

This wiki is generated from files in `raw/items/`.

- Last built: {now}
- Source count: {len(manifest["sources"])}
- MCP server: `tools/mcp_server/server.py`
- Viewer: `tools/viewer/server.py`

## Sources

{chr(10).join(source_links) if source_links else "- No sources yet. Add a file to `raw/items/` and run `python scripts/ingest.py`."}

## Concepts

{concept_links if concept_links else "- No concept pages yet."}
""")

    log = WIKI_DIR / "log.md"
    previous = log.read_text(encoding="utf-8") if log.exists() else "# Wiki Log\n"
    write(log, previous + f"\n## {now}\n\nIngested {len(manifest['sources'])} source file(s).\n")
    print(f"OK: ingested {len(manifest['sources'])} source file(s)")


if __name__ == "__main__":
    main()
