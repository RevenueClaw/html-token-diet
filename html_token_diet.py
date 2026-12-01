#!/usr/bin/env python3
"""html-token-diet — strip HTML boilerplate down to token-lean Markdown.

Feeding raw scraped HTML into an LLM wastes 60-80% of your input tokens on
scripts, styles, nav chrome, and whitespace. This ~60-line stdlib-only tool
removes them and keeps headings, lists, links, and paragraph text as clean
Markdown. No network access, no dependencies.

Usage:
    python3 html_token_diet.py page.html > page.md
    curl -s https://example.com | python3 html_token_diet.py > page.md
"""
import argparse
import re
import sys
from html.parser import HTMLParser

SKIP = {"script", "style", "noscript", "svg", "iframe", "nav", "footer", "header", "form"}
HEAD = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### ", "h5": "##### ", "h6": "###### "}
BLOCK = {"p", "div", "section", "article", "ul", "ol", "table", "tr", "br", "blockquote"}


class Diet(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip_depth, self.link = [], 0, None

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip_depth += 1
        elif tag in HEAD:
            self.out.append("\n\n" + HEAD[tag])
        elif tag == "li":
            self.out.append("\n- ")
        elif tag == "a":
            self.link = dict(attrs).get("href") or ""
            self.out.append("[")
        elif tag in BLOCK:
            self.out.append("\n\n")

    def handle_endtag(self, tag):
        if tag in SKIP and self.skip_depth:
            self.skip_depth -= 1
        elif tag == "a" and self.link is not None:
            self.out.append(f"]({self.link})")
            self.link = None
        elif tag in HEAD or tag in BLOCK:
            self.out.append("\n\n")

    def handle_data(self, data):
        if not self.skip_depth and data.strip():
            self.out.append(re.sub(r"\s+", " ", data))


def convert(html: str) -> str:
    d = Diet()
    d.feed(html)
    md = "".join(d.out)
    md = re.sub(r"[ \t]{2,}", " ", md)          # collapse inline runs
    md = re.sub(r"\n{3,}", "\n\n", md)          # collapse blank lines
    return md.strip()


def main():
    ap = argparse.ArgumentParser(description="HTML -> token-lean Markdown (stdlib only).")
    ap.add_argument("src", nargs="?", help="HTML file to read; omit to read stdin")
    args = ap.parse_args()
    raw = open(args.src, encoding="utf-8", errors="replace").read() if args.src else sys.stdin.read()
    print(convert(raw))


if __name__ == "__main__":
    main()
