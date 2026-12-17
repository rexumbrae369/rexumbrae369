"""Sanity-check the profile: every local image in README.md exists, every SVG parses,
nothing is oversized, and no SVG contains scripts or external resources."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 3_000_000
problems = []

readme = (ROOT / "README.md").read_text(encoding="utf-8")
refs = set(re.findall(r'(?:src|srcset)="(?!https?:)([^"]+)"', readme))
for ref in sorted(refs):
    if not (ROOT / ref).is_file():
        problems.append(f"README references missing file: {ref}")

for svg in sorted((ROOT / "assets").rglob("*.svg")):
    rel = svg.relative_to(ROOT)
    text = svg.read_text(encoding="utf-8")
    try:
        ET.fromstring(text)
    except ET.ParseError as exc:
        problems.append(f"{rel}: not valid XML ({exc})")
    if svg.stat().st_size > LIMIT:
        problems.append(f"{rel}: larger than {LIMIT // 1000} KB")
    if re.search(r"<script|<foreignObject|\bon\w+=|href=\"https?:|url\(https?:", text):
        problems.append(f"{rel}: contains script or external resource (GitHub will strip it)")

for img in sorted((ROOT / "assets" / "img").glob("*")):
    if img.stat().st_size > 2_500_000:
        problems.append(f"{img.relative_to(ROOT)}: larger than 2.5 MB")

if problems:
    print("\n".join("FAIL " + p for p in problems))
    sys.exit(1)
print(f"OK: {len(refs)} README images, all SVGs valid.")
