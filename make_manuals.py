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


def manual_numbers():
    src = (HERE / "teams.js").read_text(encoding="utf-8")
    return [int(n) for n in re.findall(r"manual:\s*(\d+)", src)]


def main():
    browser = find_browser()
    OUT.mkdir(exist_ok=True)
    base = (HERE / "manuals.html").as_uri()
    jobs = [(f"?m={n}", f"Manual_{n}.pdf") for n in manual_numbers()]
    jobs += [("", "All_manuals_print.pdf"), ("?key", "Coordinator_answer_key.pdf")]
    with tempfile.TemporaryDirectory() as profile:      # own profile: works while the browser is open
        for query, name in jobs:
            target = OUT / name
            r = subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                                "--no-first-run", f"--user-data-dir={profile}",
                                "--virtual-time-budget=4000", f"--print-to-pdf={target}", base + query],
                               capture_output=True, text=True, timeout=120)
            if not target.is_file():
                print(r.stderr, file=sys.stderr)
                sys.exit(f"could not write manuals/{name}")
            print("wrote manuals/" + name)


if __name__ == "__main__":
    main()
