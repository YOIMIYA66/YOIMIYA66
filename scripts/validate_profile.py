#!/usr/bin/env python3
"""Validate EN/ZH profile README parity, SVG XML, local assets, and link hygiene."""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

LOCAL_REF_RE = re.compile(r'(?:src|srcset|href)="(\./[^"]+)"')
HTTPS_URL_RE = re.compile(r'https://[^\s"\'\)<>]+')
PR_NUM_RE = re.compile(r"pull/(\d+)")
DATE_RANGE_RE = re.compile(r"\b\d{4}\.\d{2}\s*[–-]\s*\d{4}\.\d{2}\b")
STANDING_RE = re.compile(r"\b\d+\s*/\s*[\d,]+\b")
RELAYPASS_LINK_RE = re.compile(r"\[relaypass\]\(|<a\b[^>]*>\s*relaypass\s*</a>", re.IGNORECASE)

# Intentionally localized URLs whose EN/ZH variants differ by language suffix.
LOCALIZED_URL_PAIRS = {
    "https://github.com/YOIMIYA66/relaypass/blob/main/docs/assets/workflow-light.svg": (
        "https://github.com/YOIMIYA66/relaypass/blob/main/docs/assets/workflow-zh-light.svg"
    ),
}


def _normalize_url(url: str) -> str:
    for en_url, zh_url in LOCALIZED_URL_PAIRS.items():
        if url == zh_url:
            return en_url
    return url


def _extract_local_refs(text: str) -> list[str]:
    refs: list[str] = []
    for match in LOCAL_REF_RE.finditer(text):
        raw = match.group(1)[2:]  # strip leading "./"
        clean = raw.split("?", 1)[0].split("#", 1)[0]
        refs.append(clean)
    return refs


def validate_repo(root: Path, extra_forbidden: list[str] | None = None) -> list[str]:
    errors: list[str] = []
    en_path = root / "README.md"
    zh_path = root / "README.zh-CN.md"

    for path in (en_path, zh_path):
        if not path.is_file():
            errors.append(f"Missing required profile file: {path.name}")
    if errors:
        return errors

    en_text = en_path.read_text(encoding="utf-8")
    zh_text = zh_path.read_text(encoding="utf-8")

    # 1. Local reference integrity & orphan asset detection
    referenced: set[Path] = set()
    for path, text in ((en_path, en_text), (zh_path, zh_text)):
        for rel in _extract_local_refs(text):
            target = (root / rel).resolve()
            referenced.add(target)
            if not target.is_file():
                errors.append(f"Missing local reference in {path.name}: ./{rel}")

    assets_dir = root / "assets"
    if assets_dir.is_dir():
        for asset in sorted(assets_dir.rglob("*")):
            if asset.is_file() and asset.resolve() not in referenced:
                rel_asset = asset.relative_to(root).as_posix()
                errors.append(f"Orphan asset not referenced by README.md or README.zh-CN.md: {rel_asset}")

        # 2. SVG XML well-formedness
        for svg in sorted(assets_dir.rglob("*.svg")):
            try:
                ET.fromstring(svg.read_text(encoding="utf-8"))
            except ET.ParseError as exc:
                rel_svg = svg.relative_to(root).as_posix()
                errors.append(f"Invalid SVG XML in {rel_svg}: {exc}")

    # 3. EN/ZH parity checks (URLs, referenced PR numbers, date ranges, competition standings)
    en_urls = {_normalize_url(u) for u in HTTPS_URL_RE.findall(en_text)}
    zh_urls = {_normalize_url(u) for u in HTTPS_URL_RE.findall(zh_text)}
    for url in sorted(en_urls - zh_urls):
        errors.append(f"URL present in README.md but missing from README.zh-CN.md: {url}")
    for url in sorted(zh_urls - en_urls):
        errors.append(f"URL present in README.zh-CN.md but missing from README.md: {url}")

    en_prs = set(PR_NUM_RE.findall(en_text))
    zh_prs = set(PR_NUM_RE.findall(zh_text))
    if en_prs != zh_prs:
        errors.append(f"PR number mismatch between EN ({sorted(en_prs)}) and ZH ({sorted(zh_prs)})")

    en_dates = set(DATE_RANGE_RE.findall(en_text))
    zh_dates = set(DATE_RANGE_RE.findall(zh_text))
    if en_dates != zh_dates:
        errors.append(f"Date range mismatch between EN ({sorted(en_dates)}) and ZH ({sorted(zh_dates)})")

    en_standings = set(STANDING_RE.findall(en_text))
    zh_standings = set(STANDING_RE.findall(zh_text))
    if en_standings != zh_standings:
        errors.append(
            f"Competition standing mismatch between EN ({sorted(en_standings)}) and ZH ({sorted(zh_standings)})"
        )

    # 4. Typography & link regression guards
    for path, text in ((en_path, en_text), (zh_path, zh_text)):
        if RELAYPASS_LINK_RE.search(text):
            errors.append(f"Found underlined relaypass link in {path.name} (causes y/p skip-ink artifact)")
        if "/stargazers" in text:
            errors.append(f"Found unauthenticated-404 /stargazers link in {path.name}")

    # 5. Optional runtime forbidden-term scan (env or CLI)
    forbidden = [t.strip() for t in (extra_forbidden or []) if t.strip()]
    env_terms = os.environ.get("PROFILE_FORBID_TERMS", "")
    if env_terms:
        forbidden.extend(t.strip() for t in env_terms.split(",") if t.strip())
    if forbidden:
        scan_files = [en_path, zh_path]
        if assets_dir.is_dir():
            scan_files.extend(sorted(assets_dir.rglob("*.svg")))
        for path in scan_files:
            content = path.read_text(encoding="utf-8")
            for term in forbidden:
                if re.search(re.escape(term), content, re.IGNORECASE):
                    errors.append(f"Forbidden term matched in {path.relative_to(root).as_posix()}")

    return errors


