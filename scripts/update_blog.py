#!/usr/bin/env python3
"""Refresh the latest-five Tistory RSS section. Standard library only."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
FEED = "https://forliq.tistory.com/rss"
START = "<!-- BLOG-POST-LIST:START -->"
END = "<!-- BLOG-POST-LIST:END -->"

class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)
    def result(self):
        return re.sub(r"\\s+", " ", " ".join(self.parts)).strip()

def lname(tag):
    return tag.rsplit("}", 1)[-1].lower()

def child_text(node, names):
    names = set(names)
    for child in node.iter():
        if child is not node and lname(child.tag) in names and child.text:
            return child.text.strip()
    return ""

def article_url(node):
    for child in node:
        if lname(child.tag) == "link":
            candidate = child.attrib.get("href", "").strip() or (child.text or "").strip()
            if candidate.startswith(("https://", "http://")):
                return candidate
    guid = child_text(node, {"guid", "id"})
    return guid if guid.startswith(("https://", "http://")) else ""

def parse_date(value):
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except ValueError:
            return None

def main():
    try:
        request = urllib.request.Request(FEED, headers={"User-Agent": "Liiiqueur-Profile-README/1.0"})
        with urllib.request.urlopen(request, timeout=20) as response:
            root = ET.fromstring(response.read())

        records = []
        for node in root.iter():
            if lname(node.tag) not in {"item", "entry"}:
                continue
            raw_title = child_text(node, {"title"})
            parser = TextOnly()
            parser.feed(raw_title)
            title = parser.result().replace("|", r"\|").replace("[", r"\[").replace("]", r"\]")
            url = article_url(node)
            date = parse_date(child_text(node, {"pubDate", "published", "updated", "date"}))
            if title and url:
                records.append((date, title, url))

        if not records:
            raise ValueError("RSS contains no usable entries.")
        if any(row[0] is not None for row in records):
            floor = datetime.min.replace(tzinfo=timezone.utc)
            records.sort(key=lambda row: row[0] or floor, reverse=True)

        lines = []
        for date, title, url in records[:5]:
            stamp = date.strftime("%Y-%m-%d") if date else "Blog"
            lines.append(f"- **{stamp}** · [{title}]({url})")

        original = README.read_text(encoding="utf-8")
        if original.count(START) != 1 or original.count(END) != 1:
            raise ValueError("README must contain exactly one pair of RSS markers.")
        pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
        updated, count = pattern.subn(START + "\n" + "\n".join(lines) + "\n" + END, original, count=1)
        if count != 1:
            raise ValueError("Could not update RSS section.")
        if updated != original:
            README.write_text(updated, encoding="utf-8")
            print(f"Updated {min(5, len(records))} blog posts.")
        else:
            print("README is already current.")
        return 0
    except (urllib.error.URLError, TimeoutError, OSError, ET.ParseError, ValueError) as exc:
        print(f"RSS update failed; README unchanged: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
