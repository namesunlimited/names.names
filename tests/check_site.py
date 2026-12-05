#!/usr/bin/env python3
"""Static integrity checks for Random Name List. Run: python tests/check_site.py"""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://random-name-list.netlify.app"

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.links = []
        self.title = False
        self.css = False
        self.generator = False
        self.name_rows = 0
        self.copy_buttons = 0
        self.jsonld = []
        self._in_jsonld = False
        self._jsonld_text = []
        self.invalid_copy_button_markup = False
        self._in_name_copy = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1": self.h1 += 1
        if tag == "a" and attrs.get("href"): self.links.append(attrs["href"])
        if tag == "link" and attrs.get("rel") == "stylesheet" and attrs.get("href") == "/assets/site.css": self.css = True
        if tag == "script" and attrs.get("src") == "/assets/generator.js": self.generator = True
        if tag == "li" and attrs.get("data-n") is not None: self.name_rows += 1
        if tag == "button" and "name-copy" in attrs.get("class", "").split():
            self.copy_buttons += 1
            self._in_name_copy = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self._in_jsonld = True
            self._jsonld_text = []
        if self._in_name_copy and tag in {"div", "p", "section", "ul", "ol", "h1", "h2", "h3"}:
            self.invalid_copy_button_markup = True
    def handle_data(self, data):
        if self._in_jsonld: self._jsonld_text.append(data)
    def handle_endtag(self, tag):
        if tag == "button" and self._in_name_copy: self._in_name_copy = False
        if tag == "script" and self._in_jsonld:
            raw = "".join(self._jsonld_text).strip()
            try: self.jsonld.append(json.loads(raw))
            except Exception: self.jsonld.append({"__invalid_jsonld__": raw[:120]})
            self._in_jsonld = False
            self._jsonld_text = []

html_files = sorted(ROOT.rglob("*.html"))
errors = []
if len(html_files) != 162:
    errors.append(f"Expected 162 HTML pages after adding worldwide name collections; found {len(html_files)}")

titles = {}
schema_type_counts = {}
generator_pages = 0
for path in html_files:
    rel = path.relative_to(ROOT).as_posix()
    text = path.read_text(encoding="utf-8")
    parser = PageParser()
    parser.feed(text)
    if parser.invalid_copy_button_markup: errors.append(f"{rel}: block-level element nested inside a name-copy button")
    if any("__invalid_jsonld__" in obj for obj in parser.jsonld): errors.append(f"{rel}: invalid JSON-LD script")
    schema_types = {obj.get("@type") for obj in parser.jsonld if isinstance(obj, dict)}
    for schema_type in schema_types: schema_type_counts[schema_type] = schema_type_counts.get(schema_type, 0) + 1
    if parser.generator: generator_pages += 1
    if rel == "index.html" and "WebSite" not in schema_types: errors.append("homepage: missing WebSite JSON-LD")
    if rel.count("/") >= 1 and rel.split("/", 1)[0] not in {"about", "contact", "privacy-policy", "terms", "data-sources", "assets", "tests", "random-girl-names", "random-boy-names"}:
        if "BreadcrumbList" not in schema_types: errors.append(f"{rel}: missing BreadcrumbList JSON-LD")
        if "CollectionPage" not in schema_types: errors.append(f"{rel}: missing CollectionPage JSON-LD")
    if rel.count("/") == 1 and rel.split("/")[0] not in {"about", "contact", "privacy-policy", "terms", "data-sources", "assets", "tests", "random-girl-names", "random-boy-names"}:
        if 'class="source-note"' not in text: errors.append(f"{rel}: country hub missing source/methodology note")
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    if not title: errors.append(f"{rel}: missing title")
    else:
        key = re.sub(r"\s+", " ", title.group(1)).strip().lower()
        titles.setdefault(key, []).append(rel)
    if parser.h1 != 1: errors.append(f"{rel}: expected exactly one H1, found {parser.h1}")
    if not parser.css: errors.append(f"{rel}: missing shared stylesheet reference")
    if parser.name_rows:
        if not parser.generator: errors.append(f"{rel}: missing shared generator script")
        if parser.copy_buttons != parser.name_rows:
            errors.append(f"{rel}: {parser.copy_buttons} copy buttons for {parser.name_rows} name rows")
        if 'class="related"' not in text: errors.append(f"{rel}: missing sibling category navigation")
        if 'id="customCount"' not in text or 'id="batch"' not in text or 'id="noRepeat"' not in text: errors.append(f"{rel}: missing generator enhancements")
    for href in parser.links:
        if href.startswith("/") and not href.startswith("//"):
            target = href.split("#", 1)[0].split("?", 1)[0]
            if not target: continue
            candidate = (ROOT / target.lstrip("/"))
            if target.endswith("/"): candidate = candidate / "index.html"
            elif candidate.is_dir(): candidate = candidate / "index.html"
            elif not candidate.suffix: candidate = candidate / "index.html"
            if not candidate.exists():
                errors.append(f"{rel}: broken local link {href}")

