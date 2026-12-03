"""Lesson 7c: Sphinx documentation from docstrings, built with -W and published on GitHub Pages (actions_tdd)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _l07 import LESSON, check_and_catch_up, commit, for_me, push, setup  # noqa: E402, F401 (the builder reads LESSON)
from nb import code, exercise, md, see  # noqa: E402

NAME = "7c_docs_pages"

WORKFLOW = ".github/workflows/tests.yml"

CELLS = [
    md("""
    # Lesson 7c · Documentation on GitHub Pages

    **About 25 minutes.** The docstrings of the calculator (the `\"\"\"text\"\"\"` below every `def`) become a
    website. Sphinx builds it on your computer first, then the workflow builds it on every push and publishes it on
    **GitHub Pages**, at `https://YOU.github.io/my-calculator/`. This is the rest of the reference workflow.

    | Step | You do |
    |---|---|
    | 7.13 | take the documentation of the reference repository, let the gate clean it, build it with Sphinx, fix two warnings |
    | 7.14 | build and publish it from the workflow |

    You need notebooks 7a and 7b done (or the catch-up cell that the setup suggests). The answers:
    `solutions/l07_github_actions/7c_docs_pages_solution.ipynb`.
    """),
    md("## 0 · Setup"),
    setup("7c"),
    see("""
    ...
    [PASS] pre-commit 4.7.0
    ...
    Ready.
    """, when="both"),

    # ------------------------------------------------------------------------------------------ 7.13
    md("""
    ## Step 7.13 · Documentation from docstrings

    **Why.** Documentation that lives next to the code stays up to date: change a docstring, push, the website
    changes. **Sphinx** reads the docstrings and makes HTML pages from them.

    This cell copies the folder `docs` of the reference repository into yours, exactly as it is there:

    | File | What it is |
    |---|---|
    | `docs/source/conf.py` | the settings of Sphinx: name, theme, and `autodoc`, which reads docstrings |
    | `docs/source/index.rst` | the front page, with the table of contents (`toctree`) |
    | `docs/source/code.rst` | the page *API Reference*: `automodule:: calculator` puts every docstring of `calculator.py` there |
    | `docs/requirements.txt` | what the workflow must install: `sphinx`, `sphinx_rtd_theme` |
    """),
    code("""
    T.copy_docs()
    """),
    md("Commit it. Your gate looks at somebody else's files now:"),
    code(commit("Add the documentation", add="docs")),
    see("""
    ...
    fix end of files.........................................................Failed
    - hook id: end-of-file-fixer
    ...
    black....................................................................Failed
    - hook id: black
    - files were modified by this hook
    ...
    reformatted docs/source/conf.py
    ...
    (exit code 1: the command reports a problem)
    """),
    md("""
    Three files had no line break at the end, and `conf.py` was not formatted the black way. All fixed by the hooks.

    **Your turn.** You know this from 7.4: add again, commit again. One blank.

    | Blank | Type |
    |---|---|
    | the git command that puts files into the box | `add` |
    """),
    exercise("""
    run("git «add» docs")                       # YOUR CODE: add
    run('git commit -m "Add the documentation"')
    """),
    see("""
    ...
    [main abc1234] Add the documentation
    ...
    """),
    md("""
    Now build the website on your computer. `-W` turns every warning into an error: a broken link or a missing
    page stops the build, instead of a website with holes.
    """),
    code("""
    T.build_docs()
    """),
    see("""
    $ sphinx-build -W -b html docs/source docs/build
    ...
    WARNING: html_static_path entry '_static' does not exist
    ...
    ...index.rst:9: WARNING: toctree contains reference to nonexisting document 'code  <-- ADD THIS LINE' [toc.not_readable]
    ...
    build finished with problems, 3 warnings (with warnings treated as errors).
    (exit code 1: the command reports a problem)
    """),
    md("""
    Without `-W`, Sphinx says *build succeeded, 3 warnings*, and the website has no link to the API page. That is
    how the reference repository is online now. Two leftovers of a tutorial:

    | File, line | Says | Should say |
    |---|---|---|
    | `docs/source/index.rst`, line 12 (Sphinx says 9: there the table of contents starts) | `   code  <-- ADD THIS LINE` | `   code` (3 spaces before it) |
    | `docs/source/conf.py`, near the end | `html_static_path = ["_static"]` | `html_static_path = []` (there is no folder `_static`) |

    The third warning, *document isn't included in any toctree*, goes away with the first fix.

    **Your turn, in the editor.** Make both changes, save, build again.
    """),
    for_me("fix", "7.13"),
    code("""
    T.build_docs()
    """),
    see("""
    $ sphinx-build -W -b html docs/source docs/build
    ...
    build succeeded.
    ...
    """),
    md("""
    Open the website on your computer. On the left: *API Reference*. Click it: the docstrings of `add`,
    `average`, `divide`, ... are there.
    """),
    code("""
    T.open_docs()
    """),
    md("Commit the two fixes (`docs/build` is in `.gitignore`: the workflow builds it itself):"),
    code(commit("Fix the warnings of the documentation", add="docs")),
    see("""
    ...
    [main abc1234] Fix the warnings of the documentation
     2 files changed, 2 insertions(+), 2 deletions(-)
    """),
    *check_and_catch_up("7.13"),

    # ------------------------------------------------------------------------------------------ 7.14
    md(f"""
    ## Step 7.14 · Publish on GitHub Pages

    **Why.** Every push to `main` builds the documentation again and puts it online. This is the second half of the
    reference workflow, with two changes: `-W`, and the website is only published from `main`, never from a pull
    request.

    **Your turn, on GitHub** (once): in your repository, **Settings**, **Pages** (on the left), at *Source* choose
    **GitHub Actions**.

    **Your turn, in the editor.** Two pastes into `{WORKFLOW}`.

    1. Above the line `jobs:`, paste (the workflow may write to Pages):

    ```yaml
    permissions:
      contents: read
      pages: write
      id-token: write

    ```

    2. At the very end (**Ctrl+End**), paste the two jobs (the first line is empty, 2 spaces before `docs:` and
       `deploy:`):

    ```yaml

      docs:
        needs: [tests, pre-commit]
        runs-on: ubuntu-latest
        steps:
          - uses: actions/checkout@v7
          - uses: actions/setup-python@v7
            with:
              python-version: "3.12"
          - run: python -m pip install -r docs/requirements.txt
          - run: sphinx-build -W -b html docs/source docs/build
          - uses: actions/upload-pages-artifact@v5
            with:
              path: docs/build/

      deploy:
        needs: docs
        if: github.event_name == 'push'
        runs-on: ubuntu-latest
        environment:
          name: github-pages
          url: ${{{{ steps.deployment.outputs.page_url }}}}
        steps:
          - id: deployment
            uses: actions/deploy-pages@v5
    ```

    | Line | Means |
    |---|---|
    | `needs: [tests, pre-commit]` | no website from code whose tests or checks are red |
    | `upload-pages-artifact` | packs `docs/build` for Pages |
    | `if: github.event_name == 'push'` | publish only after a push to `main`, not for a pull request |
    | `deploy-pages` | puts the package online |

    Save, commit, push (**Sync Changes**).
    """),
    for_me("edit_for_me", "7.14"),
    code(commit("Publish the documentation on GitHub Pages", add=".github")),
    see("""
    ...
    check yaml...............................................................Passed
    ...
    [main abc1234] Publish the documentation on GitHub Pages
    """),
    push(),
    code("""
    T.actions()
    print("Your website:", T.site())
    """),
    md("""
    **You should see** (after one or two minutes): six jobs `success`, three `tests`, `pre-commit`, `docs`,
    `deploy`. Open the address printed below them. On github.com, the run draws the jobs as a chain:

    ```
    tests (3.12) --+
    tests (3.13) --+
    tests (3.14) --+--> docs --> deploy --> https://YOU.github.io/my-calculator/
    pre-commit ----+
    ```

    Red at `deploy`, *Branch "main" is not allowed to deploy* or *Pages is not enabled*: the setting at the start
    of this step is missing.
    """),
    *check_and_catch_up("7.14"),

    # ------------------------------------------------------------------------------------------ end
    md("""
    ## Lesson 7 in one picture

    ```
    your computer                                     GitHub
    -------------                                     ------
    edit -> git add -> git commit                     push -> workflow:
                         |                                     tests on 3 Pythons
                    pre-commit: 8 hooks                         pre-commit, the same 8 hooks
                    (you can skip it)                           docs with -W
                                                                deploy to Pages
                                                      (nobody can skip it)
    ```

    | Problem | Who finds it first |
    |---|---|
    | untidy code, a typo in a name, a `breakpoint()`, a key, a big file, broken YAML | pre-commit, on your computer |
    | the same, when somebody skipped the gate | the job `pre-commit` on GitHub |
    | code that looks fine but computes wrong (`//`) | the tests, on GitHub, on every pull request |
    | a documentation with holes | `sphinx-build -W` |

    **For your own projects:** copy `.pre-commit-config.yaml` and `.github/workflows/tests.yml` from
    `my-calculator`, change what does not fit, `pre-commit install`. Your repository `my-calculator` stays yours:
    it is on GitHub now.
    """),
]
