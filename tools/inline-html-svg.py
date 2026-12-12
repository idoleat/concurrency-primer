#!/usr/bin/env python3
"""Inline local SVG <img> figures inside Weavon's generated HTML book.

Weavon's HTML book writer emits <img src="images/foo.svg" alt="..." />.
In browsers, text inside <img>-referenced SVGs is not selectable. This script
replaces each local SVG <img> inside dist/index.html with the inline <svg>
markup (scoping internal XML IDs per figure so multiple SVGs on the same page
never collide) while preserving <figure id="..."> and <figcaption>.
"""

from __future__ import annotations

import html
import pathlib
import re
import sys


IMG_SVG_RE = re.compile(
    r'<img\s+([^>]*?src="(?P<src>[^"]+\.svg)"[^>]*?)\s*/?>',
    re.IGNORECASE,
)
ALT_RE = re.compile(r'alt="([^"]*)"', re.IGNORECASE)
SVG_OPEN_RE = re.compile(r"<svg\b([^>]*)>", re.IGNORECASE | re.DOTALL)
XML_PROLOG_RE = re.compile(
    r"^\s*(?:<\?xml[^>]*\?>\s*)?(?:<!DOCTYPE[^>]*>\s*)?",
    re.IGNORECASE | re.DOTALL,
)
ID_ATTR_RE = re.compile(r'\bid="([^"]+)"')


def scope_svg_ids(svg_text: str, prefix: str) -> str:
    """Prefix all id="..." attributes and their internal references."""
    ids = set(ID_ATTR_RE.findall(svg_text))
    if not ids:
        return svg_text

    # Replace longest IDs first to avoid partial prefix collisions.
    for orig_id in sorted(ids, key=len, reverse=True):
        new_id = f"{prefix}-{orig_id}"
        svg_text = svg_text.replace(f'id="{orig_id}"', f'id="{new_id}"')
        svg_text = svg_text.replace(f"url(#{orig_id})", f"url(#{new_id})")
        svg_text = svg_text.replace(f'href="#{orig_id}"', f'href="#{new_id}"')
        svg_text = svg_text.replace(f'xlink:href="#{orig_id}"', f'xlink:href="#{new_id}"')
    return svg_text


def inline_svgs(html_path: pathlib.Path) -> int:
    base_dir = html_path.parent
    content = html_path.read_text(encoding="utf-8")
    counter = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal counter
        attrs = match.group(1)
        src = html.unescape(match.group("src"))
        if src.startswith(("http://", "https://", "data:")):
            return match.group(0)

        svg_path = (base_dir / src).resolve()
        try:
            svg_path.relative_to(base_dir.resolve())
        except ValueError:
            return match.group(0)

        if not svg_path.is_file():
            return match.group(0)

        raw_svg = svg_path.read_text(encoding="utf-8")
        raw_svg = XML_PROLOG_RE.sub("", raw_svg).strip()

        counter += 1
        raw_svg = scope_svg_ids(raw_svg, f"svgfig{counter}")

        alt_match = ALT_RE.search(attrs)
        alt_text = alt_match.group(1) if alt_match else ""

        def add_svg_attrs(svg_open: re.Match[str]) -> str:
            existing = svg_open.group(1)
            extra = []
            if 'role=' not in existing:
                extra.append('role="img"')
            if alt_text and 'aria-label=' not in existing:
                extra.append(f'aria-label="{alt_text}"')
            suffix = (" " + " ".join(extra)) if extra else ""
            return f"<svg{existing}{suffix}>"

        return SVG_OPEN_RE.sub(add_svg_attrs, raw_svg, count=1)

    updated = IMG_SVG_RE.sub(repl, content)
    html_path.write_text(updated, encoding="utf-8")
    return counter


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} PATH/TO/index.html", file=sys.stderr)
        return 2
    html_path = pathlib.Path(sys.argv[1])
    count = inline_svgs(html_path)
    print(f"Inlined {count} SVG figure(s) into {html_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
