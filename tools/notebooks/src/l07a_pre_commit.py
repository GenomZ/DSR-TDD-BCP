"""Lesson 7a: pre-commit with the standard hooks, black and flake8. Students make mistakes on purpose and commit."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _l07 import LESSON, commit, for_me, setup  # noqa: E402, F401 (the builder reads LESSON)
from nb import code, exercise, md, see  # noqa: E402

NAME = "7a_pre_commit"


CELLS = [
    md("""
    # Lesson 7a · pre-commit: a gate in front of every commit

    **About 45 minutes.** You get your own git repository with the calculator of the reference repository
    `actions_tdd`. You install **pre-commit**: a gate that checks your code every time you commit. Then you make
    mistakes **on purpose**, commit them, and watch the gate stop you.

    ```
    you edit a file  ->  git add  ->  git commit  ->  pre-commit runs 8 checks  ->  all Passed: the commit is saved
                                                                  |
                                                                  +-> a check Failed: no commit. You fix, add, commit again.
    ```

    | Step | You do | The gate uses |
    |---|---|---|
    | 7.1 | make your own repository, first commit | |
    | 7.2 | install the gate, run it on every file | pre-commit |
    | 7.3 | an import nobody uses, a typo in a name | flake8 |
    | 7.4 | ugly code that works | black |
    | 7.5 | spaces you cannot see | trailing-whitespace, end-of-file-fixer |
    | 7.6 | a `breakpoint()`, a private key, a big data file | debug-statements, detect-private-key, check-added-large-files |
    | 7.7 | a broken GitHub workflow file | check-yaml |
    | 7.8 | sneak past the gate | `--no-verify` |

    **How to use this notebook**

    * Pick the kernel **.venv** (top right of the notebook), then run the cells from top to bottom with
      **Shift+Enter**.
    * Every `____` (four underscores) is a **blank**: replace it with what the table above the cell says.
    * Some steps say **in the editor**: open the file from the Explorer on the left (in the folder
      `my-calculator`) and change it there. Drag its tab to the right half of the window: notebook left, file right.
    * `run("...")` runs a command in your repository and prints what a terminal would print. You can type the same
      commands in a terminal: **Terminal**, **New Terminal**, then `cd my-calculator` first.
    * Each step ends with a **check** (`[PASS]` or `[FAIL]` with a hint) and a **catch-up** cell: if the step is not
      finished, the course finishes it, so you never get stuck. Come back later and try again.
    * The answers: `solutions/l07_github_actions/7a_pre_commit_solution.ipynb`.
    """),

    md("""
    ## 0 · Setup

    Run this cell first. It finds the class folder, loads the helpers `T` and `run`, and checks that git and
    pre-commit are there.
    """),
    setup("7a"),
    see("""
    ...
    [PASS] pre-commit 4.7.0
    ...
    Ready.
    """, when="both"),
    md("""
    `[FAIL]` at git: install it from [git-scm.com](https://git-scm.com/), restart VS Code. `[FAIL]` at
    pre-commit: the kernel is not **.venv**, or the packages are missing (lesson 0, part B).
    """),

    # ------------------------------------------------------------------------------------------ 7.1
    md("""
    ## Step 7.1 · Your own repository

    **Why.** pre-commit and GitHub work on a **git repository**: a folder whose history git keeps. You get your
    own one, `my-calculator`, with the calculator and its tests from the reference repository `actions_tdd`.

    Run this cell. It makes the folder `my-calculator` in the class folder and turns it into a repository
    (`git init`).
    """),
    code("""
    T.new_repository()
    """),
    see("""
    copied calculator.py to my-calculator/calculator.py
    copied test_calculator.py to my-calculator/test_calculator.py
    copied gitignore to my-calculator/.gitignore
    copied gitattributes to my-calculator/.gitattributes
    $ git init -b main
    Initialized empty Git repository in ...
    """),
    md("""
    | File | From |
    |---|---|
    | `calculator.py`, `test_calculator.py` | the reference repository, exactly as they are there |
    | `.gitignore` | the reference repository: the files git must never take, such as `__pycache__` |
    | `.gitattributes` | the class: every file is stored with Linux line breaks, on Windows and Mac too. GitHub runs Linux |

    Four git commands are all you need today:

    | Command | What it does |
    |---|---|
    | `git status` | shows what changed since the last commit |
    | `git add calculator.py` | puts the changes of a file into the box for the next commit (`git add .` puts in everything) |
    | `git commit -m "a message"` | saves what is in the box as a commit, with a message |
    | `git log --oneline` | the list of commits, newest first |

    git writes your name and e-mail into every commit. Does it know them?
    """),
    code("""
    T.who_am_i()
    """),
    md("""
    **Only if it said `[FAIL]`:** fill the two blanks and run the cell. Use the e-mail address of your GitHub
    account. It is saved for every repository on this computer (`git config --global`).
    """),
    exercise("""
    T.i_am(name="«____⇒Your Name»", email="«____⇒you@example.com»")   # YOUR CODE: your name, your e-mail
    """),
    md("""
    **Your turn.** The first commit. Two blanks.

    | Blank | Type |
    |---|---|
    | first | `add` |
    | second | `commit` |
    """),
    exercise("""
    run("git status")
    run("git «add» .")                                    # YOUR CODE: add
    run('git «commit» -m "First version from actions_tdd"')  # YOUR CODE: commit
    """),
    see("""
    $ git status
    On branch main
    ...
    Untracked files:
    ...
    $ git add .
    $ git commit -m "First version from actions_tdd"
    [main (root-commit) abc1234] First version from actions_tdd
     4 files changed, ...
    """),
    md("""
    `Untracked files` are files git does not keep yet. After `git add .` and `git commit`, they are in your first
    commit. The 7 letters and digits (`abc1234` above, yours differ) are the name of the commit.
    """),
    code("""
    T.check("7.1")
    """),
    see("""
    Step 7.1: Your own repository
      [PASS] my-calculator is a git repository
      [PASS] git knows your name and e-mail
      [PASS] there is a first commit
      [PASS] calculator.py and test_calculator.py are in it
      [PASS] the branch is called main
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.1")
    """),

    # ------------------------------------------------------------------------------------------ 7.2
    md("""
    ## Step 7.2 · Install the gate

    **Why.** pre-commit runs small checks, called **hooks**, every time you type `git commit`. If one fails, there
    is no commit. Which hooks run is written in a file `.pre-commit-config.yaml` in the top folder of your
    repository. The name starts with a dot: under any other name, pre-commit does not find the file.

    The class has one ready for you, in `lessons/l07_github_actions/starter/pre-commit-config.yaml`. This cell
    copies it into your repository under the right name and shows it:
    """),
    code("""
    T.copy("pre-commit-config.yaml", ".pre-commit-config.yaml")
    T.show(".pre-commit-config.yaml")
    """),
    see("""
    copied pre-commit-config.yaml to my-calculator/.pre-commit-config.yaml
    --- my-calculator/.pre-commit-config.yaml
      1 | # pre-commit runs these checks (hooks) before every commit. A commit with a problem is stopped.
      2 | # https://pre-commit.com  -  the list of standard hooks: https://pre-commit.com/hooks.html
      3 | repos:
      4 |   # standard hooks for every kind of file
      5 |   - repo: https://github.com/pre-commit/pre-commit-hooks
      6 |     rev: v6.0.0
      7 |     hooks:
      8 |       - id: trailing-whitespace       # spaces at the end of a line (fixes them)
      9 |       - id: end-of-file-fixer         # the file must end with one line break (fixes it)
     10 |       - id: check-yaml                # .yml and .yaml files must be readable, such as GitHub workflows
     11 |       - id: check-added-large-files   # no file bigger than 500 KB
     12 |       - id: debug-statements          # no breakpoint() or pdb left in Python code
     13 |       - id: detect-private-key        # no private keys
     14 |
     15 |   # black formats Python code (fixes it)
     16 |   - repo: https://github.com/psf/black-pre-commit-mirror
     17 |     rev: 26.10.1
     18 |     hooks:
     19 |       - id: black
     20 |
     21 |   # flake8 finds errors and untidy code in Python files
     22 |   - repo: https://github.com/pycqa/flake8
     23 |     rev: 7.5.0
     24 |     hooks:
     25 |       - id: flake8
     26 |         # black makes lines up to 88 characters long, so flake8 must allow 88 too
     27 |         args: ["--max-line-length=88", "--extend-ignore=E203,E701"]
    """),
    md("""
    | Hook | Stops a commit when | Fixes it itself |
    |---|---|---|
    | `trailing-whitespace` | a line ends with spaces | yes |
    | `end-of-file-fixer` | a file does not end with exactly one line break | yes |
    | `check-yaml` | a `.yml` file cannot be read, for example a GitHub workflow | no |
    | `check-added-large-files` | a file is bigger than 500 KB | no |
    | `debug-statements` | a `breakpoint()` or `pdb` is left in Python code | no |
    | `detect-private-key` | a file contains a private key | no |
    | `black` | Python code is not formatted the black way | yes |
    | `flake8` | Python code has an error or is untidy | no |

    The first six come from the standard collection `pre-commit-hooks`. `rev:` fixes the version, so everybody,
    and later GitHub, runs exactly the same checks.

    **Your turn.** The file alone does nothing yet: git must call pre-commit before every commit. One blank.

    | Blank | Type |
    |---|---|
    | the command that builds the gate into your repository | `install` |
    """),
    exercise("""
    run("pre-commit «install»")                 # YOUR CODE: install
    """),
    see("""
    $ pre-commit install
    pre-commit installed at .git/hooks/pre-commit
    """),
    md("""
    `.git/hooks/pre-commit` is a small script. git starts it before every commit.

    Now let the gate look at **every** file of the repository, not only the ones you commit. The first time takes one
    or two minutes: pre-commit downloads black and flake8, once.
    """),
    code("""
    run("pre-commit run --all-files")
    """),
    see("""
    $ pre-commit run --all-files
    ...
    trim trailing whitespace.................................................Failed
    - hook id: trailing-whitespace
    - exit code: 1
    - files were modified by this hook
    ...
    Fixing calculator.py
    ...
    fix end of files.........................................................Failed
    ...
    Fixing test_calculator.py
    ...
    black....................................................................Failed
    - hook id: black
    - files were modified by this hook
    ...
    reformatted test_calculator.py
    ...
    flake8...................................................................Passed
    """),
    md("""
    The code from the reference repository was not clean: spaces at the ends of lines, no line break at the end of
    `test_calculator.py`, formatting black does not like. `Failed` with **files were modified by this hook** means:
    the hook found something **and fixed it** in your files. Run it again: now everything passes.
    """),
    code("""
    run("pre-commit run --all-files")
    """),
    see("""
    $ pre-commit run --all-files
    trim trailing whitespace.................................................Passed
    fix end of files.........................................................Passed
    check yaml...........................................(no files to check)Skipped
    check for added large files..............................................Passed
    debug statements (python)................................................Passed
    detect private key.......................................................Passed
    black....................................................................Passed
    flake8...................................................................Passed
    """),
    md("""
    `Skipped` means there is no file for that hook yet (no `.yml` file so far). Commit the gate and the cleaned files.
    This time pre-commit runs by itself, because you typed `git commit`:
    """),
    code(commit("Add the pre-commit gate", add=".")),
    see("""
    $ git commit -m "Add the pre-commit gate"
    ...
    black....................................................................Passed
    flake8...................................................................Passed
    [main abc1234] Add the pre-commit gate
    """),
    code("""
    T.check("7.2")
    """),
    see("""
    Step 7.2: Install the gate
      [PASS] pre-commit is installed in your repository (.git/hooks/pre-commit)
      [PASS] .pre-commit-config.yaml is committed, with black and flake8
      [PASS] the files from the reference repository are tidy now (black is happy)
      [PASS] everything is committed
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.2")
    """),

    # ------------------------------------------------------------------------------------------ 7.3
    md("""
    ## Step 7.3 · flake8 finds a bug

    **Why.** flake8 reads your code without running it. It finds untidy code, and also real bugs, such as a name
    that does not exist. It finds them before any test runs.

    The calculator gets a new method, `average`. Run this cell: it adds the method at the end of `calculator.py`.
    """),
    code("""
    T.add_average()
    T.show("calculator.py", 28)
    """),
    md("""
    **Your turn, in the editor.** Make two mistakes **on purpose**. Open `my-calculator/calculator.py`:

    | Where | Do |
    |---|---|
    | line 1, `# calculator.py` | click at the end of the line, press **Enter**, type `import math` (a module nobody uses here) |
    | the last line, in `average` | change `(a + b)` into `(a + c)` (a typo: `c` does not exist) |

    Save (**Ctrl+S**). The file now starts with `# calculator.py`, `import math`, two empty lines, `class Calculator:`.
    """),
    for_me("plant", "7.3"),
    md("Commit your mistakes:"),
    code(commit("Add average")),
    see("""
    $ git add calculator.py
    $ git commit -m "Add average"
    ...
    flake8...................................................................Failed
    - hook id: flake8
    - exit code: 1
    ...
    calculator.py:2:1: F401 'math' imported but unused
    calculator.py:32:21: F821 undefined name 'c'
    ...
    (exit code 1: the command reports a problem)
    """),
    md("""
    The gate is closed: there is no commit. Read what flake8 says:

    | `calculator.py` | `32` | `21` | `F821` | `undefined name 'c'` |
    |---|---|---|---|---|
    | the file | the line | the column | the code of the problem | what is wrong |

    `F` codes are errors (`F821`: the code would crash when `average` runs). `E` and `W` codes are style.
    Every code is explained at [flake8.pycqa.org](https://flake8.pycqa.org/en/latest/user/error-codes.html).

    **Your turn, in the editor.** Fix both: delete the line `import math`, change `c` back into `b`. Save.
    """),
    for_me("fix", "7.3"),
    md("Commit again. The same two commands:"),
    code(commit("Add average")),
    see("""
    $ git commit -m "Add average"
    ...
    flake8...................................................................Passed
    [main abc1234] Add average
     1 file changed, 4 insertions(+)
    """),
    code("""
    T.check("7.3")
    """),
    see("""
    Step 7.3: flake8 finds a bug
      [PASS] pre-commit stopped a commit: flake8 found the mistakes
      [PASS] average is committed and works: average(2, 4) is 3
      [PASS] flake8 finds nothing in the committed calculator.py
      [PASS] everything is committed
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.3")
    """),

    # ------------------------------------------------------------------------------------------ 7.4
    md("""
    ## Step 7.4 · black tidies up

    **Why.** black formats Python code the same way for everybody: spaces, line breaks, quotes. Nobody argues about
    style in a review any more. black **fixes the file itself**, but it still stops the commit, so that you see
    what it changed.

    **Your turn, in the editor.** Write a new method, ugly on purpose. In `calculator.py`, go to the very end
    (**Ctrl+End**) and type this one line, with 4 spaces at the start:

    ```python
        def modulo( self,a,b ): return a%b
    ```

    It works (`modulo(7, 3)` is 1), but it looks wrong. Press **Enter** at the end of the line, then save.
    (Forgot the Enter? Then `fix end of files` says `Failed` too, and adds the line break for you.)
    """),
    for_me("plant", "7.4"),
    code(commit("Add modulo")),
    see("""
    $ git commit -m "Add modulo"
    ...
    black....................................................................Failed
    - hook id: black
    - files were modified by this hook
    ...
    reformatted calculator.py
    ...
    flake8...................................................................Passed
    (exit code 1: the command reports a problem)
    """),
    md("""
    black has rewritten `calculator.py` already: look at the file in the editor. `git diff` shows the change it
    made (red `-`: before, green `+`: after):
    """),
    code("""
    run("git diff")
    """),
    see("""
    $ git diff
    ...
    -    def modulo( self,a,b ): return a%b
    +
    +    def modulo(self, a, b):
    +        return a % b
    """),
    md("""
    **Your turn.** The fixed file is not in the box yet. Put it in, then commit again. One blank.

    | Blank | Type |
    |---|---|
    | the git command that puts a file into the box | `add` |
    """),
    exercise("""
    run("git «add» calculator.py")              # YOUR CODE: add
    run('git commit -m "Add modulo"')
    """),
    see("""
    ...
    black....................................................................Passed
    flake8...................................................................Passed
    [main abc1234] Add modulo
    """),
    md("""
    **Remember:** a hook that fixes files stops the commit. Look at the change, `git add` again, commit again.
    """),
    code("""
    T.check("7.4")
    """),
    see("""
    Step 7.4: black tidies up
      [PASS] pre-commit stopped a commit: black reformatted your code
      [PASS] modulo is committed and works: modulo(7, 3) is 1
      [PASS] the committed calculator.py is formatted the black way
      [PASS] everything is committed
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.4")
    """),

    # ------------------------------------------------------------------------------------------ 7.5
    md("""
    ## Step 7.5 · Invisible mistakes

    **Why.** Spaces at the end of a line and a missing line break at the end of a file cannot be seen in the editor.
    But they show up in every comparison of two versions and make reviews noisy. Two hooks remove them.

    This cell adds the method `square`, with three spaces after its first line and no line break at the end of
    the file. The second cell makes the invisible visible: `·` is a space.
    """),
    code("""
    T.add_square()
    T.show_invisible("calculator.py", last=4)
    """),
    see("""
    added square to my-calculator/calculator.py, with two invisible mistakes
    ...
     36 |     def square(self, a):···
     37 |         \"\"\"Return a times a.\"\"\"
     38 |         return a * a
        [the file has no line break at the end]
    """),
    code(commit("Add square")),
    see("""
    $ git commit -m "Add square"
    trim trailing whitespace.................................................Failed
    - hook id: trailing-whitespace
    ...
    fix end of files.........................................................Failed
    - hook id: end-of-file-fixer
    ...
    (exit code 1: the command reports a problem)
    """),
    md("""
    **Your turn.** Both hooks have fixed the file. Add it again and commit. One blank: the same as in step 7.4.
    """),
    exercise("""
    run("git «add» calculator.py")              # YOUR CODE: add
    run('git commit -m "Add square"')
    T.show_invisible("calculator.py", last=2)
    """),
    see("""
    ...
    [main abc1234] Add square
    ...
     38 |         return a * a
    """),
    code("""
    T.check("7.5")
    """),
    see("""
    Step 7.5: Invisible mistakes
      [PASS] pre-commit stopped a commit: both fixers repaired calculator.py
      [PASS] square is committed and works: square(5) is 25
      [PASS] no spaces at the end of a line, one line break at the end
      [PASS] everything is committed
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.5")
    """),

    # ------------------------------------------------------------------------------------------ 7.6
    md("""
    ## Step 7.6 · Three things that never go into git

    **Why.** Three accidents that happen in real projects:

    | Accident | What happens |
    |---|---|
    | a forgotten `breakpoint()` | the program stops and waits, on the server, for nobody |
    | a private key in a public repository | robots search GitHub for keys; count on it being stolen within minutes |
    | a big data file | it stays in the history for ever, and every clone gets slower |

    **Your turn, in the editor.** In `calculator.py`, in `divide`: click right before `if b == 0:`, type
    `breakpoint()` and press **Enter**. The method now starts like this:

    ```python
            breakpoint()
            if b == 0:
    ```

    Save. Then run the next cells: they make a private key (a fake one) and a big data file, like the ones that land
    in repositories by accident, and commit everything.
    """),
    for_me("plant", "7.6"),
    code("""
    T.add_secret_and_big_file()
    """),
    code(commit("Debug the division", add="-A")),
    see("""
    $ git commit -m "Debug the division"
    ...
    check for added large files..............................................Failed
    - hook id: check-added-large-files
    - exit code: 1
    ...
    data/readings.csv (...
    ...
    debug statements (python)................................................Failed
    - hook id: debug-statements
    - exit code: 1
    ...
    calculator.py:25:8: breakpoint called
    ...
    detect private key.......................................................Failed
    - hook id: detect-private-key
    - exit code: 1
    ...
    Private key found: id_rsa
    ...
    (exit code 1: the command reports a problem)
    """),
    md("""
    Three hooks, three findings, in one go. None of them can fix it for you: you decide.

    **Your turn, in the editor.**

    | File | Do |
    |---|---|
    | `calculator.py` | delete the line `breakpoint()` |
    | `.gitignore` | go to the very end (**Ctrl+End**) and add two lines: `id_rsa` and `data/` |

    Save both. `.gitignore` lists what git must never take: the key and the data stay on your computer, but they
    stay out of the repository for good.
    """),
    for_me("fix", "7.6"),
    md("""
    The key and the data file are still in the box from the first try. `git reset` empties the box (your files stay
    as they are). Then put everything in again: `.gitignore` now keeps the two out.
    """),
    code("""
    run("git reset")
    run("git add -A")
    run("git status")
    run('git commit -m "Keep secrets and data out of git"')
    """),
    see("""
    ...
    $ git status
    On branch main
    Changes to be committed:
    ...
    modified: .gitignore
    ...
    [main abc1234] Keep secrets and data out of git
     1 file changed, 2 insertions(+)
    """),
    code("""
    T.check("7.6")
    """),
    see("""
    Step 7.6: Three things that never go into git
      [PASS] pre-commit stopped a commit: big file, breakpoint and private key
      [PASS] the key and the data file are not in any commit
      [PASS] .gitignore keeps id_rsa and data/ out for good
      [PASS] no breakpoint() is left
      [PASS] everything is committed
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.6")
    """),

    # ------------------------------------------------------------------------------------------ 7.7
    md("""
    ## Step 7.7 · A broken workflow file

    **Why.** In notebook 7b, GitHub runs your tests on its own computers. What to run is written in a **workflow**,
    a YAML file in the folder `.github/workflows`. In YAML the spaces at the start of a line are the structure: one
    space too many, and GitHub cannot read the file. GitHub tells you only after you pushed. `check-yaml` tells you
    before the commit.

    This is the test job of the reference repository `actions_tdd` (with newer versions). Copy it into your
    repository:
    """),
    code("""
    T.copy("tests.yml", ".github/workflows/tests.yml")
    T.show(".github/workflows/tests.yml")
    """),
    see("""
    copied tests.yml to my-calculator/.github/workflows/tests.yml
    --- my-calculator/.github/workflows/tests.yml
    ...
      9 |   tests:
     10 |     runs-on: ubuntu-latest
     11 |     steps:
    ...
    """),
    md("""
    You read it in detail in notebook 7b. For now: `runs-on:` and `steps:` belong to the job `tests`, so both
    start with exactly 4 spaces.

    **Your turn, in the editor.** Open `my-calculator/.github/workflows/tests.yml`. In line 11, put **one more
    space** before `steps:` (5 instead of 4). Save.
    """),
    for_me("plant", "7.7"),
    code(commit("Add the test workflow", add=".github")),
    see("""
    $ git commit -m "Add the test workflow"
    ...
    check yaml...............................................................Failed
    - hook id: check-yaml
    - exit code: 1
    ...
    mapping values are not allowed here
      in ".github/workflows/tests.yml", line 11, column 11
    ...
    (exit code 1: the command reports a problem)
    """),
    md("""
    YAML error messages are hard to read. Look at the **line number**: 11. That is where YAML got confused.

    **Your turn, in the editor.** Delete the extra space in line 11 (4 spaces before `steps:`, like `runs-on:`).
    Save. Then commit again.
    """),
    for_me("fix", "7.7"),
    code(commit("Add the test workflow", add=".github")),
    see("""
    ...
    check yaml...............................................................Passed
    ...
    [main abc1234] Add the test workflow
    """),
    code("""
    T.check("7.7")
    """),
    see("""
    Step 7.7: A broken workflow file
      [PASS] pre-commit stopped a commit: check-yaml found the broken line
      [PASS] the workflow .github/workflows/tests.yml is committed
      [PASS] GitHub can read it: one job tests, with its steps
      [PASS] everything is committed
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.7")
    """),

    # ------------------------------------------------------------------------------------------ 7.8
    md("""
    ## Step 7.8 · Past the gate with --no-verify

    **Why.** `git commit --no-verify` skips every hook. It exists for emergencies. But then nothing stops a mistake,
    and a teammate who never typed `pre-commit install` has no gate at all. That is why GitHub runs the same checks
    again (notebook 7b). Here you smuggle a mistake in, so that GitHub has something to find.

    This cell adds a test for `average` to `test_calculator.py`:
    """),
    code("""
    T.add_test_average()
    """),
    md("""
    **Your turn, in the editor.** You were trying something and forgot to clean up. In `test_calculator.py`, add a
    new line **below** `import unittest`:

    ```python
    import os
    ```

    Save. flake8 would stop this commit (an import nobody uses). Skip the gate. One blank.

    | Blank | Type |
    |---|---|
    | the option that skips the hooks: `--no-____` | `verify` |
    """),
    for_me("plant", "7.8"),
    exercise("""
    run("git add test_calculator.py")
    run('git commit --no-«verify» -m "Add a test for average"')   # YOUR CODE: verify
    """),
    see("""
    $ git add test_calculator.py
    $ git commit --no-verify -m "Add a test for average"
    [main abc1234] Add a test for average
     1 file changed, 6 insertions(+)
    """),
    md("""
    No hook ran: the mistake is in your history. The gate did not see it, but it is still there. Ask pre-commit to
    look at every file:
    """),
    code("""
    run("pre-commit run --all-files")
    """),
    see("""
    ...
    flake8...................................................................Failed
    - hook id: flake8
    - exit code: 1
    ...
    test_calculator.py:4:1: F401 'os' imported but unused
    """),
    md("""
    **Leave it there.** In notebook 7b you put your repository on GitHub, and GitHub will find this mistake.
    """),
    code("""
    T.check("7.8")
    """),
    see("""
    Step 7.8: Past the gate with --no-verify
      [PASS] a commit went past the gate with --no-verify
      [PASS] test_average is committed
      [PASS] the smuggled mistake went into a commit: flake8 would say F401 'os' imported but unused
      [PASS] everything is committed
      All done. Go on to the next step.
    """),
    code("""
    T.catch_up("7.8")
    """),

    # ------------------------------------------------------------------------------------------ end
    md("""
    ## What you can do now

    Your history, newest first:
    """),
    code("""
    run("git log --oneline")
    """),
    see("""
    $ git log --oneline
    abc1234 Add a test for average
    abc1234 Add the test workflow
    abc1234 Keep secrets and data out of git
    abc1234 Add square
    abc1234 Add modulo
    abc1234 Add average
    abc1234 Add the pre-commit gate
    abc1234 First version from actions_tdd
    """),
    md("""
    | Command | When |
    |---|---|
    | `pre-commit install` | once in every repository (and after every fresh `git clone`) |
    | `pre-commit run --all-files` | after you add or change a hook, or to check everything |
    | `git commit` | the hooks run by themselves; `Failed`: read, fix, `git add`, commit again |
    | `git commit --no-verify` | only in an emergency; GitHub will check anyway |
    | `pre-commit autoupdate` | now and then: newer versions of the hooks in `.pre-commit-config.yaml` |

    **In your own projects.** Five minutes, in a terminal in the top folder of the repository:

    1. `python -m pip install pre-commit` (once per environment; in this class, `requirements.txt` did it)
    2. copy `lessons/l07_github_actions/starter/pre-commit-config.yaml` of the class (or the one in
       `my-calculator`) into the top folder of the repository, and name it `.pre-commit-config.yaml`
    3. `pre-commit install`: git now calls the gate before every commit
    4. `pre-commit run --all-files`: the fixers tidy up; fix by hand what they cannot
    5. `git add .`, then `git commit -m "Add the pre-commit gate"`

    Every commit after that is checked. More hooks to choose from:
    [pre-commit.com/hooks.html](https://pre-commit.com/hooks.html). Add one to the file, then
    `pre-commit run --all-files` again.

    Next: [notebook 7b · GitHub Actions](7b_github_actions.ipynb).
    """),
]
