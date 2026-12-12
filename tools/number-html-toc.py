#!/usr/bin/env python3
"""Add section numbers to Weavon's HTML sidebar TOC.

Weavon's book mode adds data-number="..." to numbered headings in the body
(<h1 data-number="1" id="background">), but leaves the sidebar <nav id="book-toc">
links unnumbered. This script copies each heading's data-number into its
matching sidebar TOC link.
"""

from __future__ import annotations

import pathlib
import re
import sys


HEADING_RE = re.compile(r"<h[1-6]\b([^>]*)>", re.IGNORECASE | re.DOTALL)
DATA_NUM_RE = re.compile(r'\bdata-number="([^"]+)"')
ID_ATTR_RE = re.compile(r'\bid="([^"]+)"')
TOC_NAV_RE = re.compile(
    r'(<nav\s+id="book-toc"[^>]*>)(.*?)(</nav>)',
    re.IGNORECASE | re.DOTALL,
)
TOC_LINK_RE = re.compile(r'<a\s+href="#([^"]+)">', re.IGNORECASE)


def number_sidebar_toc(html_path: pathlib.Path) -> int:
    html_text = html_path.read_text(encoding="utf-8")

    num_by_id: dict[str, str] = {}
    for m in HEADING_RE.finditer(html_text):
        attrs = m.group(1)
        num_m = DATA_NUM_RE.search(attrs)
        id_m = ID_ATTR_RE.search(attrs)
        if num_m and id_m:
            num_by_id[id_m.group(1)] = num_m.group(1)

    if not num_by_id:
        return 0

    count = 0

    def repl_nav(nav_m: re.Match[str]) -> str:
        def repl_link(link_m: re.Match[str]) -> str:
            nonlocal count
            target_id = link_m.group(1)
            num = num_by_id.get(target_id)
            if not num:
                return link_m.group(0)
            count += 1
            return f'{link_m.group(0)}<span class="toc-section-number">{num}</span> '

        inner = TOC_LINK_RE.sub(repl_link, nav_m.group(2))
        return f"{nav_m.group(1)}{inner}{nav_m.group(3)}"

    updated = TOC_NAV_RE.sub(repl_nav, html_text, count=1)
    html_path.write_text(updated, encoding="utf-8")
    return count


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} PATH/TO/index.html", file=sys.stderr)
        return 2
    html_path = pathlib.Path(sys.argv[1])
    count = number_sidebar_toc(html_path)
    print(f"Numbered {count} sidebar TOC item(s) in {html_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