def run_self_test() -> None:
    """Verify failure branches on synthetic fixtures without touching the repo."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "assets").mkdir()
        (root / "assets" / "ok.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
        (root / "assets" / "orphan.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
        (root / "assets" / "broken.svg").write_text("<svg><unclosed></svg>", encoding="utf-8")

        (root / "README.md").write_text(
            '<img src="./assets/ok.svg?v=3" /><img src="./assets/missing.svg" />\n'
            '<img src="./assets/broken.svg" />\n'
            "[relaypass](https://example.com/pull/1) 2024.11 – 2025.03 141 / 2,674\n",
            encoding="utf-8",
        )
        (root / "README.zh-CN.md").write_text(
            '<img src="./assets/ok.svg?v=3" />\n'
            "https://example.com/stargazers 2024.11 – 2025.04\n",
            encoding="utf-8",
        )

        errs = validate_repo(root, extra_forbidden=["2025.04"])
        expected_fragments = [
            "Missing local reference",
            "Orphan asset",
            "Invalid SVG XML",
            "URL present in README.md",
            "PR number mismatch",
            "Date range mismatch",
            "Competition standing mismatch",
            "underlined relaypass link",
            "/stargazers",
            "Forbidden term matched",
        ]
        for fragment in expected_fragments:
            assert any(fragment in e for e in errs), f"Self-test missed check: {fragment}; got {errs}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--forbid", action="append", default=[], help="Extra forbidden term to reject")
    parser.add_argument("--self-test", action="store_true", help="Run built-in behavioral self-test")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        print("Self-test passed (10/10 failure branches verified).")
        return 0

    errors = validate_repo(args.root, extra_forbidden=args.forbid)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    svg_count = len(list((args.root / "assets").rglob("*.svg")))
    print(f"OK: EN/ZH parity, {svg_count} SVGs, local references, and typography guards all passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
