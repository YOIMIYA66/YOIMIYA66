#!/usr/bin/env python3
"""Validate EN/ZH profile README integrity (L1), relational parity (L2), and upstream facts (L3)."""

from __future__ import annotations

import argparse
import concurrent.futures
import http.server
import json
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

HTML_ATTR_RE = re.compile(r"""\b(src|srcset|href)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)
MD_LINK_RE = re.compile(r"""!?\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s\)]+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)""")
EXTERNAL_SCHEME_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.IGNORECASE)

HTTPS_URL_RE = re.compile(r'https://[^\s"\'\)<>]+')
PR_NUM_RE = re.compile(r"pull/(\d+)")
DATE_RANGE_RE = re.compile(r"\b\d{4}\.\d{2}\s*[–-]\s*\d{4}\.\d{2}\b")
STANDING_RE = re.compile(r"\b(\d+)\s*/\s*([\d,]+)\b")
TOP_PCT_RE = re.compile(r"\bTop\s+(\d+(?:\.\d+)?)[%％]", re.IGNORECASE)
DATE_CELL_RE = re.compile(r"\|\s*`(\d{4}(?:\.\d{2})?)`\s*\|")
RELAYPASS_LINK_RE = re.compile(r"\[relaypass\]\(|<a\b[^>]*>\s*relaypass\s*</a>", re.IGNORECASE)

# Structured metric extractors for L2 relational & L3 upstream checks.
HEADLINE_PR_TOTAL_RE = re.compile(r"(?<!\[)\*\*(\d+)\s*(?:merged pull requests|个已合并\s*PR)\*\*(?!\])", re.IGNORECASE)
CLAWD_TABLE_PR_RE = re.compile(r"rullerzhou-afk/clawd-on-desk[^\n]*\[\*\*(\d+)\s*(?:merged PRs|个已合并\s*PR)\*\*\]")
CLITRAINER_TABLE_RE = re.compile(
    r"liuyunlin/cli-trainer[^\n]*\[\*\*(\d+)\s*(?:commits|次提交)\*\*\][^\n]*\[\*\*(\d+)\s*(?:PRs|个\s*PR)\*\*\]"
)
SINGLE_PR_ROW_RE = re.compile(r"^\|\s*\[\*\*[^*]+\*\*\][^\n]*\[\*\*PR\s*#\d+\*\*\]", re.MULTILINE)
MAINTAINER_ALT_RE = re.compile(r'role-maintainer\.svg"[^>]*\balt="[^"]*?(\d+)\s*(?:merged PRs|个已合并\s*PR)', re.IGNORECASE)
RELAYPASS_CLI_COUNT_RE = re.compile(r"\*\*(\d+)\s*(?:official coding CLIs|款官方编程\s*CLI)\*\*")
RELAYPASS_MCP_COUNT_RE = re.compile(r"\b(\d+)(?:-tool|\s*工具)\s+stdio\s+MCP\s+server", re.IGNORECASE)

REQUIRED_METRIC_KEYS = (
    "headline_pr_total",
    "clawd_prs",
    "cli_trainer_commits",
    "cli_trainer_prs",
    "maintainer_badge_prs",
    "relaypass_clis",
    "relaypass_mcp_tools",
)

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

DEFAULT_UPSTREAM_ENDPOINTS = {
    "clawd_prs": "https://api.github.com/search/issues?q=is:pr+is:merged+author:YOIMIYA66+repo:rullerzhou-afk/clawd-on-desk&per_page=1",
    "cli_trainer_prs": "https://api.github.com/search/issues?q=is:pr+is:merged+author:YOIMIYA66+repo:liuyunlin/cli-trainer&per_page=1",
    "relaypass_adapters": "https://raw.githubusercontent.com/YOIMIYA66/relaypass/main/relaypass/adapters/__init__.py",
    "relaypass_mcp_tools": "https://raw.githubusercontent.com/YOIMIYA66/relaypass/main/relaypass/mcp_tools.py",
}


def _normalize_url(url: str) -> str:
    for en_url, zh_url in LOCALIZED_URL_PAIRS.items():
        if url == zh_url:
            return en_url
    return url


def _clean_local_ref(raw: str) -> str | None:
    candidate = raw.strip()
    if not candidate or candidate.startswith("#") or EXTERNAL_SCHEME_RE.match(candidate):
        return None
    clean = candidate.split("?", 1)[0].split("#", 1)[0].strip()
    if not clean:
        return None
    while clean.startswith("./"):
        clean = clean[2:]
    return clean or None


def _extract_local_refs(text: str) -> list[str]:
    refs: list[str] = []
    for match in HTML_ATTR_RE.finditer(text):
        attr = match.group(1).lower()
        val = match.group(2) if match.group(2) is not None else match.group(3)
        if attr == "srcset":
            for item in val.split(","):
                parts = item.strip().split()
                if parts:
                    cleaned = _clean_local_ref(parts[0])
                    if cleaned:
                        refs.append(cleaned)
        else:
            cleaned = _clean_local_ref(val)
            if cleaned:
                refs.append(cleaned)

    for match in MD_LINK_RE.finditer(text):
        target = match.group(1) if match.group(1) is not None else match.group(2)
        cleaned = _clean_local_ref(target)
        if cleaned:
            refs.append(cleaned)

    return refs


def _extract_https_urls(root: Path) -> list[str]:
    urls: set[str] = set()
    for name in ("README.md", "README.zh-CN.md"):
        path = root / name
        if path.is_file():
            urls.update(HTTPS_URL_RE.findall(path.read_text(encoding="utf-8")))
    return sorted(urls)


def _extract_metrics(text: str) -> dict[str, int | None]:
    headline_m = HEADLINE_PR_TOTAL_RE.search(text)
    clawd_m = CLAWD_TABLE_PR_RE.search(text)
    cli_trainer_m = CLITRAINER_TABLE_RE.search(text)
    badge_m = MAINTAINER_ALT_RE.search(text)
    cli_count_m = RELAYPASS_CLI_COUNT_RE.search(text)
    mcp_count_m = RELAYPASS_MCP_COUNT_RE.search(text)
    single_pr_rows = len(SINGLE_PR_ROW_RE.findall(text))

    return {
        "headline_pr_total": int(headline_m.group(1)) if headline_m else None,
        "clawd_prs": int(clawd_m.group(1)) if clawd_m else None,
        "cli_trainer_commits": int(cli_trainer_m.group(1)) if cli_trainer_m else None,
        "cli_trainer_prs": int(cli_trainer_m.group(2)) if cli_trainer_m else None,
        "single_pr_rows": single_pr_rows,
        "maintainer_badge_prs": int(badge_m.group(1)) if badge_m else None,
        "relaypass_clis": int(cli_count_m.group(1)) if cli_count_m else None,
        "relaypass_mcp_tools": int(mcp_count_m.group(1)) if mcp_count_m else None,
    }


def _build_opener(url: str) -> urllib.request.OpenerDirector:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if host in {"127.0.0.1", "localhost", "::1"}:
        return urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener()


def _probe_single_url(url: str, timeout: float, retries: int = 2) -> tuple[str, str]:
    """Return (kind, detail) where kind is 'ok' | 'skip' | 'warn' | 'fail'."""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if host in SKIP_LINK_HOSTS:
        return "skip", f"bot-walled host ({host})"

    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    opener = _build_opener(url)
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


def _fetch_text(url: str, timeout: float, github_token: str | None = None) -> str:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    if github_token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {github_token}"
    req = urllib.request.Request(url, method="GET", headers=headers)
    with _build_opener(url).open(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _parse_relaypass_cli_count(adapters_source: str) -> int | None:
    block = re.search(r"_ADAPTER_SPECS\b[^{]*\{([^}]*)\}", adapters_source, re.DOTALL)
    if not block:
        return None
    names = re.findall(r'^\s*"([a-z0-9_-]+)"\s*:', block.group(1), re.MULTILINE)
    real_names = [n for n in names if n != "fake"]
    return len(real_names) if real_names else None


def _parse_relaypass_mcp_count(mcp_tools_source: str) -> int | None:
    tools = re.findall(r'_define\(\s*"(relaypass_[a-z0-9_]+)"', mcp_tools_source)
    return len(tools) if tools else None


def check_upstream(
    root: Path,
    *,
    timeout: float = 10.0,
    strict: bool = False,
    endpoints: dict[str, str] | None = None,
    github_token: str | None = None,
) -> tuple[list[str], list[str], list[tuple[str, int, int | None, str]]]:
    """Compare declared README metrics against live upstream GitHub/source facts.

    Returns (failures, warnings, rows) where each row is (metric, declared, live, status).
    Policy:
      - declared == live -> ok
      - declared < live  -> drift warning (fails only if strict=True)
      - declared > live  -> hard failure (profile overstates live count)
      - fetch error      -> warning (fails only if strict=True)
    """
    urls = endpoints or DEFAULT_UPSTREAM_ENDPOINTS
    token = github_token if github_token is not None else os.environ.get("GITHUB_TOKEN")
    en_text = (root / "README.md").read_text(encoding="utf-8")
    metrics = _extract_metrics(en_text)

    checks: list[tuple[str, str, str]] = [
        ("rullerzhou-afk/clawd-on-desk merged PRs", "clawd_prs", "github_search"),
        ("liuyunlin/cli-trainer merged PRs", "cli_trainer_prs", "github_search"),
        ("relaypass official CLIs", "relaypass_clis", "relaypass_adapters"),
        ("relaypass MCP tools", "relaypass_mcp_tools", "relaypass_mcp_tools"),
    ]

    failures: list[str] = []
    warnings: list[str] = []
    rows: list[tuple[str, int, int | None, str]] = []

    for label, key, parser_kind in checks:
        declared = metrics.get(key)
        if declared is None:
            failures.append(f"Could not extract declared metric '{key}' from README.md")
            continue

        endpoint_key = key if key in urls else parser_kind
        url = urls[endpoint_key]
        try:
            body = _fetch_text(url, timeout=timeout, github_token=token)
            if parser_kind == "github_search":
                live: int | None = int(json.loads(body)["total_count"])
            elif parser_kind == "relaypass_adapters":
                live = _parse_relaypass_cli_count(body)
            else:
                live = _parse_relaypass_mcp_count(body)
        except Exception as exc:
            msg = f"{label}: unable to verify upstream ({exc})"
            (failures if strict else warnings).append(msg)
            rows.append((label, declared, None, "warn"))
            continue

        if live is None:
            msg = f"{label}: failed to parse live count from {url}"
            (failures if strict else warnings).append(msg)
            rows.append((label, declared, None, "warn"))
            continue

        if declared == live:
            rows.append((label, declared, live, "ok"))
        elif declared > live:
            failures.append(f"{label}: README declares {declared}, which exceeds live upstream count {live}")
            rows.append((label, declared, live, "fail (overstated)"))
        else:
            msg = f"{label}: README declares {declared}, live upstream is {live} (stale by +{live - declared})"
            (failures if strict else warnings).append(msg)
            rows.append((label, declared, live, "drift"))

    return failures, warnings, rows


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

    # 1. Local reference integrity & orphan asset detection (HTML + srcset + Markdown)
    referenced: set[Path] = set()
    for path, text in ((en_path, en_text), (zh_path, zh_text)):
        for rel in _extract_local_refs(text):
            target = (root / rel).resolve()
            referenced.add(target)
            if not target.is_file():
                errors.append(f"Missing local reference in {path.name}: {rel}")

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

    # 3. EN/ZH parity checks (URLs, PR numbers, date ranges, competition dates & standings)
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

    en_date_cells = DATE_CELL_RE.findall(en_text)
    zh_date_cells = DATE_CELL_RE.findall(zh_text)
    if en_date_cells != zh_date_cells:
        errors.append(f"Competition date cell mismatch between EN ({en_date_cells}) and ZH ({zh_date_cells})")

    en_standings = {f"{r} / {t}" for r, t in STANDING_RE.findall(en_text)}
    zh_standings = {f"{r} / {t}" for r, t in STANDING_RE.findall(zh_text)}
    if en_standings != zh_standings:
        errors.append(
            f"Competition standing mismatch between EN ({sorted(en_standings)}) and ZH ({sorted(zh_standings)})"
        )

    # 4. Relational arithmetic & cross-location metric checks (L2)
    en_metrics = _extract_metrics(en_text)
    zh_metrics = _extract_metrics(zh_text)
    for label, metrics in (("README.md", en_metrics), ("README.zh-CN.md", zh_metrics)):
        for key in REQUIRED_METRIC_KEYS:
            if metrics[key] is None:
                errors.append(f"Missing required metric '{key}' in {label}")
        if (
            metrics["headline_pr_total"] is not None
            and metrics["clawd_prs"] is not None
            and metrics["cli_trainer_prs"] is not None
        ):
            table_sum = metrics["clawd_prs"] + metrics["cli_trainer_prs"] + (metrics["single_pr_rows"] or 0)
            if table_sum != metrics["headline_pr_total"]:
                errors.append(
                    f"External PR sum mismatch in {label}: headline={metrics['headline_pr_total']}, table sum={table_sum}"
                )
        if metrics["clawd_prs"] is not None and metrics["maintainer_badge_prs"] is not None:
            if metrics["clawd_prs"] != metrics["maintainer_badge_prs"]:
                errors.append(
                    f"Clawd PR count mismatch between table ({metrics['clawd_prs']}) and badge alt ({metrics['maintainer_badge_prs']}) in {label}"
                )

    for key in (*REQUIRED_METRIC_KEYS, "single_pr_rows"):
        if en_metrics[key] is not None and zh_metrics[key] is not None and en_metrics[key] != zh_metrics[key]:
            errors.append(f"Metric '{key}' mismatch between EN ({en_metrics[key]}) and ZH ({zh_metrics[key]})")

    for path, text in ((en_path, en_text), (zh_path, zh_text)):
        for line_no, line in enumerate(text.splitlines(), start=1):
            pct_m = TOP_PCT_RE.search(line)
            standing_m = STANDING_RE.search(line)
            if pct_m and standing_m:
                rank = int(standing_m.group(1))
                total = int(standing_m.group(2).replace(",", ""))
                stated_pct = float(pct_m.group(1))
                if total <= 0 or rank <= 0 or rank > total:
                    errors.append(
                        f"Invalid competition standing in {path.name}:{line_no}: {rank}/{total}"
                    )
                    continue
                expected_pct = round((rank / total) * 100.0, 1)
                if abs(expected_pct - stated_pct) > 1e-9:
                    errors.append(
                        f"Standing percentage mismatch in {path.name}:{line_no}: "
                        f"{rank}/{total} is {expected_pct:.1f}%, stated Top {pct_m.group(1)}%"
                    )

    # 5. Typography & link regression guards
    for path, text in ((en_path, en_text), (zh_path, zh_text)):
        if RELAYPASS_LINK_RE.search(text):
            errors.append(f"Found underlined relaypass link in {path.name} (causes y/p skip-ink artifact)")
        if "/stargazers" in text:
            errors.append(f"Found unauthenticated-404 /stargazers link in {path.name}")

    # 6. Optional runtime forbidden-term scan (env or CLI)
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


def _run_http_self_test() -> None:
    """Verify link-check and upstream-drift branches against a localhost HTTP server."""

    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_HEAD(self) -> None:
            if self.path == "/ok":
                self.send_response(200)
            elif self.path in ("/head-404-get-200", "/broken"):
                self.send_response(404)
            elif self.path == "/rate-limited":
                self.send_response(429)
            else:
                self.send_response(500)
            self.end_headers()

        def do_GET(self) -> None:
            payload = b""
            if self.path in ("/ok", "/head-404-get-200"):
                self.send_response(200)
            elif self.path == "/broken":
                self.send_response(404)
            elif self.path == "/rate-limited":
                self.send_response(429)
            elif self.path == "/api/clawd":
                self.send_response(200)
                payload = json.dumps({"total_count": 75}).encode("utf-8")
            elif self.path == "/api/cli-trainer":
                self.send_response(200)
                payload = json.dumps({"total_count": 2}).encode("utf-8")
            elif self.path == "/raw/adapters.py":
                self.send_response(200)
                payload = (
                    '_ADAPTER_SPECS = {\n    "claude": ("c", "C"),\n    "codex": ("x", "X"),\n    "fake": ("f", "F"),\n}\n'
                ).encode("utf-8")
            elif self.path == "/raw/mcp_tools.py":
                self.send_response(200)
                payload = '_define("relaypass_probe", ...)\n_define("relaypass_start", ...)\n'.encode("utf-8")
            else:
                self.send_response(500)
            self.end_headers()
            if payload:
                self.wfile.write(payload)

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

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "**2 official coding CLIs** a 2-tool stdio MCP server\n"
                "**77 merged pull requests**\n"
                "| [**rullerzhou-afk/clawd-on-desk**](https://example.com) | M | [**74 merged PRs**](https://example.com) |\n"
                "| [**liuyunlin/cli-trainer**](https://example.com) | C | [**10 commits**](https://example.com) · [**3 PRs**](https://example.com) |\n",
                encoding="utf-8",
            )
            endpoints = {
                "clawd_prs": f"{base}/api/clawd",
                "cli_trainer_prs": f"{base}/api/cli-trainer",
                "relaypass_adapters": f"{base}/raw/adapters.py",
                "relaypass_mcp_tools": f"{base}/raw/mcp_tools.py",
            }
            up_fails, up_warns, up_rows = check_upstream(root, timeout=2.0, endpoints=endpoints, github_token="")
            assert any("exceeds live upstream count 2" in f for f in up_fails), f"Expected overstatement fail: {up_fails}"
            assert any("stale by +1" in w for w in up_warns), f"Expected drift warn: {up_warns}"
            statuses = {r[0]: r[3] for r in up_rows}
            assert statuses["relaypass official CLIs"] == "ok", statuses
            assert statuses["relaypass MCP tools"] == "ok", statuses
    finally:
        server.shutdown()
        server.server_close()


def run_self_test() -> None:
    """Verify failure branches on synthetic fixtures without touching the repo."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "assets").mkdir()
        (root / "assets" / "ok.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
        (root / "assets" / "md.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
        (root / "assets" / "bare.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
        (root / "assets" / "orphan.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
        (root / "assets" / "broken.svg").write_text("<svg><unclosed></svg>", encoding="utf-8")

        (root / "README.md").write_text(
            '<img src="./assets/ok.svg?v=3" /><img src=\'assets/bare.svg\' srcset="./assets/ok.svg 1x, ./assets/missing.svg 2x" />\n'
            "![ok](assets/md.svg) [zh](README.zh-CN.md)\n"
            '<img src="./assets/broken.svg" />\n'
            '<img src="./assets/role-maintainer.svg" alt="Maintainer · 73 merged PRs" />\n'
            "**11 official coding CLIs** a 15-tool stdio MCP server\n"
            "**80 merged pull requests**\n"
            "| [**rullerzhou-afk/clawd-on-desk**](https://example.com) | M | [**74 merged PRs**](https://example.com) |\n"
            "| [**liuyunlin/cli-trainer**](https://example.com) | C | [**13 commits**](https://example.com) · [**3 PRs**](https://example.com) |\n"
            "| [**XTLS/Xray-core**](https://example.com) | C | [**PR #1**](https://example.com/pull/1) |\n"
            "| Bronze (`141 / 2,674` · Top 9.9%) | Comp | `2026.03` |\n"
            "[relaypass](https://example.com/pull/1) 2024.11 – 2025.03\n",
            encoding="utf-8",
        )
        (root / "README.zh-CN.md").write_text(
            '<img src="./assets/ok.svg?v=3" />\n'
            "**10 款官方编程 CLI** 14 工具 stdio MCP Server\n"
            "| 铜牌（`141 / 2,674` · Top 5.3%） | 赛事 | `2026.04` |\n"
            "https://example.com/stargazers 2024.11 – 2025.04\n",
            encoding="utf-8",
        )

        errs = validate_repo(root, extra_forbidden=["2025.04"])
        expected_fragments = [
            "Missing local reference in README.md: assets/missing.svg",
            "Orphan asset not referenced by README.md or README.zh-CN.md: assets/orphan.svg",
            "Invalid SVG XML",
            "URL present in README.md",
            "PR number mismatch",
            "Date range mismatch",
            "Competition date cell mismatch",
            "External PR sum mismatch",
            "Clawd PR count mismatch between table (74) and badge alt (73)",
            "Metric 'relaypass_clis' mismatch",
            "Metric 'relaypass_mcp_tools' mismatch",
            "Standing percentage mismatch",
            "underlined relaypass link",
            "/stargazers",
            "Forbidden term matched",
        ]
        for fragment in expected_fragments:
            assert any(fragment in e for e in errs), f"Self-test missed check: {fragment}; got {errs}"
        assert not any("assets/md.svg" in e for e in errs), f"Markdown ref falsely flagged: {errs}"
        assert not any("assets/bare.svg" in e for e in errs), f"Single-quoted bare ref falsely flagged: {errs}"

    # Verify required-metric presence when both EN and ZH fail extraction, plus exact 1-decimal & bounds standing checks.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "assets").mkdir()
        (root / "assets" / "role-maintainer.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8"
        )
        (root / "README.md").write_text(
            '<img src="./assets/role-maintainer.svg" alt="Maintainer · 74 merged PRs" />\n'
            "**11 official coding CLIs** a 15-tool stdio MCP server\n"
            "**78** merged pull requests\n"
            "| [**rullerzhou-afk/clawd-on-desk**](https://example.com) | M | [**74 merged PRs**](https://example.com) |\n"
            "| [**liuyunlin/cli-trainer**](https://example.com) | C | [**13 commits**](https://example.com) · [**3 PRs**](https://example.com) |\n"
            "| [**XTLS/Xray-core**](https://example.com) | C | [**PR #1**](https://example.com/pull/1) |\n"
            "| Exact (`256 / 4,185` · Top 6.1%) | Ok | `2026.06` |\n"
            "| Tight (`256 / 4,185` · Top 6.0%) | OffLow | `2026.06` |\n"
            "| ZeroTotal (`10 / 0` · Top 1.0%) | BadZero | `2026.06` |\n"
            "| ZeroRank (`0 / 100` · Top 0.0%) | BadZeroRank | `2026.06` |\n"
            "| OverRank (`500 / 100` · Top 500.0%) | BadOver | `2026.06` |\n",
            encoding="utf-8",
        )
        (root / "README.zh-CN.md").write_text(
            '<img src="./assets/role-maintainer.svg" alt="Maintainer · 74 个已合并 PR" />\n'
            "**11 款官方编程 CLI** 15 工具 stdio MCP Server\n"
            "**78** 个已合并 PR\n"
            "| [**rullerzhou-afk/clawd-on-desk**](https://example.com) | 维护者 | [**74 个已合并 PR**](https://example.com) |\n"
            "| [**liuyunlin/cli-trainer**](https://example.com) | 核心贡献者 | [**13 次提交**](https://example.com) · [**3 个 PR**](https://example.com) |\n"
            "| [**XTLS/Xray-core**](https://example.com) | 贡献者 | [**PR #1**](https://example.com/pull/1) |\n"
            "| 精确（`256 / 4,185` · Top 6.1％） | Ok | `2026.06` |\n"
            "| 偏高（`256 / 4,185` · Top 6.2％） | OffHigh | `2026.06` |\n"
            "| 零总数（`10 / 0` · Top 1.0％） | BadZero | `2026.06` |\n"
            "| 零排名（`0 / 100` · Top 0.0％） | BadZeroRank | `2026.06` |\n"
            "| 超排名（`500 / 100` · Top 500.0％） | BadOver | `2026.06` |\n",
            encoding="utf-8",
        )
        edge_errs = validate_repo(root)
        expected_edge = [
            "Missing required metric 'headline_pr_total' in README.md",
            "Missing required metric 'headline_pr_total' in README.zh-CN.md",
            "Standing percentage mismatch in README.md:8: 256/4185 is 6.1%, stated Top 6.0%",
            "Standing percentage mismatch in README.zh-CN.md:8: 256/4185 is 6.1%, stated Top 6.2%",
            "Invalid competition standing in README.md:9: 10/0",
            "Invalid competition standing in README.md:10: 0/100",
            "Invalid competition standing in README.md:11: 500/100",
            "Invalid competition standing in README.zh-CN.md:9: 10/0",
            "Invalid competition standing in README.zh-CN.md:10: 0/100",
            "Invalid competition standing in README.zh-CN.md:11: 500/100",
        ]
        for fragment in expected_edge:
            assert any(fragment in e for e in edge_errs), f"Edge self-test missed: {fragment}; got {edge_errs}"
        assert len(edge_errs) == len(expected_edge), f"Unexpected extra errors in edge self-test: {edge_errs}"

    _run_http_self_test()


def _write_step_summary(rows: list[tuple[str, int, int | None, str]]) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path or not rows:
        return
    lines = [
        "### Upstream Profile Metric Check",
        "",
        "| Metric | README | Live | Status |",
        "| :--- | :---: | :---: | :--- |",
    ]
    for label, declared, live, status in rows:
        live_str = str(live) if live is not None else "n/a"
        lines.append(f"| {label} | `{declared}` | `{live_str}` | {status} |")
    lines.append("")
    with open(summary_path, "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--forbid", action="append", default=[], help="Extra forbidden term to reject")
    parser.add_argument("--check-links", action="store_true", help="Probe external HTTPS links for liveness")
    parser.add_argument("--strict-links", action="store_true", help="Treat transient link warnings as failures")
    parser.add_argument("--check-upstream", action="store_true", help="Compare declared metrics against live upstream sources")
    parser.add_argument("--strict-upstream", action="store_true", help="Fail when README trails live upstream counts or fetch fails")
    parser.add_argument("--link-timeout", type=float, default=10.0, help="Per-request timeout in seconds")
    parser.add_argument("--self-test", action="store_true", help="Run built-in behavioral self-test")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        print("Self-test passed (19 L1/L2 static branches + 5 link-check branches + 4 upstream-drift branches verified).")
        return 0

    errors = validate_repo(args.root, extra_forbidden=args.forbid)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    svg_count = len(list((args.root / "assets").rglob("*.svg")))
    print(f"OK: L1/L2 checks passed ({svg_count} SVGs, local refs, EN/ZH parity, arithmetic & typography guards).")

    exit_code = 0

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
            exit_code = 1
        else:
            print(
                f"OK: Checked {len(urls)} external HTTPS URLs "
                f"({len(urls) - len(skipped) - len(warnings)} ok, {len(warnings)} warn, {len(skipped)} skipped)."
            )

    if args.check_upstream:
        up_fails, up_warns, up_rows = check_upstream(
            args.root,
            timeout=args.link_timeout,
            strict=args.strict_upstream,
        )
        _write_step_summary(up_rows)
        for label, declared, live, status in up_rows:
            live_str = str(live) if live is not None else "n/a"
            print(f"UPSTREAM [{status}]: {label} (README={declared}, live={live_str})")
        for item in up_warns:
            print(f"WARN UPSTREAM: {item}", file=sys.stderr)
        if up_fails:
            for item in up_fails:
                print(f"FAIL UPSTREAM: {item}", file=sys.stderr)
            exit_code = 1

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
