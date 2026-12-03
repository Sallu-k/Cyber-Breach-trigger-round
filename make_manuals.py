"""Print the team manuals from teams.js into ./manuals/ as PDFs.

    python make_manuals.py

Uses the Edge or Chrome already on the PC (headless print-to-PDF), so nothing
needs installing. Without Python: open manuals.html in Chrome/Edge and print it
(A4, margins none, background graphics on); manuals.html?m=3 is one manual,
manuals.html?key the answer key.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "manuals"


def find_browser():
    names = ["msedge", "chrome", "google-chrome", "chromium", "chromium-browser"]
    for n in names:
        if shutil.which(n):
            return shutil.which(n)
    pf = [os.environ.get(k, "") for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
    candidates = [Path(p) / "Microsoft/Edge/Application/msedge.exe" for p in pf] + \
                 [Path(p) / "Google/Chrome/Application/chrome.exe" for p in pf] + \
                 [Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                  Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")]
    for c in candidates:
        if c.is_file():
            return str(c)
    sys.exit("Edge or Chrome not found. Open manuals.html in a browser and print it instead.")


def wait_for_file(path, timeout=30):
    """True once the PDF exists and its size has stopped changing."""
    end, last = time.time() + timeout, -1
    while time.time() < end:
        size = path.stat().st_size if path.is_file() else -1
        if size > 0 and size == last:
            return True
        last = size
        time.sleep(0.5)
    return False


def manual_numbers():
    src = (HERE / "teams.js").read_text(encoding="utf-8")
    return [int(n) for n in re.findall(r"manual:\s*(\d+)", src)]


def main():
    browser = find_browser()
    OUT.mkdir(exist_ok=True)
    base = (HERE / "manuals.html").as_uri()
    jobs = [(f"?m={n}", f"Manual_{n}.pdf") for n in manual_numbers()]
    jobs += [("", "All_manuals_print.pdf"), ("?key", "Coordinator_answer_key.pdf")]
    for query, name in jobs:
        target = OUT / name
        target.unlink(missing_ok=True)             # so a print that silently fails is caught below
        # A fresh profile per page: works while the browser is open, and no print hands off to another.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
            r = subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                                "--no-first-run", f"--user-data-dir={profile}",
                                "--virtual-time-budget=4000", f"--print-to-pdf={target}", base + query],
                               capture_output=True, text=True, timeout=120)
            if not wait_for_file(target):          # Edge can return before its print is written
                print(r.stderr, file=sys.stderr)
                sys.exit(f"could not write manuals/{name}")
            print("wrote manuals/" + name)


if __name__ == "__main__":
    main()
