#!/usr/bin/env python3
"""Validate EN/ZH profile README parity, SVG XML, local assets, and link hygiene."""

from __future__ import annotations

import argparse
import concurrent.futures
import http.server
import os
import re
import socket
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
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

# Hosts that deterministically block automated HTTP clients (e.g., LinkedIn HTTP 999).
SKIP_LINK_HOSTS = frozenset({"linkedin.com", "www.linkedin.com"})
HEAD_FALLBACK_STATUSES = frozenset({403, 404, 405, 429, 501})
TRANSIENT_STATUSES = frozenset({429, 500, 502, 503, 504})
USER_AGENT = "Mozilla/5.0 (compatible; ProfileValidator/1.0; +https://github.com/YOIMIYA66/YOIMIYA66)"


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


def _extract_https_urls(root: Path) -> list[str]:
    urls: set[str] = set()
    for name in ("README.md", "README.zh-CN.md"):
        path = root / name
        if path.is_file():
            urls.update(HTTPS_URL_RE.findall(path.read_text(encoding="utf-8")))
    return sorted(urls)


def _probe_single_url(url: str, timeout: float, retries: int = 2) -> tuple[str, str]:
    """Return (kind, detail) where kind is 'ok' | 'skip' | 'warn' | 'fail'."""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if host in SKIP_LINK_HOSTS:
        return "skip", f"bot-walled host ({host})"

    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    opener = (
        urllib.request.build_opener(urllib.request.ProxyHandler({}))
        if host in {"127.0.0.1", "localhost", "::1"}
        else urllib.request.build_opener()
    )
    last_kind = "fail"
    last_detail = "unknown error"

    for attempt in range(retries + 1):
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=method, headers=headers)
            try:
                with opener.open(req, timeout=timeout) as resp:
                    status = resp.status
                if 200 <= status < 400:
                    return "ok", f"{status} {method}"
                last_kind, last_detail = "fail", f"HTTP {status} {method}"
                break
            except urllib.error.HTTPError as exc:
                if method == "HEAD" and exc.code in HEAD_FALLBACK_STATUSES:
                    continue
                if exc.code in TRANSIENT_STATUSES:
                    last_kind, last_detail = "warn", f"HTTP {exc.code} {method}"
                else:
                    return "fail", f"HTTP {exc.code} {method}"
                break
            except (TimeoutError, socket.timeout) as exc:
                last_kind, last_detail = "warn", f"timeout ({exc})"
                break
            except urllib.error.URLError as exc:
                if isinstance(exc.reason, (TimeoutError, socket.timeout)):
                    last_kind, last_detail = "warn", f"timeout ({exc.reason})"
                else:
                    last_kind, last_detail = "fail", f"connection error ({exc.reason})"
                break
            except OSError as exc:
                last_kind, last_detail = "fail", f"network error ({exc})"
                break

        if attempt < retries:
            time.sleep(min(2.0, 0.5 * (attempt + 1)))

    return last_kind, last_detail


def check_links(
    urls: list[str],
    *,
    timeout: float = 10.0,
    max_workers: int = 4,
    retries: int = 2,
    strict: bool = False,
) -> tuple[list[str], list[str], list[str]]:
    """Probe external URLs and return (failures, warnings, skipped)."""
    failures: list[str] = []
    warnings: list[str] = []
    skipped: list[str] = []

    host_locks: dict[str, threading.Lock] = {}
    host_last: dict[str, float] = {}
    meta_lock = threading.Lock()

    def _paced_probe(url: str) -> tuple[str, str, str]:
        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        if host not in SKIP_LINK_HOSTS:
            with meta_lock:
                lock = host_locks.setdefault(host, threading.Lock())
            with lock:
                now = time.monotonic()
                wait = 0.15 - (now - host_last.get(host, 0.0))
                if wait > 0:
                    time.sleep(wait)
                host_last[host] = time.monotonic()
        kind, detail = _probe_single_url(url, timeout=timeout, retries=retries)
        return url, kind, detail

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        for url, kind, detail in pool.map(_paced_probe, urls):
            if kind == "fail":
                failures.append(f"{url} -> {detail}")
            elif kind == "warn":
                msg = f"{url} -> {detail}"
                if strict:
                    failures.append(msg)
                else:
                    warnings.append(msg)
            elif kind == "skip":
                skipped.append(f"{url} -> {detail}")

    return failures, warnings, skipped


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


def _run_link_self_test() -> None:
    """Verify link-check branches against an ephemeral localhost HTTP server."""

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_HEAD(self) -> None:
            if self.path == "/ok":
                self.send_response(200)
            elif self.path == "/head-404-get-200":
                self.send_response(404)
            elif self.path == "/broken":
                self.send_response(404)
            elif self.path == "/rate-limited":
                self.send_response(429)
            else:
                self.send_response(500)
            self.end_headers()

        def do_GET(self) -> None:
            if self.path in ("/ok", "/head-404-get-200"):
                self.send_response(200)
            elif self.path == "/broken":
                self.send_response(404)
            elif self.path == "/rate-limited":
                self.send_response(429)
            else:
                self.send_response(500)
            self.end_headers()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{port}"
        urls = [
            f"{base}/ok",
            f"{base}/head-404-get-200",
            f"{base}/broken",
            f"{base}/rate-limited",
            "https://www.linkedin.com/in/example-profile/",
        ]
        failures, warnings, skipped = check_links(urls, timeout=2.0, retries=0)
        assert len(failures) == 1 and "/broken" in failures[0], f"Unexpected failures: {failures}"
        assert len(warnings) == 1 and "/rate-limited" in warnings[0], f"Unexpected warnings: {warnings}"
        assert len(skipped) == 1 and "linkedin.com" in skipped[0], f"Unexpected skipped: {skipped}"

        strict_failures, strict_warnings, _ = check_links([f"{base}/rate-limited"], timeout=2.0, retries=0, strict=True)
        assert len(strict_failures) == 1 and not strict_warnings, f"Strict mode failed: {strict_failures}"
    finally:
        server.shutdown()
        server.server_close()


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

    _run_link_self_test()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--forbid", action="append", default=[], help="Extra forbidden term to reject")
    parser.add_argument("--check-links", action="store_true", help="Probe external HTTPS links for liveness")
    parser.add_argument("--strict-links", action="store_true", help="Treat transient link warnings as failures")
    parser.add_argument("--link-timeout", type=float, default=10.0, help="Per-request timeout in seconds")
    parser.add_argument("--self-test", action="store_true", help="Run built-in behavioral self-test")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        print("Self-test passed (10 static failure branches + 5 link-check branches verified).")
        return 0

    errors = validate_repo(args.root, extra_forbidden=args.forbid)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    svg_count = len(list((args.root / "assets").rglob("*.svg")))
    print(f"OK: EN/ZH parity, {svg_count} SVGs, local references, and typography guards all passed.")

    if args.check_links:
        urls = _extract_https_urls(args.root)
        failures, warnings, skipped = check_links(
            urls,
            timeout=args.link_timeout,
            strict=args.strict_links,
        )
        for item in skipped:
            print(f"SKIP: {item}")
        for item in warnings:
            print(f"WARN: {item}", file=sys.stderr)
        if failures:
            for item in failures:
                print(f"FAIL LINK: {item}", file=sys.stderr)
            return 1
        print(
            f"OK: Checked {len(urls)} external HTTPS URLs "
            f"({len(urls) - len(skipped) - len(warnings)} ok, {len(warnings)} warn, {len(skipped)} skipped)."
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
