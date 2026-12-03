"""Cells that the three notebooks of lesson 7 share (7a pre-commit, 7b GitHub Actions, 7c documentation)."""

from nb import code, exercise, solution_only

LESSON = "l07_github_actions"


def setup(notebook: str) -> dict:
    """The first code cell: find the class folder, load the helpers T and run, check the tools."""
    return code(f"""
    import sys, pathlib
    folder = pathlib.Path.cwd()
    while not (folder / "check.py").exists() and folder != folder.parent:
        folder = folder.parent                      # go up to the class folder (the one with check.py)
    sys.path.insert(0, str(folder / "lessons" / "l07_github_actions"))

    import lesson7 as T                             # the helpers of this lesson
    from lesson7 import run                         # run("git status") is like typing git status in a terminal

    T.start("{notebook}")
    """)


def for_me(what: str, step: str) -> dict:
    """The fallback cell: commented out for students, active in the solution notebook."""
    return exercise("# Only if the editor did not work: delete the # at the start of the next line, then run this "
                    f'cell.\n«# ⇒»T.{what}("{step}")\n')


def commit(message: str, add: str = "calculator.py") -> str:
    return f"""
    run("git add {add}")
    run('git commit -m "{message}"')
    """


def push() -> dict:
    """Students push with the Sync Changes button (the notebook cannot log in); the solution pushes in code."""
    return solution_only("""
    # What the Sync Changes button does:
    run("git push")
    """)


def check_and_catch_up(step: str) -> list[dict]:
    return [code(f'T.check("{step}")'), code(f'T.catch_up("{step}")')]
