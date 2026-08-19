#!/usr/bin/env python3
"""Fetch Tone of Voice and glossary from Google Docs/Sheets into brand/cache/."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "brand" / "sources.yaml"
CACHE = ROOT / "brand" / "cache" if (ROOT / "brand").is_dir() else Path.home() / ".cache" / "udora-figma-copy"
USER_AGENT = "UdoraCopyAgent/1.0 (brand fetch)"
DEFAULT_SOURCES = {
    "tov": "https://docs.google.com/document/d/1YkxQOot4A_4TzAAElOpsaoaOZItLHQika0a19WtMLZk/edit?usp=sharing",
    "glossary": "https://docs.google.com/spreadsheets/d/1bqgZnRqjzJdKg8t2j96A9n7Q5UFL8uW9mZrP5eT2vuc/edit?usp=sharing",
}

DOC_ID = re.compile(r"/document/d/([a-zA-Z0-9_-]+)")
SHEET_ID = re.compile(r"/spreadsheets/d/([a-zA-Z0-9_-]+)")
KEY_LINE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*)\s*:\s*(.*)$")
SHEET_TAB = re.compile(
    r'items\.push\(\{name:\s*"([^"]+)".*?gid:\s*"(\d+)"',
    re.S,
)


def parse_sources(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = KEY_LINE.match(line)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip().strip("\"'")
        if value:
            data[key] = value
    return data


def looks_like_login_html(body: str) -> bool:
    head = body[:800].lower()
    return "<html" in head and (
        "accounts.google.com" in head
        or "sign in" in head
        or "servicelogin" in body[:4000].lower()
    )


def fetch_bytes(url: str) -> bytes:
    curl = shutil.which("curl")
    if curl:
        result = subprocess.run(
            [
                curl,
                "-sL",
                "--fail",
                "--max-time",
                "45",
                "-A",
                USER_AGENT,
                url,
            ],
            capture_output=True,
        )
        if result.returncode != 0:
            err = result.stderr.decode("utf-8", errors="replace").strip()
            raise SystemExit(f"Cannot fetch {url}\n{err or f'curl exit {result.returncode}'}")
        return result.stdout

    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "text/plain,text/csv,text/html,*/*"},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        raise SystemExit(
            f"Cannot fetch {url}\nHTTP {exc.code}. Share the doc as Anyone with the link → Viewer."
        ) from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Cannot fetch {url}\n{exc.reason}") from exc


def fetch_text(url: str) -> str:
    payload = fetch_bytes(url)
    for encoding in ("utf-8-sig", "utf-8"):
        try:
            text = payload.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        text = payload.decode("utf-8", errors="replace")
    text = text.strip()
    if not text or looks_like_login_html(text):
        raise SystemExit(
            f"Google returned a login page for {url}. "
            "Share the document as Anyone with the link → Viewer."
        )
    return text


def fetch_document(url: str) -> str:
    doc = DOC_ID.search(url)
    if not doc:
        return fetch_text(url)
    return fetch_text(
        f"https://docs.google.com/document/d/{doc.group(1)}/export?format=txt"
    )


def fetch_spreadsheet(url: str) -> str:
    sheet = SHEET_ID.search(url)
    if not sheet:
        return fetch_text(url)
    file_id = sheet.group(1)
    html = fetch_text(
        f"https://docs.google.com/spreadsheets/d/{file_id}/htmlview"
    )
    tabs = SHEET_TAB.findall(html)
    if not tabs:
        return fetch_text(
            f"https://docs.google.com/spreadsheets/d/{file_id}/export?format=csv"
        )

    chunks: list[str] = []
    for name, gid in tabs:
        csv = fetch_text(
            f"https://docs.google.com/spreadsheets/d/{file_id}/export?format=csv&gid={gid}"
        )
        chunks.append(f"# sheet: {name}\n{csv}")
    return "\n\n".join(chunks)


def write_cache(name: str, text: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.txt"
    path.write_text(text + "\n", encoding="utf-8")
    return path


def main() -> int:
    sources = dict(DEFAULT_SOURCES)
    if SOURCES.exists():
        sources.update(parse_sources(SOURCES))
    missing = [key for key in ("tov", "glossary") if not sources.get(key)]
    if missing:
        raise SystemExit(
            "Missing TOV/glossary URLs. Empty keys: " + ", ".join(missing)
        )

    meta: dict[str, object] = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "files": {},
    }
    for name, url in sources.items():
        if SHEET_ID.search(url):
            text = fetch_spreadsheet(url)
        elif DOC_ID.search(url):
            text = fetch_document(url)
        else:
            text = fetch_text(url)
        path = write_cache(name, text)
        try:
            stored = str(path.relative_to(ROOT))
        except ValueError:
            stored = str(path)
        meta["files"][name] = {
            "url": url,
            "path": stored,
            "chars": len(text),
        }
        print(f"OK  {name}: {path} ({len(text)} chars)")

    (CACHE / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
