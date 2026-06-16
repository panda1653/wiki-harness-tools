from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo" / "wiki_viewer_demo.png"


def font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/malgunbd.ttf" if bold else "C:/Windows/Fonts/malgun.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def rounded(draw, box, fill, outline="#d8e0ea"):
    draw.rounded_rectangle(box, radius=10, fill=fill, outline=outline, width=2)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1400, 850), "#f4f6f8")
    draw = ImageDraw.Draw(img)
    title = font(36, True)
    h2 = font(22, True)
    body = font(17)
    small = font(14)

    draw.rectangle((0, 0, 1400, 108), fill="#172033")
    draw.text((34, 28), "LLM Wiki Harness", fill="white", font=title)
    draw.text((36, 73), "File-backed LLM Wiki + MCP tools + reusable agent harness", fill="#cbd8e6", font=body)
    rounded(draw, (980, 28, 1348, 78), "#ffffff", "#6f89aa")
    draw.text((1000, 43), "Search wiki pages...", fill="#667789", font=body)

    rounded(draw, (28, 138, 330, 790), "white")
    rounded(draw, (354, 138, 1008, 790), "white")
    rounded(draw, (1032, 138, 1372, 790), "white")

    draw.text((54, 166), "Pages", fill="#17202a", font=h2)
    pages = ["LLM Wiki", "Harness Engineering", "Model Context Protocol", "Agent Specifications", "Loops And Hooks"]
    y = 214
    for page in pages:
        draw.rounded_rectangle((54, y, 304, y + 42), radius=6, fill="#eef6fb")
        draw.text((68, y + 11), page, fill="#155b7e", font=small)
        y += 52

    draw.text((386, 166), "wiki/index.md", fill="#607080", font=small)
    draw.text((386, 204), "LLM Wiki", fill="#17202a", font=title)
    body_lines = [
        "This wiki is generated from files in raw/items/.",
        "",
        "Sources",
        "- Vibe coding and Agent coding",
        "- Harness and Skills",
        "- Model Context Protocol",
        "",
        "Concepts",
        "- Harness Engineering",
        "- Tool Abstraction",
        "- Automation",
    ]
    y = 264
    for line in body_lines:
        draw.text((386, y), line, fill="#2e3b48", font=body if line else small)
        y += 34

    draw.text((1060, 166), "Tool Flow", fill="#17202a", font=h2)
    flow = [
        "raw/items -> ingest.py",
        "wiki/*.md -> MCP tools",
        "viewer API -> browser",
        "skill/hook -> validation",
    ]
    y = 214
    for item in flow:
        draw.rectangle((1060, y, 1342, y + 58), fill="#f7fafc", outline="#cbd8e6")
        draw.rectangle((1060, y, 1068, y + 58), fill="#2f7895")
        draw.text((1084, y + 18), item, fill="#24313d", font=small)
        y += 76

    draw.text((1060, 548), "MCP Tools", fill="#17202a", font=h2)
    for i, tool in enumerate(["list_pages", "search_wiki", "get_page", "render_graph"]):
        draw.rounded_rectangle((1060, 594 + i * 38, 1228, 624 + i * 38), radius=15, fill="#e8f2ff")
        draw.text((1074, 600 + i * 38), tool, fill="#174f7a", font=small)

    img.save(OUT)
    print(f"Created {OUT}")


if __name__ == "__main__":
    main()

