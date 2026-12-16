#!/usr/bin/env python3
"""Wrap Weavon's HTML book sidebar in a native <details> element.

Weavon's book writer emits the sidebar (book title, author, search box and
TOC) directly inside <aside class="sidebar">. This script wraps that content
in <details open><summary>Table of Contents</summary> so mobile readers can
collapse it. The toggle is only meant for narrow screens: styles/book.css
hides the summary on wider screens, and a tiny inline script keeps the
element open there, collapsed on narrow screens (also when the window is
resized across the breakpoint), and collapses it after a TOC or search link
is tapped on a narrow screen. Without JavaScript it simply stays open.
"""

from __future__ import annotations

import pathlib
import re
import sys


SIDEBAR_RE = re.compile(
    r'(<aside\s+class="sidebar"[^>]*>)(.*?)(</aside>)',
    re.IGNORECASE | re.DOTALL,
)

# Must match the mobile breakpoint in styles/book.css (and Weavon's own).
MOBILE_QUERY = "(max-width: 800px)"

COLLAPSE_SCRIPT = (
    "<script>(function(){"
    "var d=document.getElementById('book-toc-details');"
    f"var m=window.matchMedia('{MOBILE_QUERY}');"
    "function sync(){d.open=!m.matches;}"
    "sync();"
    "if(m.addEventListener)m.addEventListener('change',sync);"
    "else if(m.addListener)m.addListener(sync);"
    "d.addEventListener('click',function(e){"
    "if(m.matches&&e.target.closest('a[href^=\"#\"]'))d.open=false;"
    "});"
    "})();</script>"
)


def wrap_sidebar(html_path: pathlib.Path) -> bool:
    html_text = html_path.read_text(encoding="utf-8")
    if 'id="book-toc-details"' in html_text:
        return False

    def repl(m: re.Match[str]) -> str:
        open_tag, inner, close_tag = m.groups()
        return (
            f"{open_tag}\n"
            '<details id="book-toc-details" class="toc-details" open>\n'
            "  <summary>Table of Contents</summary>\n"
            f"  {inner.strip()}\n"
            "</details>\n"
            f"{COLLAPSE_SCRIPT}\n"
            f"{close_tag}"
        )

    updated, count = SIDEBAR_RE.subn(repl, html_text, count=1)
    if count == 0:
        return False
    html_path.write_text(updated, encoding="utf-8")
    return True


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} PATH/TO/index.html", file=sys.stderr)
        return 2
    html_path = pathlib.Path(sys.argv[1])
    if wrap_sidebar(html_path):
        print(f"Wrapped sidebar in <details> in {html_path}")
    else:
        print(f"Skipped {html_path}: no <aside class=\"sidebar\"> or already wrapped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
