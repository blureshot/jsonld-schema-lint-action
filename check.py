"""Catch missing structured data fields in HTML scripts or JSON-LD files."""

import argparse
import csv
import json
import os
import sys
from html.parser import HTMLParser
from pathlib import Path


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = []
        self.active = False

    def handle_starttag(self, tag, attrs):
        if (
            tag == "script"
            and (dict(attrs).get("type") or "").split(";")[0].strip().lower()
            == "application/ld+json"
        ):
            self.active = True
            self.blocks.append("")

    def handle_data(self, data):
        if self.active:
            self.blocks[-1] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False


RULES = {
    "Article": ["headline", "author", "datePublished"],
    "NewsArticle": ["headline", "author", "datePublished"],
    "BlogPosting": ["headline", "author", "datePublished"],
    "Product": ["name", "offers"],
    "Organization": ["name", "url"],
    "Person": ["name"],
    "Event": ["name", "startDate", "location"],
    "Recipe": ["name", "image"],
    "FAQPage": ["mainEntity"],
    "BreadcrumbList": ["itemListElement"],
}


def node(data, context=False):
    if isinstance(data, list) and data:
        for item in data:
            yield from node(item, context)
        return
    if not isinstance(data, dict):
        yield "expected a JSON-LD object"
        return
    context = context or bool(data.get("@context"))
    if "@graph" in data:
        yield from node(data["@graph"], context)
        if "@type" not in data:
            return
    if not context:
        yield "missing @context"
    kinds = data.get("@type")
    if not isinstance(kinds, list):
        kinds = [kinds]
    if not kinds:
        yield "missing @type"
    for kind in kinds:
        if not isinstance(kind, str) or not kind.strip():
            yield "missing @type"
            continue
        for key in RULES.get(kind.split("/")[-1], []):
            if not data.get(key) or not str(data[key]).strip():
                yield "missing " + key


def check(path):
    raw = path.read_text(encoding="utf-8-sig")
    blocks = [raw]
    if path.suffix.lower() in (".html", ".htm"):
        parser = Scripts()
        parser.feed(raw)
        parser.close()
        blocks = parser.blocks
        if parser.active or not blocks:
            yield "missing or incomplete JSON-LD script"
    for i, block in enumerate(blocks, 1):
        for error in node(json.loads(block)):
            yield f"block {i}: {error}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)

    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except (OSError, ValueError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
