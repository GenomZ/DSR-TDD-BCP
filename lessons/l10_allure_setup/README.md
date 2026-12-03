# Lesson 10 · Allure: install it, make your first report

**About 30 minutes.** Your tests say green or red in a terminal. **Allure** turns the same results into a report
that anybody can read in a browser: tests with titles, grouped by feature, with steps, pictures, and a **history**
of earlier runs. Here you install it and make your first report. Lessons 11 and 12 fill it with life.

You need lesson 0 (the class folder, the `.venv`, VS Code). Do parts B and C **before the class day** if you can:
they download about 60 MB.

## Part A · What Allure is

Two programs work together:

```
pytest --alluredir=allure-results      ->   allure-results/       ->   allure generate     ->   allure-report/index.html
(the plugin allure-pytest, in Python)       one JSON file per test     (Allure itself)           the report
```

| | Allure 3 (this class) | Allure 2 (older, still common) |
|---|---|---|
| runs on | **Node.js** 22.18 or newer | **Java** 8 or newer |
| install | `npm install` in the class folder | Homebrew, Scoop, or a zip (part F) |
| the report | one `index.html` that opens without a server | a folder that needs `allure open` (a small web server) |
| history | one setting, `historyPath` | copy a folder by hand before every report |

`allure-pytest`, the Python half, is already in your `.venv` (lesson 0 installed `requirements.txt`). You install
the other half: Node (part B), then Allure 3 (part C).

## Part B · Install Node.js

Allure 3 needs **Node 22.18 or newer**. First see if you already have it. In the VS Code terminal
(**Terminal**, **New Terminal**):

```bash
node --version
```

`v22.18.0` or higher (`v24...`, `v26...`): skip to part C. `command not found`, or a lower number: install the
**LTS** version (LTS means long-term support; today that is Node 26).

