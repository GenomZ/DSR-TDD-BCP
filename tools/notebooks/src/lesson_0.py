"""Lesson 0 · Get ready, as a notebook. Build: python tools/notebooks/nb.py. Check of step 0.1: tools/steps.py.

Parts A and B are text only: the code cells need Python, VS Code and the class environment first. Step 0.1 stays a
file (lessons/l00_setup/step_1/test_0_1.py), because the VS Code Testing panel sees tests in files only; the
notebook runs it with terminal(...) and checks it with check("0.1"), the same as python check.py 0.1.
In the solution notebook those two cells look at solutions/l00_setup/step_1, where the red test is already fixed.
"""

from nb import code, exercise, md, see

LESSON = "l00_setup"
NAME = "lesson_0"

SETUP = '''
import sys, pathlib
folder = pathlib.Path.cwd()
while not (folder / "check.py").exists() and folder != folder.parent:
    folder = folder.parent                    # go up to the class folder: the one with check.py
sys.path.insert(0, str(folder / "tools"))

from notebook_kit import check, terminal
terminal("python check.py setup")
'''

CELLS = [
    md("""
    # Lesson 0 · Get ready

    **About 25 minutes.** At the end you have Python, VS Code and pytest, the class environment, and you have run
    one green and one red test and turned the red one green.

    You can read this notebook before anything is installed: GitHub and VS Code both show it. The grey boxes are
    **code cells**. They need Python, so they work from part C on. Do the parts in order. Every part ends with what
    you should see. If you see something else, look at **If it goes wrong** at the end of the notebook, then ask.

    ## Part A · Install the tools and get the files

    Install what is missing, with the normal settings.

    | What | Where | Note |
    |---|---|---|
    | Python 3.12 or newer | [python.org/downloads](https://www.python.org/downloads/) | Windows: tick **Add python.exe to PATH** in the first window |
    | VS Code | [code.visualstudio.com](https://code.visualstudio.com/) | |
    | The class files | [github.com/GenomZ/DSR-TDD-BCP](https://github.com/GenomZ/DSR-TDD-BCP) | green button **Code**, then **Download ZIP**, then unpack it |
    | git (for lesson 7) | [git-scm.com](https://git-scm.com/) | can wait until lesson 7 |

    In VS Code: **File**, **Open Folder...**, choose the folder that contains `check.py` and `pytest.ini`. If VS Code
    asks whether you trust the authors, say yes. If it offers to install the recommended extensions (**Python** and
    **Jupyter**), say yes.

    Then open this notebook in VS Code: in the list on the left, `lessons`, `l00_setup`, `lesson_0.ipynb`.

    **You should see:** the folders `lessons`, `solutions` and `tools` in the list on the left, and this text in VS
    Code.

    ## Part B · Make the class environment and pick it as the kernel

    An **environment** is a folder with its own Python and its own packages, so the class cannot disturb your other
    projects. Ours is called `.venv`. A notebook runs its code cells in a **kernel**: the Python you pick for it.
    We make the environment and pick it, both from this notebook.

    1. Top right of this notebook, click **Select Kernel**.
    2. Choose **Python Environments...**, then **+ Create Python Environment**.
    3. Choose **Venv**.
    4. Choose Python **3.12** or newer.
    5. Tick **requirements.txt** and press **OK**. This installs pytest and every other package of the class.

    Wait one or two minutes. When it is done, the top right of the notebook shows **.venv**. It does not? Click
    **Select Kernel**, **Python Environments...**, and choose the line with **.venv**.

    One more click, for the terminal and the Testing panel: **Ctrl+Shift+P** (Mac: **Cmd+Shift+P**), type
    `Python: Select Interpreter`, press Enter, choose the line with **.venv**.

    <details><summary>The same in the terminal, if the clicks do not work</summary>

    Menu **Terminal**, **New Terminal**, then:

    | Windows | Mac, Linux |
    |---|---|
    | `python -m venv .venv` | `python3 -m venv .venv` |
    | `.venv\\Scripts\\python -m pip install -r requirements.txt` | `.venv/bin/python -m pip install -r requirements.txt` |

    Then pick the kernel as in step 1, choosing the line with **.venv**.
    </details>

    **You should see:** a new folder `.venv` in the list on the left, and **.venv** at the top right of this notebook.

    ## Part C · Check your computer

    Click into the next cell and press **Shift+Enter**. It finds the class folder and loads two helpers:

    | Helper | What it does |
    |---|---|
    | `terminal("...")` | runs a command in the class folder and prints what a terminal would print |
    | `check("0.1")` | checks a step: `[PASS]` or `[FAIL]` with a hint |

    Then it runs `python check.py setup`, which looks at your computer.
    """),
    code(SETUP),
    see("""
    Needed today
    ...
      [PASS] pytest 9.2.0
    ...
    """, when="both"),
    md("""
    **You should see:** only `[PASS]` under **Needed today**, and `Ready.` in the last line. A `[NOTE]` under
    **Needed later** can wait: git is for lesson 7, Node for lessons 10 to 12. A `[FAIL]` has a hint below it, and the
    table at the end of this notebook helps too.

    ## Part D · Install pytest

    **Why.** pytest is not part of Python: it is a **package**, a piece of software that somebody else wrote. **pip**
    is Python's installer for packages. It downloads them from [pypi.org](https://pypi.org/) and puts them into the
    Python that runs it.

    | Command | What it installs |
    |---|---|
    | `pip install pytest` | the newest pytest |
    | `pip install pytest==9.2.0` | exactly version 9.2.0 |
    | `pip install -r requirements.txt` | every package listed in the file `requirements.txt`, in the versions written there |

    | Where you type it | Write |
    |---|---|
    | in a notebook cell | `%pip install ...`: it installs into the Python of this notebook, the kernel |
    | in a terminal | `python -m pip install ...`: it installs into the Python the terminal uses (part B: `.venv`) |

    In part B, ticking **requirements.txt** already installed everything. Install pytest once more and see what pip
    says:
    """),
    code("""
    %pip install pytest==9.2.0
    """),
    see("""
    Requirement already satisfied: pytest==9.2.0 ...
    """, when="both"),
    md("""
    **Requirement already satisfied:** there is nothing to do. On a computer without pytest, pip would download it
    now.

    The class needs more packages than pytest. They are all in `requirements.txt` in the class folder, each with a
    fixed version (`==`), so that everybody has exactly the same:
    """),
    code("""
    print((folder / "requirements.txt").read_text())
    """),
    see("""
    ...
    pytest==9.2.0
    ...
    ipytest==0.14.2
    ...
    pre-commit==4.7.0
    ...
    """, when="both"),
    md("""
    Install them all. The file is two folders up, in the class folder. Again there should be nothing to do:
    """),
    code("""
    %pip install -r ../../requirements.txt
    """),
    see("""
    Requirement already satisfied: pytest==9.2.0 ...
    ...
    Requirement already satisfied: pre-commit==4.7.0 ...
    """, when="both"),
    md("""
    Which versions does this notebook's Python have now?
    """),
    code("""
    from importlib.metadata import version

    for package in ("pytest", "ipytest", "pre-commit"):
        print(package, version(package))
    """),
    see("""
    pytest 9.2.0
    ipytest 0.14.2
    pre-commit 4.7.0
    """, when="both"),
    md("""
    | Package | What it is for | Where |
    |---|---|---|
    | `pytest` | runs tests and tells you which are green and which are red | every lesson |
    | `ipytest` | runs pytest inside a notebook cell | lessons 1 and 2 |
    | `pre-commit` | a gate that checks your code before every `git commit` | lesson 7: you copy its configuration file into your repository and switch it on in [notebook 7a](../../lessons/l07_github_actions/7a_pre_commit.ipynb) |

    **In your own projects later:** make an environment, then `python -m pip install pytest` in its terminal. Write
    the versions into a `requirements.txt` so that your team gets the same.

    ## Part E · Find the Testing panel

    VS Code can show and run all tests of the class folder in one tree.

    1. Look at the column of icons on the far left of VS Code. Click the **flask** (a laboratory bottle).
    2. If it asks you to **Configure Python Tests**: choose **pytest**, then the folder **lessons**.
    3. Open the tree with the small arrows: `lessons`, `l00_setup`, `step_1`, `test_0_1.py`.

    **You should see:** two tests, `test_this_one_is_green` and `test_this_one_is_red`. The Testing panel sees tests
    in **files** only. The tests of lessons 1 and 2 live in notebooks instead: there a cell runs them.

    ## Step 0.1 · Run your first two tests

    1. In the Testing panel, move the mouse over `test_0_1.py` and click the **play triangle** next to it.
    2. Both tests run. A green tick means: **it did what the test expects**. A red cross means: **it did not**.

    The same from this notebook. In a terminal you would type `pytest lessons/l00_setup/step_1`:
    """),
    code("""
    terminal("pytest lessons/l00_setup/step_1")
    """),
    see("""
    lessons/l00_setup/step_1/test_0_1.py::test_this_one_is_green PASSED      [ 50%]
    lessons/l00_setup/step_1/test_0_1.py::test_this_one_is_red FAILED        [100%]
    ...
    >       assert 2 + 2 == 5     # YOUR CODE: correct the number on the right
    ...
    E       assert (2 + 2) == 5
    ...
    ========================= 1 failed, 1 passed in 0.25s =========================
    """, when="both"),
    md("""
    The line with `>` is the line that went wrong. The line with `E` says why: 2 + 2 is not 5.

    **Your turn.** Double-click `test_this_one_is_red` in the Testing panel: its file `test_0_1.py` opens.

    | In this line | change | to |
    |---|---|---|
    | `assert 2 + 2 == 5` | `5` | `4` |

    Save the file (**Ctrl+S**). Run both tests again in the Testing panel: two green ticks. And here:
    """),
    exercise("""
    terminal("pytest «lessons⇒solutions»/l00_setup/step_1")
    """),
    see("""
    ...l00_setup/step_1/test_0_1.py::test_this_one_is_green PASSED      [ 50%]
    ...l00_setup/step_1/test_0_1.py::test_this_one_is_red PASSED        [100%]
    ...
    ============================== 2 passed in 0.02s ==============================
    """),
    md("""
    **Check.** Run the next cell. The same check: **Ctrl+Shift+B** (Mac: **Cmd+Shift+B**) with `test_0_1.py` open, or
    `python check.py 0.1` in a terminal. Before your change it says:
    """),
    exercise("""
    check("0.1"«⇒, folder="solutions"»)
    """),
    see("""
    Step 0.1: One green and one red test
      [PASS] test_this_one_is_green is green
      [FAIL] test_this_one_is_red is red
             Hint: 2 + 2 is 4: change the number on the right
    """, when="student"),
    md("""
    After your change:
    """),
    see("""
    Step 0.1: One green and one red test
      [PASS] test_this_one_is_green is green
      [PASS] test_this_one_is_red is green
      All done. Go on to the next step.
    """),
    md("""
    ## How every lesson works

    Every step is the same: a short why, a table with what to type, blanks to fill, **You should see**, and a check.
    Every `____` (four underscores) is a **blank**. Replace it with what the `# YOUR CODE:` comment and the table say.

    | | Notebook lessons (`.ipynb`) | File lessons (`.py`, guide in `README.md`) |
    |---|---|---|
    | the guide | in the notebook | the `README.md` of the lesson |
    | fill a blank | in a cell, then **Shift+Enter** | in the file of the step, then save (**Ctrl+S**) |
    | run the tests | **Shift+Enter** on the cell that starts with `%%ipytest` | Testing panel, play triangle |
    | check the step | run the cell `check("1.3")` | **Ctrl+Shift+B**, or `python check.py 1.3` |
    | a fresh copy of step 1.3 | save the notebook, then `python check.py --reset 1.3` | `python check.py --reset 1.3` |

    * Every step has its own files or cells. A mistake in one step never breaks another one.
    * `--reset` keeps your version with `.bak` at the end of its name.
    * Stuck for 10 minutes? The answers are in `solutions`, in folders with the same names.
    * Red is not bad. Red is information.

    ## If it goes wrong

    | You see | Do this |
    |---|---|
    | `python` is not found | Windows: install Python again and tick **Add python.exe to PATH**. Mac: type `python3` |
    | **Select Kernel** shows no `.venv` | do part B, step 2: **+ Create Python Environment**. Or **Ctrl+Shift+P**, `Notebook: Select Notebook Kernel` |
    | VS Code wants to install `ipykernel` | the notebook does not use the class environment: part B, pick **.venv** |
    | `ModuleNotFoundError` in a cell, or `[FAIL] ... is not installed` | the same: pick **.venv**, then run the cells again from the top |
    | `[FAIL] this is the Python of the class environment` | the same; in a terminal: `Python: Select Interpreter` (part B), then a **new** terminal |
    | `pytest` is not found in a terminal | part B: select the `.venv` interpreter, then open a **new** terminal. Or type `python -m pytest` |
    | pip stops with `No matching distribution found for matplotlib==...` (or sphinx, pre-commit, flake8) | the `.venv` was made with a Python older than 3.12. Delete the folder `.venv`, do part B again and choose Python **3.12** or newer in step 4. Not in the list? Install it first (part A). In a terminal: `py -3.12 -m venv .venv` (Mac, Linux: `python3.12 -m venv .venv`) |
    | Scripts are disabled (red text, Windows terminal) | use a **Command Prompt** terminal: the arrow next to **+** in the terminal window |
    | `%pip` stops with a network error | no internet, or a company proxy: ask for the proxy settings, or try at home |
    | The Testing panel is empty | click its refresh arrow. Still empty: **Ctrl+Shift+P**, `Python: Configure Tests`, **pytest**, **lessons** |
    | Ctrl+Shift+B does nothing useful | open a file of the step first, then press it |
    | `check("1.3")` says a cell has not run yet | run the cells of the step with **Shift+Enter** first; after a restart of the kernel, from the top |

    Next: [Lesson 1 · Testing](../../lessons/l01_testing/lesson_1.ipynb)
    """),
]
