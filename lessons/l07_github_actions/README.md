# Lesson 7 · pre-commit and GitHub Actions

**About 110 minutes, three notebooks.** You get your own repository with the calculator of the reference repository
[actions_tdd](https://github.com/GenomZ/actions_tdd). You put a gate in front of every commit (pre-commit with black,
flake8 and the standard hooks) and make mistakes on purpose to see it work. Then GitHub runs the same checks and your
tests on every push and pull request, and publishes the documentation as a website.

| Notebook | Steps | You do | min |
|---|---|---|---|
| [7a · pre-commit](7a_pre_commit.ipynb) | 7.1 to 7.8 | install the gate; commit an unused import, a typo, ugly code, invisible spaces, a `breakpoint()`, a private key, a big file and a broken workflow; sneak past with `--no-verify` | 45 |
| [7b · GitHub Actions](7b_github_actions.ipynb) | 7.9 to 7.12 | publish your repository; GitHub finds the smuggled mistake; checks on a pull request; three Python versions | 40 |
| [7c · Documentation on GitHub Pages](7c_docs_pages.ipynb) | 7.13 to 7.14 | Sphinx with `-W`; build and publish from the workflow | 25 |

## Before you start

| You need | Check |
|---|---|
| git | `python check.py setup` shows `[PASS] git` under "Needed later". Missing: [git-scm.com](https://git-scm.com/), then restart VS Code |
| a free account on [github.com](https://github.com/) | for notebooks 7b and 7c |
| the notebook kernel `.venv` | [how](../l00_setup/README.md#open-a-notebook-and-pick-the-kernel) |
| internet | the first `pre-commit run` downloads black and flake8 (once, one or two minutes) |

## How it works

* The notebooks make a folder `my-calculator` in the class folder: **your own git repository**, separate from the
  class files. You change its files in the editor, the notebooks run git and pre-commit in it.
* `run("git status")` in a notebook is the same as `git status` typed in a terminal in `my-calculator`.
* Every step ends with `T.check("7.3")` (`[PASS]` / `[FAIL]` with a hint) and `T.catch_up("7.3")`: if the step is not
  finished, the course finishes it, so you can always go on.
* `python check.py 7` lists which steps are done; `python check.py 7.3` checks one. Ctrl+Shift+B with a notebook of
  this lesson open checks the steps of that notebook.
* The answers are in `solutions/l07_github_actions`.

## If it goes wrong

| You see | Do this |
|---|---|
| `[FAIL] pre-commit` in the first cell | the kernel is not `.venv` (top right of the notebook), or run `python -m pip install -r requirements.txt` |
| the first `pre-commit run` stops with a network error | pre-commit downloads its hooks from github.com. On a company network ask for the proxy settings; at home try again |
| `Author identity unknown` | step 7.1: run `T.who_am_i()`, fill the cell with `T.i_am(...)` |
| a commit says `nothing to commit` | the change is already committed, or a fixing hook undid your only change: look at `run("git status")` |
| `files were modified by this hook` | not an error: the hook fixed the file. `git add` it again and commit again |
| Source Control lists two repositories | use **my-calculator**; the other one is the class folder |
| the notebook says it cannot log in to GitHub | push with **Sync Changes** in Source Control, or `git push` in a terminal in `my-calculator` |
| the Actions tab on GitHub is empty | not pushed yet, or the workflow is not in `.github/workflows/` |
| `T.actions()` says GitHub allows only 60 questions per hour | the whole room shares one address: look at the Actions tab instead |
| the job `deploy` is red | **Settings**, **Pages**, Source: **GitHub Actions** (step 7.14) |
| you want to start again | delete the folder `my-calculator` (and the repository on GitHub), then run step 7.1 again |

Back to the [list of lessons](../../README.md).