| System | How |
|---|---|
| **Windows** | `winget install OpenJS.NodeJS.LTS` in a terminal, or the Windows installer (`.msi`) from [nodejs.org](https://nodejs.org/en/download): click through with the defaults |
| **macOS** | the macOS installer (`.pkg`) from [nodejs.org](https://nodejs.org/en/download), or with Homebrew: `brew install node` |
| **Linux** | with **nvm**, see below. Not `sudo apt install nodejs`: Ubuntu 24.04 gives Node 18, too old for Allure 3 |

**Linux with nvm** (the Node Version Manager; it installs Node in your home folder, no `sudo`):

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.41.0/install.sh | bash
# close the terminal, open a new one
nvm install --lts
```

Other ways for every system are on [nodejs.org/en/download](https://nodejs.org/en/download): pick your system and
it shows the commands.

**Then close VS Code completely and open it again.** A terminal only sees programs that were installed before it
started. Check:

```bash
node --version
npm --version
```

**You should see** two version numbers, the first one `v22.18.0` or higher. (npm comes with Node: it installs
JavaScript packages, as pip installs Python packages.)

## Part C · Install Allure 3 in the class folder

The class folder has a `package.json`: it is to Node what `requirements.txt` is to Python, and it names Allure
3.33.0. In the VS Code terminal, in the class folder:

```bash
npm install
```

It downloads Allure into the folder `node_modules` (about 50 MB; git ignores it). Check:

```bash
npx allure --version
```

**You should see:**

```text
3.33.0
```

`npx allure` means: run the Allure of this folder. And the class check sees it too:

```bash
python check.py setup
```

**You should see**, under **Needed later**:

```text
  [PASS] Node ... (lessons 10 to 12, needed: 22.18 or newer)
  [PASS] Allure 3.33.0 (lessons 10 to 12, the class uses 3.33.0)
```

<details><summary>Allure on every project, not only in the class folder (optional)</summary>

`npm install --global allure@3.33.0` installs it for the whole computer. Then `allure --version` works in any
folder, without `npx`. Careful: Homebrew's and Scoop's `allure` is **Allure 2** (part F), a different program.
`allure --version` says which one you have.
</details>

## Step 10.1 · Your first report

**Why.** Two commands, always the same: pytest writes the results, Allure makes the report.

Open `lessons/l10_allure_setup/step_1/test_10_1.py`. Four tests of the calculator: two have Allure decorators
(`@allure.title`, `@allure.feature`), two have none. The calculator has a bug, on purpose, so one test is red.

In the terminal, in the class folder:

```bash
pytest lessons/l10_allure_setup/step_1 --alluredir=allure-results --clean-alluredir
```

| Part | Means |
|---|---|
| `--alluredir=allure-results` | write the results for Allure into the folder `allure-results` |
| `--clean-alluredir` | empty that folder first, so it holds this run only (lesson 12 shows why it matters) |

**You should see** the usual pytest output, ending with:

```text
FAILED lessons/l10_allure_setup/step_1/test_10_1.py::test_multiply - assert ...
========================= 1 failed, 3 passed in 0.25s =========================
```

and a new folder `allure-results` in the Explorer, with one `...-result.json` per test. Now the report:

```bash
npx allure generate allure-results --clean
```

It prints nothing when all is well. It reads the settings from `allurerc.mjs` in the class folder and writes
`allure-report/index.html`. Open that file in your browser:

| System | Command |
|---|---|
| Windows | `start allure-report\index.html` |
| macOS | `open allure-report/index.html` |
| Linux | `xdg-open allure-report/index.html` |
| any | in the VS Code Explorer: right-click `allure-report/index.html`, **Reveal in File Explorer** (Finder), double-click |

**You should see** the report: **Report failed**, one unsuccessful test, and the list of tests. The two tests with
decorators sit in groups, **Adding** and **Dividing**, with their titles (**2 and 3 is 5**). The two without
decorators are just `test_subtract` and `test_multiply`. Click `test_multiply`: the `AssertionError`, as in the
terminal.

**Check:** `python check.py 10.1`

```text
Step 10.1: Your first Allure report
  [PASS] the results of step 10.1 are there
  [PASS] the report is made from these results
  [PASS] the decorator @allure.title shows: "2 and 3 is 5"
  [PASS] test_multiply is red in the report: the planted bug
  All done. Go on to the next step.
```

## Step 10.2 · Run it again: the history works

**Why.** Allure's history is where most people get stuck. Make sure it works on your computer now, before it
matters.

Run **both commands of step 10.1 again**: first pytest, then `npx allure generate allure-results --clean`. Reload
the report in the browser (F5). At the top left, click **Report ⌄**, then **Graphs**.

**You should see** under **Status dynamics** two columns: one per run. Click **Report ⌄**, **Report**, then a test,
then its tab **History**: two runs.

It works because of one line in `allurerc.mjs` (open it):

```js
historyPath: "./allure-history.jsonl",      // one line per report: the trend graph
```

Every `allure generate` adds one line to `allure-history.jsonl` and draws the lines before it. Lesson 12b goes
deep into this: what breaks it, and how to keep it.

**Check:** `python check.py 10.2`

## Part D · One click in VS Code

Instead of the two commands: open any test file of a lesson, then **Terminal**, **Run Task...**, **Allure: test
this folder and make the report**. It runs pytest on the folder of the open file (with `--alluredir` and
`--clean-alluredir`), makes the report, and lists what is in it. Reload the browser tab.

## Part E · When something goes wrong

| What you see | Why | Do this |
|---|---|---|
| `node` or `npx`: command not found, not recognized | Node is missing, or the terminal started before Node was installed | part B; then close VS Code completely and open it again |
| Windows PowerShell: `npx.ps1 cannot be loaded because running scripts is disabled on this system` | PowerShell blocks scripts by default, and `npx` is one | type `npx.cmd` instead of `npx`, or allow scripts once for your user: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `npm install` says `... moderate severity vulnerabilities` | warnings about helper packages inside Allure; they do not matter for a report on your computer | nothing. **Do not** run `npm audit fix --force`: it changes the Allure version |
| `npm install` hangs or fails with `ETIMEDOUT`, `ECONNRESET` | a company network with a proxy | `npm config set proxy http://proxy:port` and `npm config set https-proxy http://proxy:port` (ask IT for the address) |
| `npx allure --version` says `2.x` | an Allure 2 installed for the whole computer is found first | run it in the class folder after `npm install`; there `npx allure` is Allure 3 |
| `npx allure` stops with an error from Node itself | Node older than 22.18 | `node --version`; part B |
| `allure-results` is not there, or the report has 0 tests | pytest ran without `--alluredir`, or in another folder | run the pytest command of step 10.1 in the class folder |
| the report shows tests of another lesson | `allure-results` was not emptied | `--clean-alluredir` |
| `ValueError: option names {'--alluredir'} already added` | `allure-pytest` and `allure-pytest-bdd` are both installed | add `-p no:allure_pytest_bdd` to the pytest command (or `-p no:allure_pytest` for the BDD tests) |
| the report page stays white, or says **Loading...** forever | an Allure 2 report opened as a file: it needs a server | Allure 2: `allure open allure-report`. Allure 3 with `singleFile: true` (this class) opens as a file |
| the graph has one column, whatever you do | no history | lesson 12b, steps 12.7 and 12.8 |

## Part F · Allure 2, if your company uses it

Many companies and tutorials still use **Allure 2**. It makes the same kind of report from the same
`allure-results`, so your tests do not change. It needs **Java**. This part was **not tried in the class**; the
class uses Allure 3.

| System | Java | Allure 2 |
|---|---|---|
| Windows | `winget install EclipseAdoptium.Temurin.21.JRE` | `scoop install allure` ([scoop.sh](https://scoop.sh)), or the `.zip` from [the releases](https://github.com/allure-framework/allure2/releases): unzip, add its `bin` folder to the PATH |
| macOS | comes with Allure | `brew install allure` (installs Java with it) |
| Linux (Debian, Ubuntu) | `sudo apt install default-jre` | the `.deb` from [the releases](https://github.com/allure-framework/allure2/releases): `sudo apt install ./allure_2.46.2-1_all.deb` |
| any, with Node | as above | `npm install --global allure-commandline` |

Check: `allure --version` says `2.46.2` (or another 2.x).

**History in Allure 2** has no setting. Before every report, copy the `history` folder of the last report into
the results:

```bash
pytest lessons/l10_allure_setup/step_1 --alluredir=allure-results --clean-alluredir
# macOS, Linux:
cp -r allure-report/history allure-results/history
# Windows PowerShell:
Copy-Item -Recurse allure-report/history allure-results/history
allure generate allure-results --clean -o allure-report
allure open allure-report
```

The first time there is no `allure-report/history` yet: skip the copy. `allure serve allure-results` makes a
report in a temporary folder: quick, but **never any history**.

**The look of Allure 2 without Java:** Allure 3 can make the classic Allure 2 report too:
`npx allure classic allure-results -o allure-report-classic`. It adds a line to the history as well, so make it
instead of `allure generate`, not after it, or one run counts twice (lesson 12b, step 12.11).

## Part G · Without a browser: alternatives to Allure

Allure's report is a web page. On a server over SSH, in a CI log, or on a computer where you may not install
Node, you need something else. Everything below was tried on lesson 10's tests with pytest 9.2.

| Tool | Install | What you get | History | Pictures |
|---|---|---|---|---|
| pytest itself: `pytest -rA` | nothing | every test with PASSED or FAILED at the end of the output | no | no |
| the VS Code Testing panel (lesson 0) | nothing | the tree of tests, green and red; **Test Results** keeps the output of recent runs | recent runs, this session | no |
| `npx allure log allure-results` | Allure 3 (part C) | Allure's results as text: titles, failures with their messages | no | no |
| `npx allure csv allure-results -o results.csv` | Allure 3 (part C) | a table: name, status, steps, feature; for Excel or pandas | no | no |
| `A.trend()` in the notebooks of lesson 12 | nothing more | the trend graph, drawn with matplotlib from `allure-history.jsonl`, inside the notebook | yes | yes |
| JUnit XML: `pytest --junitxml=report.xml` | nothing (built into pytest) | the standard format that GitHub, GitLab, Jenkins and Azure read and show | in CI | no |
| [pytest-md-report](https://pypi.org/project/pytest-md-report/): `pytest --md-report` | `pip install pytest-md-report` | a Markdown table of the tests at the end of the output, for a GitHub comment or job summary. (Writing it to a file with `--md-report-output` did not work in our try, version 0.8.0) | no | no |
| [pytest-json-report](https://pypi.org/project/pytest-json-report/), [pytest-reportlog](https://pypi.org/project/pytest-reportlog/) | `pip install ...` | JSON for your own scripts and charts | build it yourself | build it yourself |
| [pytest-html](https://pypi.org/project/pytest-html/): `pytest --html=report.html --self-contained-html` | `pip install pytest-html` | one HTML file (35 KB for 4 tests). It **does** need a browser, but no Node, no Java, no server | no | yes |

**What to use when:**

| Situation | Use |
|---|---|
| a quick look, any terminal | `pytest -rA`, or `npx allure log allure-results` |
| a notebook | `A.trend()`, `A.log()`, `A.csv()` (lesson 12b, step 12.12) |
| CI without a browser | JUnit XML, which the CI system shows, plus `pytest -rA` in the log |
| a report to send by e-mail, no Node or Java on the computer | pytest-html |
| everything: titles, steps, pictures, history | Allure |

Next: [lesson 11](../l11_allure_calculator/lesson_11.ipynb), Allure's decorators on the calculator.
