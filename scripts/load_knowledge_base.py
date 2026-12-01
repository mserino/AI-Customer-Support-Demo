"""Load Markdown entries into memory; running this module only previews counts."""

from pathlib import Path
import re

KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parents[1] / "knowledge_base"


def parse(path: Path) -> list[tuple[str, str, str]]:
    """Return (section slug, entry title, content) for each level-two heading."""
    text = path.read_text(encoding="utf-8")
    headings = list(re.finditer(r"^##[ \t]+(.+)$", text, re.MULTILINE))
    if not headings:
        raise ValueError(f"{path}: no level-two entry headings")
    rows = []
    titles = set()
    for index, heading in enumerate(headings):
        title = heading.group(1).strip()
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        content = text[heading.end():end].strip()
        if not title or not content:
            raise ValueError(f"{path}: empty title or content")
        if title in titles:
            raise ValueError(f"{path}: duplicate title {title!r}")
        titles.add(title)
        rows.append((path.stem, title, content))
    return rows


def load(directory: Path = KNOWLEDGE_BASE_DIR) -> list[tuple[str, str, str]]:
    paths = sorted(directory.glob("*.md"))
    if not paths:
        raise ValueError(f"No Markdown files found in {directory}")
    return [row for path in paths for row in parse(path)]


def main() -> None:
    from collections import Counter

    rows = load()
    for section, count in Counter(row[0] for row in rows).items():
        print(f"{section}: {count} entries")
    print(f"Total: {len(rows)} entries (no database changes)")


if __name__ == "__main__":
    main()