duplicates = {key: paths for key, paths in titles.items() if len(paths) > 1}
for key, paths in duplicates.items():
    errors.append(f"duplicate title {key}: {', '.join(paths)}")

try:
    tree = ET.parse(ROOT / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sitemap_urls = {node.text for node in tree.findall(".//sm:loc", ns)}
    for url in sitemap_urls:
        path = url.replace(BASE, "").lstrip("/")
        candidate = ROOT / path
        if url == BASE + "/": candidate = ROOT / "index.html"
        elif url.endswith("/"): candidate = candidate / "index.html"
        if not candidate.exists(): errors.append(f"sitemap URL has no file: {url}")
    if BASE + "/data-sources/" not in sitemap_urls: errors.append("data-sources page missing from sitemap")
except Exception as exc:
    errors.append(f"sitemap parse failed: {exc}")

countries = [p for p in ROOT.iterdir() if p.is_dir() and (p / "index.html").exists()
             and p.name not in {"about", "contact", "privacy-policy", "terms", "data-sources", "assets", "tests", "random-girl-names", "random-boy-names"}]
if len(countries) != 28: errors.append(f"Expected 28 country hubs, found {len(countries)}")
if generator_pages != 127: errors.append(f"Expected 127 generator pages, found {generator_pages}")
if schema_type_counts.get("CollectionPage", 0) != 155: errors.append(f"Expected 155 CollectionPage schemas, found {schema_type_counts.get('CollectionPage', 0)}")
if schema_type_counts.get("BreadcrumbList", 0) != 156: errors.append(f"Expected 156 BreadcrumbList schemas, found {schema_type_counts.get('BreadcrumbList', 0)}")
if schema_type_counts.get("WebSite", 0) != 1: errors.append(f"Expected one WebSite schema, found {schema_type_counts.get('WebSite', 0)}")
random_pages = list(ROOT.glob("*/random-names/index.html"))
for path in random_pages:
    text = path.read_text(encoding="utf-8")
    if "not a record of a real person" not in text: errors.append(f"{path.relative_to(ROOT)}: missing generated-name disclosure")
if len(random_pages) != 28: errors.append(f"Expected 28 random-name pages, found {len(random_pages)}")
# Keep the shared scripts' key behaviour from being accidentally removed during maintenance.
generator_source = (ROOT / "assets/generator.js").read_text(encoding="utf-8")
for required in ["const pool = getFilteredItems()", "No matching names found.", "random_batch", "save_favorite", "download_names", "customCount", "recentlyUsed"]:
    if required not in generator_source: errors.append(f"generator.js: missing expected behaviour marker {required}")
home_source = (ROOT / "assets/home.js").read_text(encoding="utf-8")
if "country_open" not in home_source: errors.append("home.js: missing country_open event")

# Site-wide theme and worldwide name collections.
for slug, expected in [("random-girl-names", 550), ("random-boy-names", 550)]:
    page = ROOT / slug / "index.html"
    if not page.exists(): errors.append(f"missing worldwide collection {slug}")
    else:
        text = page.read_text(encoding="utf-8")
        rows = len(re.findall(r'<li data-n=', text))
        if rows != expected: errors.append(f"{slug}: expected {expected} name rows, found {rows}")
        if '/assets/theme.js' not in text: errors.append(f"{slug}: missing theme toggle script")
for path in html_files:
    text = path.read_text(encoding="utf-8")
    if '/assets/theme.js' not in text: errors.append(f"{path.relative_to(ROOT)}: missing theme toggle script")
if not (ROOT / "assets/theme.js").exists(): errors.append("missing shared theme.js")
if errors:
    print("FAIL")
    print("\n".join(f"- {error}" for error in errors))
    sys.exit(1)
print(f"PASS: {len(html_files)} HTML pages, {len(countries)} country hubs, {len(sitemap_urls)} sitemap URLs.")
