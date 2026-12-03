"""Check your work.

    python check.py 1.3            check step 1.3
    python check.py 1              check all steps of lesson 1
    python check.py 6              lesson 6: are the clues of your own tests real?
    python check.py setup          is my computer ready for the class?
    python check.py --reset 1.3    put the files of step 1.3 back to how they were (your version is kept as a .bak copy)

In VS Code: open a file of the step and press Ctrl+Shift+B (Mac: Cmd+Shift+B).

Lessons 1 and 2 are notebooks. There, check("1.3") in the notebook checks the cells as you ran them; check.py checks
the SAVED notebook, and --reset puts the cells of one step back (the whole notebook for --reset 1).
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))


def main(args: list[str]) -> int:
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if args[0] == "setup":
        import doctor
        return doctor.main()
    asked = (args[1] if args[0] == "--reset" and len(args) > 1 else args[0]).replace("\\", "/")
    if asked.split(".")[0] == "6" or "l06_water_meter" in asked:        # lesson 6: your own tests, are they clues?
        import meter_check
        return meter_check.cli(asked, reset_files=args[0] == "--reset")
    if asked.split(".")[0] == "7" or "l07_github_actions" in asked:     # lesson 7 checks your repository my-calculator
        sys.path.insert(0, str(ROOT / "lessons" / "l07_github_actions"))
        import lesson7
        return lesson7.cli(asked, reset=args[0] == "--reset")
    if asked.split(".")[0] in ("10", "11", "12") or "_allure_" in asked:   # lessons 10 to 12 read the Allure files
        import allure_kit
        return allure_kit.cli(asked.split("/")[1][1:3].lstrip("0") if "/" in asked else asked,
                              reset=args[0] == "--reset")
    try:
        import pytest  # noqa: F401
    except ImportError:
        print("[FAIL] pytest is not installed in the Python you are using:")
        print(f"       {sys.executable}")
        print("       Hint: go back to lesson 0, parts B and D (make the environment, install the packages).")
        return 1
    import checker
    import notebook_kit
    import steps

    reset = args[0] == "--reset"
    name = args[1] if reset and len(args) > 1 else args[0]
    found = steps.find(name)
    if not found:
        print(f"There is nothing to check for: {name}")
        print("Give a step, for example: python check.py 1.3 (or open a file of a step and press Ctrl+Shift+B).")
        return 1
    if reset:
        for line in notebook_kit.reset([s for s in found if notebook_kit.is_notebook_step(s)]):
            print(line)
        for step in found:
            if notebook_kit.is_notebook_step(step):
                continue
            for file in checker.files_of(step):
                path = checker.LESSONS / step.folder / file
                text = checker.original(step, file)
                if path.is_file() and path.read_text(encoding="utf-8") == text:
                    continue
                if path.is_file():
                    path.replace(path.with_name(path.name + ".bak"))
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")
                print(f"reset {path.relative_to(ROOT).as_posix()}")
        return 0

    reports = [notebook_kit.check_saved(step) if notebook_kit.is_notebook_step(step) else checker.check_step(step)
               for step in found]
    if len(reports) == 1:
        print(reports[0].text())
    else:
        for rep in reports:
            print(f"  [{'PASS' if rep.ok else 'FAIL'}] step {rep.step.id}  {rep.step.title}")
        print(f"  {sum(r.ok for r in reports)} of {len(reports)} steps done.")
    return 0 if all(r.ok for r in reports) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
