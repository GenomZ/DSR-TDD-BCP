"""python check.py setup: is this computer ready for the class?"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIN_PYTHON = (3, 12)
MIN_NODE = (22, 18)


def tool_version(name: str) -> tuple[int, ...] | None:
    exe = shutil.which(name)
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    found = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", out)
    return tuple(int(x) for x in found.groups() if x) if found else None


def dots(numbers) -> str:
    return ".".join(str(n) for n in numbers)


def main() -> int:
    failed = 0

    def line(ok: bool, what: str, hint: str = "", needed_now: bool = True) -> None:
        nonlocal failed
        mark = "PASS" if ok else ("FAIL" if needed_now else "NOTE")
        print(f"  [{mark}] {what}")
        if not ok and hint:
            print(f"         Hint: {hint}")
        failed += mark == "FAIL"

    print("Needed today")
    line(sys.version_info[:2] >= MIN_PYTHON, f"Python {dots(sys.version_info[:3])} (needed: {dots(MIN_PYTHON)} or newer)",
         "install a newer Python from python.org, then make the environment again (lesson 0, part B)")
    line(sys.prefix != sys.base_prefix, "this is the Python of the class environment (.venv)",
         "choose the .venv kernel or interpreter in VS Code (lesson 0, part B), open a new terminal, try again")
    for raw in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        name, _, wanted = raw.partition("==")
        if not wanted or raw.startswith("#"):
            continue
        try:
            have = version(name)
        except PackageNotFoundError:
            have = "not installed"
        line(have == wanted, f"{name} {have}" + ("" if have == wanted else f" (the class uses {wanted})"),
             "run: python -m pip install -r requirements.txt", needed_now=have == "not installed")

    print("Needed later")
    git = tool_version("git")
    line(git is not None, f"git {dots(git) if git else 'not found'} (lesson 7)", "install it from git-scm.com", needed_now=False)
    node = tool_version("node")
    line(node is not None and node >= MIN_NODE,
         f"Node {dots(node) if node else 'not found'} (lessons 10 to 12, needed: {dots(MIN_NODE)} or newer)",
         "install the LTS version from nodejs.org (lesson 10, part B)", needed_now=False)
    import allure_kit
    allure = allure_kit.allure_version()
    line(allure.startswith("3."), f"Allure {allure or 'not found'} (lessons 10 to 12, the class uses {allure_kit.ALLURE_VERSION})",
         "in the class folder: npm install (lesson 10, part C)", needed_now=False)
    print("  [NOTE] You also need a free account on github.com (lesson 7). This check cannot see it.")
    print("Ready." if not failed else "Not ready yet: fix the first [FAIL] and run this again.")
    return 1 if failed else 0
