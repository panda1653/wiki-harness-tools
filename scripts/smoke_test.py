from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "ingest.py")], cwd=ROOT)
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "validate.py")], cwd=ROOT)
    sys.path.insert(0, str(ROOT / "tools" / "mcp_server"))
    from wiki_store import WikiStore

    store = WikiStore(ROOT / "wiki")
    pages = store.list_pages()
    assert pages, "no wiki pages found"
    results = store.search("agent")
    assert results, "expected search results"
    graph = store.render_graph()
    assert "flowchart LR" in graph
    print(f"OK: smoke test passed with {len(pages)} page(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

