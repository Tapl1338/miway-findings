#!/usr/bin/env python3
"""Rebuild methods-one-pager.pdf from methods-one-pager.html.

The PDF used to be a hand-redacted artifact with no source: its text layer came out of order and
every number bump meant surgery on the page. The HTML in this folder is the source of truth now;
this script prints it with the same headless Chromium both of the installed browsers provide.

    python build-one-pager.py            # rebuild in place
    python build-one-pager.py --check    # report whether a rebuild would change anything

Requires Chrome or Edge. No other dependencies.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, "methods-one-pager.html")
PDF = os.path.join(HERE, "methods-one-pager.pdf")

CANDIDATES = [
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_browser() -> str:
    for env in ("CHROME_PATH", "EDGE_PATH"):
        p = os.environ.get(env)
        if p and os.path.exists(p):
            return p
    for p in CANDIDATES:
        if os.path.exists(p):
            return p
    for name in ("chrome", "chromium", "chromium-browser", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    sys.exit("no Chrome/Edge found; set CHROME_PATH to the browser binary")


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build(browser: str, out: str) -> None:
    url = "file:///" + HTML.replace("\\", "/").lstrip("/") if os.name == "nt" else "file://" + HTML
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=3000",
        f"--print-to-pdf={out}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not os.path.exists(out):
        sys.exit(f"browser produced no PDF\ncmd: {' '.join(cmd)}\n{res.stdout}\n{res.stderr}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report drift without writing")
    args = ap.parse_args()

    browser = find_browser()
    before = sha(PDF) if os.path.exists(PDF) else None
    tmp = os.path.join(tempfile.mkdtemp(), "methods-one-pager.pdf")
    build(browser, tmp)
    after = sha(tmp)

    if args.check:
        # Headless Chromium is not byte-deterministic (fresh object ids and timestamps every run),
        # so compare what a reader sees: page count plus the text layer. Byte hashes only ever
        # matched by luck and would report drift on every clean tree.
        print(f"browser: {browser}")
        print(f"committed PDF sha256: {before}")
        print(f"rebuilt  PDF sha256: {after}")
        try:
            import pymupdf  # optional; only needed for --check
        except ImportError:
            print("pymupdf not installed - falling back to byte comparison")
            sys.exit(0 if before == after else 1)

        def text_of(path: str):
            d = pymupdf.open(path)
            return d.page_count, " ".join(" ".join(p.get_text() for p in d).split())

        c_pages, c_text = text_of(PDF) if os.path.exists(PDF) else (0, "")
        r_pages, r_text = text_of(tmp)
        if (c_pages, c_text) == (r_pages, r_text):
            print(f"in sync: {r_pages} page(s), identical text layer")
            sys.exit(0)
        print(f"DRIFT: pages {c_pages}->{r_pages}, text differs")
        for a, b in zip(c_text.split(' '), r_text.split(' ')):
            if a != b:
                print(f"  first difference: {a!r} -> {b!r}")
                break
        sys.exit(1)

    shutil.copyfile(tmp, PDF)
    print(f"wrote {PDF} ({os.path.getsize(PDF)} bytes) from {os.path.basename(HTML)}")
    print(f"sha256 {after}")


if __name__ == "__main__":
    main()
