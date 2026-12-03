"""Lesson 7b: GitHub Actions, built from the workflow of the reference repository actions_tdd."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _l07 import LESSON, check_and_catch_up, commit, for_me, push, setup  # noqa: E402, F401 (the builder reads LESSON)
from nb import code, exercise, md, see, solution_only  # noqa: E402

NAME = "7b_github_actions"

WORKFLOW = ".github/workflows/tests.yml"

CELLS = [
    md("""
    # Lesson 7b · GitHub Actions: your checks on GitHub's computers

    **About 40 minutes.** Your repository goes to GitHub. From then on, every push starts a **workflow**: GitHub
    takes a fresh computer, gets your code, and runs your tests and your pre-commit gate. Nobody can skip it,
    and everybody sees the result: a green tick or a red cross next to every commit.

    | Step | You do |
    |---|---|
    | 7.9 | put your repository on GitHub, watch the first workflow run |
    | 7.10 | run the pre-commit gate on GitHub too: it finds the mistake you smuggled in (step 7.8) |
    | 7.11 | check a pull request before it gets into `main` |
    | 7.12 | test on three Python versions at once |

    **You need** a free account on [github.com](https://github.com/) and notebook 7a done. Missed 7a? Run the
    setup cell, then the cell it suggests: the course builds the repository of 7a for you.

    Same rules as in 7a: Shift+Enter from top to bottom, blanks `____`, **in the editor** means the file in
    `my-calculator`, and every step ends with a check and a catch-up cell. The answers:
    `solutions/l07_github_actions/7b_github_actions_solution.ipynb`.
    """),
    md("## 0 · Setup"),
    setup("7b"),
    see("""
    ...
    [PASS] pre-commit 4.7.0
    ...
    Ready.
    """, when="both"),

    md("""
    ## How a workflow is built

    The reference repository `actions_tdd` has this workflow. It tests the calculator, builds its documentation and
    puts the documentation on a website:
    """),
    code("""
    T.reference_workflow()
    """),
    md("""
    | Word | Line | Means |
    |---|---|---|
    | `on:` | 6 | **when** GitHub runs it: here on every push to the branch `main` |
    | `jobs:` | 16 | the work. Every job runs on its own fresh computer |
    | `runs-on:` | 19 | which computer: `ubuntu-latest` is Linux |
    | `steps:` | 20 | what the job does, one after the other |
    | `uses:` | 22 | a ready-made step, an **action**: `actions/checkout` gets your code, `actions/setup-python` installs Python |
    | `run:` | 30 | a command, as you would type it in a terminal |
    | `needs:` | 36 | this job waits until another one has succeeded |

    In step 7.7 you copied its first job. Your workflow looks like this:
    """),
    code(f"""
    T.show("{WORKFLOW}")
    """),

    # ------------------------------------------------------------------------------------------ 7.9
    md("""
    ## Step 7.9 · Your repository on GitHub

    **Why.** GitHub can only run what it has. Your repository needs a home on GitHub, and every commit you want
    checked must be **pushed** there.

    **Your turn, in VS Code** (about 2 minutes):

    1. Click **Source Control** in the bar on the far left (the icon with three dots and lines). If it lists two
       repositories, use the one called **my-calculator**.
    2. Click **Publish Branch**.
    3. Choose **Publish to GitHub public repository**, name `my-calculator`. Public, because the website of
       notebook 7c needs it.
    4. VS Code asks you to sign in to GitHub: allow it in the browser, come back.
    5. Wait for the message that it was published.

    <details><summary>The same in a terminal, if the button does not work</summary>

    On github.com: **+** (top right), **New repository**, name `my-calculator`, **Public**, add nothing else
    (no README), **Create repository**. Then in the VS Code terminal (replace `YOU` with your GitHub name):

    ```bash
    cd my-calculator
    git remote add origin https://github.com/YOU/my-calculator.git
    git push -u origin main
    ```
    </details>

    Then run this cell. `origin` is git's name for the copy on GitHub.
    """),
    solution_only("""
    # What Publish Branch does, as commands (YOU is your GitHub name):
    run("git remote add origin https://github.com/YOU/my-calculator.git")
    run("git push -u origin main")
    """),
    code("""
    run("git remote -v")
    run("git status")
    """),
    see("""
    $ git remote -v
    origin ...
    origin ...
    $ git status
    On branch main
    Your branch is up to date with 'origin/main'.
    ...
    nothing to commit, working tree clean
    """),
    md("""
    The push started your workflow. Open your repository on github.com and click the tab **Actions**: a run
    called after your last commit, *Add a test for average*. Click it to watch the job `tests` run its steps.
    This cell asks GitHub the same:
    """),
    code("""
    T.actions()
    """),
    md("""
    **You should see** (after about half a minute; run the cell again while it says `in_progress`):

    ```text
    Workflow runs of your last commit abc1234 (Add a test for average):
      Tests (push): success
        tests                    success
    ```

    Green. The tests pass, although you smuggled a mistake into `test_calculator.py`: the workflow only runs the
    tests. That changes now.
    """),
    *check_and_catch_up("7.9"),

    # ------------------------------------------------------------------------------------------ 7.10
    md(f"""
    ## Step 7.10 · The same gate on GitHub

    **Why.** The pre-commit gate on your computer can be skipped (`--no-verify`) or forgotten (a teammate never
    typed `pre-commit install`). A job in the workflow runs the same hooks on every push. On GitHub, nobody can
    skip it.

    **Your turn, in the editor.** Open `my-calculator/{WORKFLOW}`, go to the very end (**Ctrl+End**) and paste
    this job. The first line is empty, and `pre-commit:` starts with exactly 2 spaces, like `tests:`.

    ```yaml

      pre-commit:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v7
          - uses: actions/setup-python@v7
            with:
              python-version: "3.12"
          - run: python -m pip install pre-commit==4.7.0
          - run: pre-commit run --all-files --show-diff-on-failure
    ```

    Save. It is the command you know from step 7.2. `--show-diff-on-failure` prints what a fixing hook would
    change, because on GitHub you cannot look at the files.
    """),
    for_me("edit_for_me", "7.10"),
    md("Commit. Your own gate checks the new YAML before it goes to GitHub:"),
    code(commit("Run pre-commit on GitHub", add=".github")),
    see("""
    $ git commit -m "Run pre-commit on GitHub"
    ...
    check yaml...............................................................Passed
    ...
    [main abc1234] Run pre-commit on GitHub
    """),
    md("""
    **Your turn.** Push: in **Source Control**, click **Sync Changes** (or type `git push` in the terminal, in the
    folder `my-calculator`). Then ask GitHub:
    """),
    push(),
    code("""
    T.actions()
    """),
    md("""
    **You should see** (when it has finished):

    ```text
      Tests (push): failure
        tests                    success
        pre-commit               failure
    ```

    Red: GitHub found the mistake of step 7.8. On github.com, click the run, then the job **pre-commit**, then
    the red step. Near the bottom:

    ```text
    flake8...................................................................Failed
    - hook id: flake8
    - exit code: 1

    test_calculator.py:4:1: F401 'os' imported but unused
    ```

    GitHub also sends you an e-mail: *Run failed*. A red cross is now next to the commit, for everybody to see.

    **Your turn, in the editor.** In `test_calculator.py`, delete the line `import os`. Save. Commit (your gate
    checks `test_calculator.py` this time, because you changed it) and push again (**Sync Changes**).
    """),
    for_me("fix", "7.10"),
    code(commit("Remove an import nobody uses", add="test_calculator.py")),
    see("""
    ...
    flake8...................................................................Passed
    [main abc1234] Remove an import nobody uses
    """),
    push(),
    code("""
    T.actions()
    """),
    md("""
    **You should see:** both jobs `success`. Green again, and this time everything was checked.
    """),
    *check_and_catch_up("7.10"),

    # ------------------------------------------------------------------------------------------ 7.11
    md(f"""
    ## Step 7.11 · Checks on a pull request

    **Why.** In a team, nobody pushes straight to `main`. You work on a **branch**, then open a **pull request**
    (PR): *please take my changes into main*. The checks run on the PR, and a red cross says: do not merge. The
    workflow of the reference repository only runs on pushes to `main`, so a PR is never checked before it is
    merged.

    **Your turn, in the editor.** In `{WORKFLOW}`, add one line below `branches: [main]`, with 2 spaces at the
    start, like `push:`:

    ```yaml
    on:
      push:
        branches: [main]
      pull_request:
    ```

    Save, commit with the next cell, push (**Sync Changes**).
    """),
    for_me("edit_for_me", "7.11"),
    code(commit("Run the workflow on pull requests too", add=".github")),
    see("""
    ...
    [main abc1234] Run the workflow on pull requests too
    """),
    push(),
    md("""
    Now somebody makes `divide` faster, they say. **Your turn:** make a branch for the change. One blank.

    | Blank | Type |
    |---|---|
    | the name of the new branch | `faster-divide` |

    `git switch -c NAME` makes a new branch and switches to it; your commits go there, `main` stays as it is.
    """),
    exercise("""
    run("git switch -c «faster-divide»")        # YOUR CODE: faster-divide
    """),
    see("""
    $ git switch -c faster-divide
    Switched to a new branch 'faster-divide'
    """),
    md("""
    **Your turn, in the editor.** In `calculator.py`, in `divide`, change `return a / b` into `return a // b`
    (two slashes). Save and commit:
    """),
    for_me("plant", "7.11"),
    code(commit("Make divide faster")),
    see("""
    ...
    black....................................................................Passed
    flake8...................................................................Passed
    [faster-divide abc1234] Make divide faster
    """),
    md("""
    **All Passed.** `a // b` is tidy code, just wrong: `5 // 2` is `2`, not `2.5`. pre-commit checks how the code
    looks; only tests check what it does.

    **Your turn, on GitHub** (about 3 minutes):

    1. Push the branch: **Source Control**, **Publish Branch** (or `git push -u origin faster-divide` in the
       terminal).
    2. On github.com, in your repository, a yellow bar says *faster-divide had recent pushes*. Click
       **Compare & pull request**, then **Create pull request**.
    3. Wait a minute. The pull request shows *Some checks were not successful*. Click **Details** next to the red
       job `tests`: `AssertionError: 2 != 2.5`.
    4. Do **not** merge. Click **Close pull request** at the bottom.

    Then come back to `main`:
    """),
    solution_only("""
    # What Publish Branch does for the new branch:
    run("git push -u origin faster-divide")
    """),
    code("""
    run("git switch main")
    T.actions("faster-divide")
    """),
    see("""
    $ git switch main
    Switched to branch 'main'
    ...
    """),
    md("""
    **You should see** at `T.actions("faster-divide")`: a run `Tests (pull_request): failure`. The bug never got
    into `main`.
    """),
    *check_and_catch_up("7.11"),

    # ------------------------------------------------------------------------------------------ 7.12
    md(f"""
    ## Step 7.12 · Many Pythons at once

    **Why.** Your users have different Python versions. A **matrix** runs the same job once for every version, all
    at the same time, on separate computers.

    **Your turn, in the editor.** Two changes in the job `tests` of `{WORKFLOW}`:

    | Where | Do |
    |---|---|
    | right below `tests:` | paste the three lines of `strategy:` (4 spaces before `strategy:`) |
    | in `setup-python` | `python-version: "3.12"` becomes `python-version: ${{{{ matrix.python }}}}` |

    The job then starts like this:

    ```yaml
      tests:
        strategy:
          matrix:
            python: ["3.12", "3.13", "3.14"]
        runs-on: ubuntu-latest
        steps:
          - name: Check out the code
            uses: actions/checkout@v7

          - name: Set up Python
            uses: actions/setup-python@v7
            with:
              python-version: ${{{{ matrix.python }}}}
    ```

    Only change the `python-version` of the job `tests`. The job `pre-commit` keeps `"3.12"`. Save, commit,
    push (**Sync Changes**).
    """),
    for_me("edit_for_me", "7.12"),
    code(commit("Test on three Python versions", add=".github")),
    see("""
    ...
    check yaml...............................................................Passed
    ...
    [main abc1234] Test on three Python versions
    """),
    push(),
    code("""
    T.actions()
    """),
    md("""
    **You should see:** four jobs, `tests (3.12)`, `tests (3.13)`, `tests (3.14)` and `pre-commit`, all
    `success`. On github.com, the run shows the three test jobs side by side.
    """),
    *check_and_catch_up("7.12"),

    # ------------------------------------------------------------------------------------------ end
    md("""
    ## What you built

    Your workflow compared with the one of the reference repository (its documentation part comes in 7c):
    """),
    code(f"""
    T.show("{WORKFLOW}")
    """),
    md("""
    | Reference `actions_tdd` | Yours | Why |
    |---|---|---|
    | runs on pushes to `main` | also on pull requests | a change is checked **before** it gets into `main` |
    | Python 3.11 | 3.12, 3.13 and 3.14, in a matrix | every version your users have |
    | `checkout@v4`, `setup-python@v5` | `@v7` | newer versions of the actions |
    | no style checks | the job `pre-commit` | the gate of 7a, and nobody can skip it |

    | You see | It means |
    |---|---|
    | a yellow dot next to a commit | the workflow is running |
    | a green tick | every job passed |
    | a red cross | a job failed: click it, then the red step, read the end of its log |

    Next: [notebook 7c · documentation on GitHub Pages](7c_docs_pages.ipynb).
    """),
]
