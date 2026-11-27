#!/usr/bin/env python3
"""HONC Atlas: deny-by-default local preview / controlled public artifact builder.

Default: build ONLY the editorial shell, never copy scientific HTML.
--release: requires Author approval reference and an explicit allowlist; checks
         source SHA-256, metadata, approval and standalone dependency constraint.
This does not deploy anything.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "atlas"
MANIFEST = ROOT / "public_manifest.json"
TARGET = ROOT / ".build" / "atlas-public"
SECTIONS = {"foundations", "elementary", "quays", "collective", "emergent", "universes"}
STATUS = {"[К]", "[Д]", "[Д-Кл]", "[Г]", "[О]", "early-model", "HOLD", "mixed"}
WARNING_RU = ("Пять quay HONC представляют разные архитектурные классы, объединённые принципом причаливания, "
              "а не единый доказанный физический класс. Их названия не означают установленного тождества "
              "с частицами Стандартной модели.")
WARNING_EN = ("The five HONC quays represent different architectural classes united by the principle of mooring, "
              "not a single proven physical class. Their names do not imply an established identity with particles "
              "of the Standard Model.")


def fail(reason):
    raise SystemExit("ATLAS BUILD HOLD: " + reason)


def validate_item(entry, seen):
    required = ("id", "source_path", "source_sha256", "section", "title", "element_status",
                "assembly_status", "transition_status", "source_registry_ref", "author_approval_ref",
                "scientific_review_ref", "atlas_contract_v1_pass")
    for field in required:
        if field not in entry or entry[field] in (None, "", []):
            fail(f"approved_figures item lacks {field}")
    slug = entry["id"]
    if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in seen:
        fail(f"invalid or duplicate stable figure ID: {slug}")
    seen.add(slug)
    if entry["section"] not in SECTIONS:
        fail(f"section invalid for {slug}")
    if entry["atlas_contract_v1_pass"] is not True:
        fail(f"contract signoff missing for {slug}")
    if entry["assembly_status"] not in STATUS or entry["element_status"] not in STATUS:
        fail(f"scientific layer status missing/unknown for {slug}")
    if entry["transition_status"] not in ("T1", "T2", "T3", "T4", "N/A"):
        fail(f"transition class missing/unknown for {slug}")
    title = entry["title"]
    if not isinstance(title, dict) or not title.get("ru") or not title.get("en"):
        fail(f"RU/EN titles missing for {slug}")
    path = (ROOT / entry["source_path"]).resolve()
    allowed_dir = (ROOT / "Architecture_of_Typical_Universes" / "Sources").resolve()
    if not path.is_relative_to(allowed_dir) or not path.is_file() or path.suffix.lower() != ".html":
        fail(f"nonexistent/non-allowlisted HTML source for {slug}")
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != entry["source_sha256"]:
        fail(f"SHA-256 mismatch for {slug}: expected {entry['source_sha256']}, got {actual}")
    html = raw.decode("utf-8-sig")
    if not re.search(r"<body\b[^>]*>", html, re.I):
        fail(f"body missing for {slug}")
    # A single-file HTML may reference external CDN resources, but must not
    # depend on uncopied relative files. Extend the allowlist for such assets later.
    for m in re.finditer(r"(?:src|href)\s*=\s*(['\"])(.*?)\1", html, re.I):
        ref = m.group(2).strip()
        if ref and not re.match(r"(?:[a-z][a-z0-9+.-]*:|//|#|/)", ref, re.I):
            fail(f"relative dependency in {slug}: {ref} (must be separately reviewed)")
    # Inject status layers and required bilingual disclaimer in published copy.
    # The original scientific HTML in the repository is not rewritten.
    from html import escape
    layer = (f'<div id="honc-public-disclosure" role="note" '
             f'style="position:relative;z-index:999999;background:#f4efe3;color:#1d2930;'
             f'padding:14px 20px;border-bottom:3px solid #ac8860;font:13px/1.5 system-ui,sans-serif;">'
             f'<b>HONC / ATLAS CONTRACT v1</b> · '
             f'Element: {escape(entry["element_status"])} · '
             f'Assembly: {escape(entry["assembly_status"])} · '
             f'Transition: {escape(entry["transition_status"])}'
             f'<p lang="ru">{escape(WARNING_RU)}</p>'
             f'<p lang="en">{escape(WARNING_EN)}</p>'
             f'</div>')
    html = re.sub(r"(<body\b[^>]*>)", lambda m: m.group(1) + layer, html, count=1, flags=re.I)
    return html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", action="store_true", help="Include Author-approved scientific models; NO DEPLOY")
    args = ap.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest.get("schema") != "honc-atlas-release-v1":
        fail("unexpected manifest schema")
    approved = manifest.get("approved_figures", [])
    if not isinstance(approved, list):
        fail("approved_figures must be a list")
    if args.release:
        if manifest.get("publication_authorized") is not True or not manifest.get("author_approval_reference"):
            fail("explicit Author release authorization is not recorded")
    else:
        # Preview cannot accidentally leak scientific HTML even if the allowlist
        # is later populated.
        approved = []
    # Validate and assemble in memory before deleting any previous output.
    entries, pages, seen = [], {}, set()
    for entry in approved:
        html = validate_item(entry, seen)
        slug=entry["id"]
        pages[slug] = html
        entries.append({
            "id": slug,
            "section": entry["section"],
            "title": entry["title"],
            "element_status": entry["element_status"],
            "assembly_status": entry["assembly_status"],
            "transition_status": entry["transition_status"],
            "href": f"./figures/{slug}.html",
        })
    if TARGET.exists():
        shutil.rmtree(TARGET)
    TARGET.mkdir(parents=True)
    shutil.copy2(SRC / "index.html", TARGET / "index.html")
    shutil.copytree(SRC / "assets", TARGET / "assets")
    (TARGET / ".nojekyll").write_text("", encoding="utf-8")
    (TARGET / "catalog.json").write_text(json.dumps({"schema":"honc-atlas-catalog-v1","figures":entries}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    if pages:
        dest = TARGET / "figures"
        dest.mkdir()
        for slug, html in pages.items():
            (dest / f"{slug}.html").write_text(html, encoding="utf-8")
    print(f"ATLAS BUILD PASS: {TARGET} ({len(entries)} scientific pages, mode={'RELEASE' if args.release else 'PREVIEW'})")

if __name__ == "__main__":
    main()
