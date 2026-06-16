from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    errors = []
    manifest = ROOT / "manifest.json"
    if not manifest.exists():
        errors.append("missing manifest.json")
    else:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for item in data.get("sources", []):
            for key in ["raw_path", "wiki_page", "extract_path"]:
                if not (ROOT / item[key]).exists():
                    errors.append(f"missing {key}: {item[key]}")

    for required in [
        "AGENTS.md",
        "RULES.md",
        "README.md",
        "wiki/index.md",
        "tools/mcp_server/server.py",
        "tools/viewer/server.py",
        "harness/skills/wiki-maintainer/SKILL.md",
        "harness/hooks/on_ingest.ps1",
    ]:
        if not (ROOT / required).exists():
            errors.append(f"missing {required}")

    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("OK: final wiki harness is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())

