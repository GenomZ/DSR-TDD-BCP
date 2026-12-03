"""The helpers of lesson 7 (notebooks 7a, 7b and 7c). The notebooks load it as T:

    run("git status")       run a command in your repository my-calculator, as if you typed it in a terminal there
    T.show("calculator.py") show a file of your repository with line numbers
    T.check("7.3")          [PASS] or [FAIL] for a step, with a hint
    T.catch_up("7.3")       if step 7.3 is not finished, the course finishes it, so you can go on
    T.plant("7.3")          make the mistakes of step 7.3 for you (if the editor did not work)
    T.fix("7.3")            ... and remove them again
    T.edit_for_me("7.10")   make the editor change of a step for you
    T.actions()             ask GitHub how the workflow runs of your last commit went

Your repository is the folder my-calculator in the class folder. It is a git repository of its own.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import webbrowser
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STARTER = HERE / "starter"
REPO = Path(os.environ.get("TDD_PLAYGROUND") or ROOT / "my-calculator")
FAKE_GITHUB = os.environ.get("TDD_FAKE_GITHUB", "")     # tools/notebooks/run.py: a folder that stands in for GitHub
LOG = REPO / ".git" / "lesson7-commits.json"
YOU_URL = "https://github.com/YOU/my-calculator.git"
FLAKE8_ARGS = ["--max-line-length=88", "--extend-ignore=E203,E701"]
TOOLS = {"pre-commit": ["-m", "pre_commit"], "python": [], "sphinx-build": ["-m", "sphinx"],
         "black": ["-m", "black"], "flake8": ["-m", "flake8"]}


# ============================================================================================ running commands
def _env() -> dict[str, str]:
    env = dict(os.environ)
    env.update({"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "PRE_COMMIT_COLOR": "never", "NO_COLOR": "1",
                "GIT_TERMINAL_PROMPT": "0", "LANGUAGE": "en", "GIT_PAGER": "cat", "PAGER": "cat"})
    return env


def _is_repo() -> bool:
    return (REPO / ".git").is_dir()


def _fake_remote() -> str:
    """In a test run (tools/notebooks/run.py) a bare repository in a folder plays GitHub."""
    bare = Path(FAKE_GITHUB) / "my-calculator.git"
    if not bare.is_dir():
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True, env=_env())
    return bare.as_posix()


def _call(args: list[str], where: Path | None = None, stdin: str | None = None) -> tuple[int, str]:
    """Run quietly: (exit code, stdout and stderr together)."""
    if args[0] in TOOLS:
        args = [sys.executable, *TOOLS[args[0]], *args[1:]]
    try:
        done = subprocess.run(args, cwd=where or (REPO if REPO.is_dir() else ROOT), env=_env(), input=stdin,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                              errors="replace", timeout=900)
    except FileNotFoundError:
        return 127, f"{args[0]} is not installed (or not on the PATH)"
    return done.returncode, done.stdout


def git(*args: str) -> str:
    """git in your repository, quietly: its output without the line break at the end, or "" if git failed."""
    code, out = _call(["git", *args])
    return out.strip() if code == 0 else ""


def run(command: str) -> None:
    """Run a command in your repository and print what it prints, as a terminal would."""
    if "____" in command:
        print(f"[FAIL] the blank ____ is still empty: {command}")
        print("       Hint: replace ____ with what the table above says, then run the cell again.")
        return
    if not REPO.is_dir():
        print("[FAIL] your repository is not there yet. Hint: run the cell with T.new_repository() in step 7.1.")
        return
    args = shlex.split(command)
    if FAKE_GITHUB:
        args = [_fake_remote() if a == YOU_URL else a for a in args]
    if args[0] == "git" and not _is_repo() and args[1:2] != ["init"]:
        print("[FAIL] my-calculator is not a git repository yet. Hint: run T.new_repository() in step 7.1.")
        return
    print(f"$ {command}")
    code, out = _call(args)
    if out.strip():
        print(out.rstrip())
    if args[:2] == ["git", "commit"]:
        _log_commit(args, code, out)
    if args[:2] == ["git", "push"] and code and re.search(r"Username|terminal prompts|Authentication|credential", out):
        print("[NOTE] The notebook cannot log in to GitHub. Push with the Sync Changes button in Source Control,")
        print("       or type git push in the VS Code terminal, in the folder my-calculator.")
    if code:
        print(f"(exit code {code}: the command reports a problem)")


def _log_commit(args: list[str], code: int, out: str) -> None:
    """Remember what pre-commit said, so the checks can see that it stopped a commit."""
    failed = re.findall(r"^- hook id: (\S+)", out, re.MULTILINE)
    entry = {"ok": code == 0, "failed": failed, "no_verify": "--no-verify" in args or "-n" in args}
    try:
        log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.is_file() else []
    except (OSError, ValueError):
        log = []
    LOG.write_text(json.dumps(log + [entry], indent=1), encoding="utf-8")


def _log() -> list[dict]:
    try:
        return json.loads(LOG.read_text(encoding="utf-8")) if LOG.is_file() else []
    except (OSError, ValueError):
        return []


def stopped_by(*hooks: str) -> bool:
    """Did pre-commit stop a commit with all of these hooks?"""
    return any(set(hooks) <= set(e["failed"]) for e in _log())


# ============================================================================================ files
def _read(name: str) -> str:
    path = REPO / name
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _write(name: str, text: str) -> None:
    """Write with Linux line breaks, as the .gitattributes of the repository wants (and the editor keeps them)."""
    path = REPO / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _starter(name: str) -> str:
    return (STARTER / name).read_text(encoding="utf-8")


def show(name: str, start: int = 1, end: int | None = None) -> None:
    """A file of your repository with line numbers."""
    lines = _read(name).splitlines()
    print(f"--- my-calculator/{name}")
    for n, line in enumerate(lines[start - 1:end], start):
        print(f"{n:3} | {line}")


def show_invisible(name: str, last: int = 5) -> None:
    """The last lines of a file, with every space at the end of a line as · and a missing last line break."""
    text = _read(name)
    lines = text.splitlines()
    print(f"--- my-calculator/{name}, the last {last} lines (· is a space at the end of a line)")
    for n, line in enumerate(lines[-last:], len(lines) - last + 1):
        body = line.rstrip(" ")
        print(f"{n:3} | {body}{'·' * (len(line) - len(body))}")
    if text and not text.endswith("\n"):
        print("    [the file has no line break at the end]")


def reference_workflow() -> None:
    """The workflow of the reference repository actions_tdd, exactly as it is there."""
    print("--- actions_tdd/.github/workflows/main.yaml")
    for n, line in enumerate(_starter("reference_main.yaml").splitlines(), 1):
        print(f"{n:3} | {line}")


def copy(name: str, to: str | None = None) -> None:
    """Copy a file of the lesson (lessons/l07_github_actions/starter) into your repository."""
    target = to or name
    _write(target, _starter(name))
    print(f"copied {name} to my-calculator/{target}")


def _edit(name: str, old: str, new: str) -> bool:
    text = _read(name)
    if old not in text:
        return False
    _write(name, text.replace(old, new, 1))
    return True


# ============================================================================================ what the files hold
CALC_START = _starter("calculator.py")
TEST_START = _starter("test_calculator.py")
GITIGNORE_START = _starter("gitignore")
WORKFLOW_START = _starter("tests.yml")


def _tidy(text: str) -> str:
    """What trailing-whitespace and end-of-file-fixer make of a text."""
    return "\n".join(line.rstrip() for line in text.rstrip("\n").split("\n")) + "\n"


CALC_0 = '''# calculator.py


class Calculator:
    """A simple calculator class."""

    def add(self, a, b):
        """Return the sum of a and b."""
        return a + b

    def subtract(self, a, b):
        """Return the difference of a and b."""
        return a - b

    def multiply(self, a, b):
        """Return the product of a and b."""
        return a * b

    def divide(self, a, b):
        """Return the division of a by b.

        Raises:
            ValueError: If b is zero.
        """
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
'''
# what black makes of the reference test file: two blank lines around the class, double quotes
TEST_0 = _tidy(TEST_START.replace("\nclass TestCalculator", "\n\nclass TestCalculator")
               .replace("\nif __name__ == '__main__':", '\n\nif __name__ == "__main__":'))
GITIGNORE_0 = _tidy(GITIGNORE_START)
AVERAGE = '''
    def average(self, a, b):
        """Return the average of a and b."""
        return (a + b) / 2
'''
MODULO_UGLY = "    def modulo( self,a,b ): return a%b\n"
MODULO = '''
    def modulo(self, a, b):
        return a % b
'''
SQUARE = '''
    def square(self, a):
        """Return a times a."""
        return a * a
'''
SQUARE_INVISIBLE = '\n    def square(self, a):   \n        """Return a times a."""\n        return a * a'
TEST_AVERAGE = '''
    def test_average(self):
        """Test the average method."""
        self.assertEqual(self.calc.average(2, 4), 3)
        self.assertEqual(self.calc.average(-1, 1), 0)
'''
KEY = ("-----BEGIN OPENSSH PRIVATE KEY-----\n"
       "b3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAAAMwAAAAtzc2gtZW\n"
       "QyNTUxOQAAACBmYWtlIGtleSBmb3IgdGhlIGNsYXNzLCBub3QgYSByZWFsIG9uZQAAAA==\n"
       "-----END OPENSSH PRIVATE KEY-----\n")


def calculator(n: int) -> str:
    """calculator.py on main at the end of step 7.n."""
    text = CALC_0
    for since, method in ((3, AVERAGE), (4, MODULO), (5, SQUARE)):
        if n >= since:
            text += method
    return text


def tests(n: int) -> str:
    """test_calculator.py on main at the end of step 7.n."""
    if n < 8:
        return TEST_0
    last = "            self.calc.divide(10, 0)\n"
    text = TEST_0.replace(last, last + TEST_AVERAGE)
    if n < 10:
        text = text.replace("import unittest\n", "import unittest\nimport os\n")
    return text


PRE_COMMIT_JOB = '''
  pre-commit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - run: python -m pip install pre-commit==4.7.0
      - run: pre-commit run --all-files --show-diff-on-failure
'''
PULL_REQUEST = "    branches: [main]\n  pull_request:\n"
MATRIX = '''    strategy:
      matrix:
        python: ["3.12", "3.13", "3.14"]
    runs-on: ubuntu-latest
'''
PERMISSIONS = '''
permissions:
  contents: read
  pages: write
  id-token: write
'''
PAGES_JOBS = '''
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
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v5
'''


def workflow(n: int) -> str:
    """.github/workflows/tests.yml at the end of step 7.n."""
    text = WORKFLOW_START
    if n >= 10:
        text += PRE_COMMIT_JOB
    if n >= 11:
        text = text.replace("    branches: [main]\n", PULL_REQUEST, 1)
    if n >= 12:
        text = text.replace("  tests:\n    runs-on: ubuntu-latest\n", "  tests:\n" + MATRIX, 1)
        text = text.replace('          python-version: "3.12"\n\n      - name: Run',
                            "          python-version: ${{ matrix.python }}\n\n      - name: Run", 1)
    if n >= 14:
        text = text.replace("\njobs:\n", PERMISSIONS + "\njobs:\n", 1) + PAGES_JOBS
    return text


# ============================================================================================ checking
class Report:
    """The [PASS] / [FAIL] lines of one step. Evidence lines (what pre-commit said while you worked) count for
    check(), but not when the course decides whether your repository is ready for the next step."""

    def __init__(self, step: str, title: str):
        self.lines, self.failed, self.passed = [f"Step {step}: {title}"], 0, 0
        self.failed_state = 0

    def add(self, ok: bool, what: str, hint: str = "", evidence: bool = False) -> bool:
        self.lines.append(f"  [{'PASS' if ok else 'FAIL'}] {what}")
        if not ok and hint:
            self.lines.append(f"         Hint: {hint}")
        self.passed, self.failed = self.passed + ok, self.failed + (not ok)
        self.failed_state += not ok and not evidence
        return ok

    def note(self, text: str) -> None:
        self.lines.append(f"  [NOTE] {text}")

    @property
    def ok(self) -> bool:
        return self.failed == 0 and self.passed > 0

    @property
    def ready(self) -> bool:
        """The repository is as the step leaves it (whatever pre-commit said on the way)."""
        return self.failed_state == 0 and self.passed > 0

    def text(self) -> str:
        end = ("  All done. Go on to the next step." if self.ok else
               "  Not finished yet. Fix the first [FAIL] and run this cell again, or run the next cell to go on.")
        return "\n".join([*self.lines, end])


def _head(name: str, ref: str = "HEAD") -> str | None:
    code, out = _call(["git", "show", f"{ref}:{name}"])
    return out if code == 0 else None


def _flake8(name: str, text: str) -> list[str]:
    _, out = _call(["flake8", *FLAKE8_ARGS, "--stdin-display-name", name, "-"], stdin=text)
    return [ln for ln in out.splitlines() if ln.strip()]


def _black_ok(text: str) -> bool:
    return _call(["black", "--check", "--quiet", "-"], stdin=text)[0] == 0


def _calc_works(text: str | None, method: str, args: tuple, want) -> bool:
    if text is None:
        return False
    space: dict = {}
    try:
        exec(compile(text, "calculator.py", "exec"), space)
        return getattr(space["Calculator"](), method)(*args) == want
    except Exception:  # noqa: BLE001  (any error means: it does not work)
        return False


def _clean(rep: Report) -> bool:
    status = git("status", "--porcelain")
    return rep.add(not status, "everything is committed",
                   "run the commit cell of this step again; git status shows what is left:\n           " +
                   "\n           ".join(status.splitlines()[:5]))


def _repo_ready(rep: Report) -> bool:
    return rep.add(_is_repo(), "my-calculator is a git repository", "run the cell with T.new_repository() in step 7.1")


def _yaml(text: str | None) -> dict | None:
    import yaml                      # comes with pre-commit
    try:
        data = yaml.safe_load(text or "")
    except yaml.YAMLError:
        return None
    return data if isinstance(data, dict) else None


def _jobs(text: str | None) -> dict:
    data = _yaml(text) or {}
    return data.get("jobs") or {}


def _on(text: str | None) -> dict:
    data = _yaml(text) or {}
    on = data.get("on", data.get(True))            # YAML 1.1 reads the word on as True
    return on if isinstance(on, dict) else {}


# ---------------------------------------------------------------------------------- GitHub
def github() -> tuple[str, str] | None:
    """(owner, repository) of origin, if origin is on github.com."""
    url = git("remote", "get-url", "origin") if _is_repo() else ""
    found = re.search(r"github\.com[:/]([^/]+)/([^/\s]+?)(?:\.git)?/?$", url)
    return (found.group(1), found.group(2)) if found else None


def _api(path: str):
    """GET https://api.github.com/repos/<owner>/<repo>/<path>. Uses the GitHub CLI when it is logged in."""
    owner, repo = github()
    if shutil.which("gh"):
        code, out = _call(["gh", "api", f"repos/{owner}/{repo}/{path}"], where=ROOT)
        if code == 0:
            return json.loads(out)
    request = urllib.request.Request(f"https://api.github.com/repos/{owner}/{repo}/{path}",
                                     headers={"Accept": "application/vnd.github+json", "User-Agent": "tdd-class"})
    with urllib.request.urlopen(request, timeout=15) as answer:
        return json.loads(answer.read().decode("utf-8"))


def _why(exc: Exception) -> str:
    if isinstance(exc, urllib.error.HTTPError) and exc.code == 404:
        return "GitHub does not show this repository to the notebook: is it private?"
    if isinstance(exc, urllib.error.HTTPError) and exc.code == 403:
        return "GitHub allows only 60 questions per hour from one network without a login"
    return f"no answer from GitHub ({type(exc).__name__})"


def runs(sha: str | None = None) -> list[dict] | None:
    """The workflow runs of a commit (default: your last one), each with its jobs. None: GitHub gave no answer."""
    if not github():
        return None
    sha = sha or git("rev-parse", "HEAD")
    try:
        found = _api(f"actions/runs?head_sha={sha}&per_page=20")["workflow_runs"]
        for r in found:
            r["jobs"] = _api(f"actions/runs/{r['id']}/jobs")["jobs"]
        return found
    except (urllib.error.URLError, OSError, ValueError, KeyError) as exc:
        print(f"[NOTE] {_why(exc)}. Look at the Actions tab of your repository on github.com instead.")
        return None


def actions(ref: str = "HEAD") -> None:
    """Print how the workflow runs of a commit went: your last one, or the last one of a branch."""
    if FAKE_GITHUB and not github():
        print("[NOTE] This is a test run without GitHub: nothing to ask.")
        return
    if not github():
        print("[NOTE] Your repository is not on GitHub yet (step 7.9).")
        return
    sha = git("rev-parse", ref)
    found = runs(sha)
    if found is None:
        return
    owner, repo = github()
    whose = "your last commit" if ref == "HEAD" else f"the last commit of {ref}"
    print(f"Workflow runs of {whose} {sha[:7]} ({git('log', '-1', '--format=%s', sha)}):")
    if not found:
        print("  none yet. Did you push? If you did, wait 20 seconds and run this cell again.")
    for r in found:
        print(f"  {r['name']} ({r['event']}): {r['conclusion'] or r['status']}")
        for j in r["jobs"]:
            print(f"    {j['name']:24} {j['conclusion'] or j['status']}")
    if any(r["status"] != "completed" for r in found):
        print("  Still running: wait 30 seconds and run this cell again.")
    print(f"  Details: https://github.com/{owner}/{repo}/actions")


def _github_says(rep: Report, want: str, job: str | None = None) -> None:
    """A [PASS] when GitHub confirms, a [NOTE] when it cannot be asked. Never a [FAIL]: the network is not yours."""
    if not github():
        return
    found = runs()
    if not found:
        if found is not None:
            rep.note("GitHub has no workflow run for your last commit yet: push it, then wait half a minute")
        return
    jobs = [j for r in found for j in r["jobs"] if job is None or j["name"].startswith(job)]
    if any(j["status"] != "completed" for j in jobs):
        rep.note("the workflow is still running on GitHub: run this cell again in half a minute")
        return
    results = {j["conclusion"] for j in jobs}
    rep.add(results == {want}, f"GitHub: {job or 'every job'} ended with {want}",
            f"GitHub says {', '.join(sorted(r or '?' for r in results))}: "
            "open the Actions tab, click the run, read the red step")


def _pushed(rep: Report, branch: str = "main") -> bool:
    local = git("rev-parse", branch)
    remote = git("rev-parse", f"origin/{branch}")
    return rep.add(local == remote and bool(remote), f"{branch} is pushed: GitHub has your last commit",
                   "push: the Sync Changes button in Source Control, "
                   "or git push in the terminal (folder my-calculator)")


# ============================================================================================ the steps
@dataclass
class Step:
    title: str
    check: object          # Report -> None
    reference: object      # () -> None, makes the repository look like the end of the step


def _commit(message: str, *paths: str, no_verify: bool = False) -> None:
    _call(["git", "add", *(paths or ["-A"])])
    if git("status", "--porcelain"):
        extra = ["--no-verify"] if no_verify else []
        code, out = _call(["git", "-c", "user.name=Course", "-c", "user.email=course@example.com",
                           "commit", *extra, "-m", message] if not _who() else ["git", "commit", *extra, "-m", message])
        if code:
            print(out)


def _who() -> str:
    name = os.environ.get("GIT_AUTHOR_NAME") or git("config", "user.name")
    email = os.environ.get("GIT_AUTHOR_EMAIL") or git("config", "user.email")
    return f"{name} <{email}>" if name and email else ""


# ---- 7.1
def new_repository() -> None:
    """Make my-calculator: the calculator of the reference repository, and git init."""
    if _is_repo():
        n = git("rev-list", "--count", "HEAD") if git("rev-parse", "--verify", "-q", "HEAD") else "0"
        print(f"Your repository is already there ({n} commits): {REPO}")
        print("Nothing changed.")
        return
    REPO.mkdir(parents=True, exist_ok=True)
    for name, target in (("calculator.py", "calculator.py"), ("test_calculator.py", "test_calculator.py"),
                         ("gitignore", ".gitignore"), ("gitattributes", ".gitattributes")):
        if not (REPO / target).exists():
            copy(name, target)
    run("git init -b main")
    print(f"Your repository: {REPO}")


def who_am_i() -> None:
    who = _who()
    if who:
        print(f"[PASS] git knows who you are: {who}")
    else:
        print("[FAIL] git does not know your name and e-mail yet")
        print("       Hint: fill the two blanks in the next cell and run it.")


def i_am(name: str, email: str) -> None:
    if _who():
        print(f"git already knows you: {_who()}. Nothing changed.")
        return
    if "____" in name + email or name == "Your Name" or "example.com" in email:
        print("[FAIL] fill both blanks: your name, and the e-mail address of your GitHub account")
        return
    _call(["git", "config", "--global", "user.name", name], where=ROOT)
    _call(["git", "config", "--global", "user.email", email], where=ROOT)
    print(f"[PASS] git knows who you are now: {_who()}")


def _check_7_1(rep: Report) -> None:
    if not _repo_ready(rep):
        return
    rep.add(bool(_who()), "git knows your name and e-mail", "fill the cell with T.i_am(...) and run it")
    has_commit = bool(git("rev-parse", "--verify", "-q", "HEAD"))
    if not rep.add(has_commit, "there is a first commit",
                   "run the cell with git add and git commit (blanks: add, commit)"):
        return
    files = git("ls-tree", "--name-only", "HEAD").splitlines()
    rep.add("calculator.py" in files and "test_calculator.py" in files,
            "calculator.py and test_calculator.py are in it",
            "git add . puts every file into the commit; then commit again")
    rep.add(git("branch", "--show-current") == "main", "the branch is called main", "git branch -m main renames it")


def _ref_7_1() -> None:
    if not _is_repo():
        new_repository()
    if git("branch", "--show-current") != "main":
        _call(["git", "branch", "-m", "main"])
    _commit("First version from actions_tdd")


# ---- 7.2
def _hook_installed() -> bool:
    hook = REPO / ".git" / "hooks" / "pre-commit"
    return hook.is_file() and "pre-commit" in hook.read_text(encoding="utf-8", errors="replace")


def _check_7_2(rep: Report) -> None:
    if not _repo_ready(rep):
        return
    rep.add(_hook_installed(), "pre-commit is installed in your repository (.git/hooks/pre-commit)",
            "fill the blank: pre-commit install")
    config = _head(".pre-commit-config.yaml")
    hooks = {h.get("id") for r in (_yaml(config) or {}).get("repos", []) for h in r.get("hooks", [])}
    rep.add({"black", "flake8", "trailing-whitespace", "check-yaml"} <= hooks,
            ".pre-commit-config.yaml is committed, with black and flake8",
            'run the cells of this step again: copy, then git add . and git commit -m "Add the pre-commit gate"')
    calc, test = _head("calculator.py"), _head("test_calculator.py")
    rep.add(bool(calc and test and _black_ok(calc) and _black_ok(test)),
            "the files from the reference repository are tidy now (black is happy)",
            "pre-commit run --all-files fixes them; then git add . and commit")
    _clean(rep)


def _ref_7_2() -> None:
    _write(".pre-commit-config.yaml", _starter("pre-commit-config.yaml"))
    if not _hook_installed():
        _call(["pre-commit", "install"])
    _write("calculator.py", CALC_0)
    _write("test_calculator.py", TEST_0)
    _write(".gitignore", GITIGNORE_0)
    _commit("Add the pre-commit gate")


# ---- 7.3
def add_average() -> None:
    """Add the method average at the end of calculator.py."""
    text = _read("calculator.py")
    if "def average" in text:
        print("average is already there. Nothing changed.")
        return
    _write("calculator.py", text.rstrip("\n") + "\n" + AVERAGE)
    print("added average to my-calculator/calculator.py")


def _check_7_3(rep: Report) -> None:
    rep.add(stopped_by("flake8"), "pre-commit stopped a commit: flake8 found the mistakes",
            "make both mistakes of the table (or run T.plant(\"7.3\")), then run the commit cell", evidence=True)
    calc = _head("calculator.py")
    rep.add(_calc_works(calc, "average", (2, 4), 3), "average is committed and works: average(2, 4) is 3",
            "the last line of average is return (a + b) / 2; then run the commit cell again")
    problems = _flake8("calculator.py", calc or "")
    rep.add(not problems, "flake8 finds nothing in the committed calculator.py",
            f"flake8 says: {problems[0] if problems else ''}")
    _clean(rep)


def _ref_7_3() -> None:
    _write("calculator.py", calculator(3))
    _commit("Add average", "calculator.py")


# ---- 7.4
def _check_7_4(rep: Report) -> None:
    rep.add(stopped_by("black"), "pre-commit stopped a commit: black reformatted your code",
            "type the ugly line of the table (or run T.plant(\"7.4\")), then run the commit cell", evidence=True)
    calc = _head("calculator.py")
    rep.add(_calc_works(calc, "modulo", (7, 3), 1), "modulo is committed and works: modulo(7, 3) is 1",
            "after black has fixed the file: git add calculator.py, then commit again")
    rep.add(bool(calc) and _black_ok(calc), "the committed calculator.py is formatted the black way",
            "git add calculator.py after black, then commit again")
    _clean(rep)


def _ref_7_4() -> None:
    _write("calculator.py", calculator(4))
    _commit("Add modulo", "calculator.py")


# ---- 7.5
def add_square() -> None:
    """Add the method square, with three spaces after its first line and no line break at the end of the file."""
    text = _read("calculator.py")
    if "def square" in text:
        print("square is already there. Nothing changed.")
        return
    _write("calculator.py", text.rstrip("\n") + "\n" + SQUARE_INVISIBLE)
    print("added square to my-calculator/calculator.py, with two invisible mistakes")


def _check_7_5(rep: Report) -> None:
    rep.add(stopped_by("trailing-whitespace", "end-of-file-fixer"),
            "pre-commit stopped a commit: both fixers repaired calculator.py",
            "run T.add_square(), then the commit cell", evidence=True)
    calc = _head("calculator.py") or ""
    rep.add(_calc_works(calc, "square", (5,), 25), "square is committed and works: square(5) is 25",
            "after the fixers: git add calculator.py, then commit again")
    rep.add(bool(calc) and calc == _tidy(calc), "no spaces at the end of a line, one line break at the end",
            "git add calculator.py after the fixers, then commit again")
    _clean(rep)


def _ref_7_5() -> None:
    _write("calculator.py", calculator(5))
    _commit("Add square", "calculator.py")


# ---- 7.6
def add_secret_and_big_file() -> None:
    """A private key (a fake one) and a data file of 860 KB, like the ones that land in repositories by accident."""
    _write("id_rsa", KEY)
    rows = "".join(f"{minute},{minute * 10.0:.1f}\n" for minute in range(60000))
    _write("data/readings.csv", "minute,volume\n" + rows)
    size = (REPO / "data" / "readings.csv").stat().st_size // 1024
    print(f"made my-calculator/id_rsa (a private key) and my-calculator/data/readings.csv ({size} KB)")


def _ignored(name: str) -> bool:
    return _call(["git", "check-ignore", "-q", name])[0] == 0


def _check_7_6(rep: Report) -> None:
    rep.add(stopped_by("check-added-large-files", "debug-statements", "detect-private-key"),
            "pre-commit stopped a commit: big file, breakpoint and private key",
            "type breakpoint() into divide (or run T.plant(\"7.6\")), run T.add_secret_and_big_file(), "
            "then the commit cell", evidence=True)
    files = git("ls-tree", "-r", "--name-only", "HEAD").splitlines()
    rep.add("id_rsa" not in files and not any(f.startswith("data/") for f in files),
            "the key and the data file are not in any commit", "git reset, then git add -A and commit")
    rep.add(_ignored("id_rsa") and _ignored("data/readings.csv"), ".gitignore keeps id_rsa and data/ out for good",
            "add two lines at the end of .gitignore: id_rsa and data/")
    calc = _head("calculator.py") or ""
    rep.add("breakpoint()" not in calc and "breakpoint()" not in _read("calculator.py"), "no breakpoint() is left",
            "delete the line breakpoint() in divide")
    _clean(rep)


def _ref_7_6() -> None:
    _write("calculator.py", calculator(6))
    gitignore = _read(".gitignore") or GITIGNORE_0
    for line in ("id_rsa", "data/"):
        if line not in gitignore.splitlines():
            gitignore = gitignore.rstrip("\n") + "\n" + line + "\n"
    _write(".gitignore", gitignore)
    _call(["git", "reset", "-q"])
    _commit("Keep secrets and data out of git")


# ---- 7.7
def _check_7_7(rep: Report) -> None:
    rep.add(stopped_by("check-yaml"), "pre-commit stopped a commit: check-yaml found the broken line",
            "add one space before steps: (or run T.plant(\"7.7\")), then run the commit cell", evidence=True)
    flow = _head(".github/workflows/tests.yml")
    rep.add(flow is not None, "the workflow .github/workflows/tests.yml is committed",
            "copy it with the first cell of this step, then run the commit cell")
    rep.add("tests" in _jobs(flow) and "steps" in (_jobs(flow).get("tests") or {}),
            "GitHub can read it: one job tests, with its steps", "steps: must stand exactly below runs-on: (4 spaces)")
    _clean(rep)


def _ref_7_7() -> None:
    _write(".github/workflows/tests.yml", workflow(7))
    _commit("Add the test workflow", ".github")


# ---- 7.8
def add_test_average() -> None:
    """Add a test for average at the end of the test class."""
    text = _read("test_calculator.py")
    if "def test_average" in text:
        print("test_average is already there. Nothing changed.")
        return
    anchor = "            self.calc.divide(10, 0)\n"
    if anchor not in text:
        print("[FAIL] test_calculator.py does not look as expected. Hint: run T.catch_up(\"7.7\") first.")
        return
    _write("test_calculator.py", text.replace(anchor, anchor + TEST_AVERAGE, 1))
    print("added test_average to my-calculator/test_calculator.py")


def _check_7_8(rep: Report) -> None:
    rep.add(any(e["no_verify"] and e["ok"] for e in _log()), "a commit went past the gate with --no-verify",
            "fill the blank: --no-verify", evidence=True)
    test = _head("test_calculator.py") or ""
    rep.add("def test_average" in test, "test_average is committed", "run T.add_test_average(), then the commit cell")
    smuggled = git("log", "--format=%h", "-S", "import os", "--", "test_calculator.py")   # stays after 7.10 removes it
    rep.add(bool(smuggled) or any("F401" in p for p in _flake8("test_calculator.py", test)),
            "the smuggled mistake went into a commit: flake8 would say F401 'os' imported but unused",
            "add the line import os below import unittest in test_calculator.py, then commit with --no-verify")
    _clean(rep)


def _ref_7_8() -> None:
    _write("test_calculator.py", tests(8))
    _commit("Add a test for average", "test_calculator.py", no_verify=True)


# ---- 7.9
def _check_7_9(rep: Report) -> None:
    url = git("remote", "get-url", "origin") if _is_repo() else ""
    on_github = bool(github()) or (bool(FAKE_GITHUB) and bool(url))
    if not rep.add(on_github, "your repository has a home on GitHub (git remote origin)",
                   "Source Control, Publish Branch, Publish to GitHub public repository"):
        return
    _pushed(rep)
    _github_says(rep, "success")


def _ref_7_9() -> None:
    if FAKE_GITHUB and not git("remote"):
        _call(["git", "remote", "add", "origin", _fake_remote()])
        _call(["git", "push", "-u", "origin", "main"])
    elif not github():
        print("[NOTE] The course cannot publish your repository for you: click Publish Branch (step 7.9), or ask.")


# ---- 7.10
def _runs_pre_commit(job: dict) -> bool:
    return any("pre-commit run --all-files" in str(s.get("run", "")) for s in job.get("steps") or [])


def _check_7_10(rep: Report) -> None:
    flow = _head(".github/workflows/tests.yml")
    rep.add(any(_runs_pre_commit(j or {}) for j in _jobs(flow).values()),
            "the workflow has a job that runs pre-commit run --all-files",
            "paste the job pre-commit at the end of tests.yml (2 spaces before pre-commit:), then commit")
    test = _head("test_calculator.py") or ""
    rep.add("def test_average" in test and not _flake8("test_calculator.py", test),
            "the smuggled mistake is gone: flake8 finds nothing in test_calculator.py",
            "delete the line import os in test_calculator.py, then commit (pre-commit checks it now)")
    _clean(rep)
    if _is_repo() and git("remote"):
        _pushed(rep)
        _github_says(rep, "success")


def _ref_7_10() -> None:
    _write(".github/workflows/tests.yml", workflow(10))
    _commit("Run pre-commit on GitHub", ".github")
    _write("test_calculator.py", tests(10))
    _commit("Remove an import nobody uses", "test_calculator.py")
    if git("remote"):
        _call(["git", "push"])


# ---- 7.11
def _check_7_11(rep: Report) -> None:
    flow = _head(".github/workflows/tests.yml", "main")
    rep.add("pull_request" in _on(flow), "the workflow also runs on pull requests (on: pull_request)",
            "add the line   pull_request:   below branches: [main] in tests.yml (2 spaces, like push:)")
    branch = _head("calculator.py", "faster-divide")
    rep.add(bool(branch) and "a // b" in branch, "the branch faster-divide has the bug: a // b",
            "run the cells of this step: git switch -c faster-divide, change / to //, commit")
    rep.add(bool(git("rev-parse", "-q", "--verify", "origin/faster-divide")), "the branch is on GitHub",
            "Publish Branch in Source Control, or git push -u origin faster-divide in the terminal")
    rep.add(git("branch", "--show-current") == "main", "you are back on main", 'run("git switch main")')
    if github():
        try:
            pulls = _api("pulls?state=all")
            rep.add(bool(pulls), "there is a pull request",
                    "on github.com: Compare & pull request, Create pull request")
        except (urllib.error.URLError, OSError, ValueError) as exc:
            rep.note(f"{_why(exc)}: check yourself that the pull request shows a red cross")


def _ref_7_11() -> None:
    if git("branch", "--show-current") != "main":
        _call(["git", "stash", "-u"])
        _call(["git", "switch", "main"])
    _write(".github/workflows/tests.yml", workflow(11))
    _commit("Run the workflow on pull requests too", ".github")
    if "a // b" in _read("calculator.py"):          # the bug of the branch landed on main
        _write("calculator.py", calculator(5))
        _commit("Take the faster divide back: it was wrong", "calculator.py")
    if git("remote"):
        _call(["git", "push"])


# ---- 7.12
def _check_7_12(rep: Report) -> None:
    flow = _head(".github/workflows/tests.yml")
    tests_job = _jobs(flow).get("tests") or {}
    versions = (((tests_job.get("strategy") or {}).get("matrix") or {}).get("python")) or []
    rep.add(len(versions) >= 2, f"the job tests runs on {len(versions)} Python versions",
            'paste the three lines of strategy: above runs-on: in the job tests')
    setup = next((s for s in tests_job.get("steps") or [] if "setup-python" in str(s.get("uses", ""))), {})
    rep.add("matrix.python" in str((setup.get("with") or {}).get("python-version")),
            "setup-python takes its version from the matrix", 'python-version: ${{ matrix.python }}')
    _clean(rep)
    if _is_repo() and git("remote"):
        _pushed(rep)
        _github_says(rep, "success", "tests")


def _ref_7_12() -> None:
    _write(".github/workflows/tests.yml", workflow(12))
    _commit("Test on three Python versions", ".github")
    if git("remote"):
        _call(["git", "push"])


# ---- 7.13
def copy_docs() -> None:
    """Copy the documentation folder of the reference repository into yours, exactly as it is there."""
    for path in sorted((STARTER / "docs").rglob("*")):
        if path.is_file():
            name = path.relative_to(STARTER).as_posix()
            _write(name, path.read_text(encoding="utf-8"))
    print("copied docs/ of the reference repository to my-calculator/docs")


def build_docs() -> None:
    run("sphinx-build -W -b html docs/source docs/build")


def open_docs() -> None:
    page = REPO / "docs" / "build" / "index.html"
    if not page.is_file():
        print("[FAIL] there is no docs/build/index.html yet. Hint: build the documentation first.")
        return
    print(f"opening {page.as_uri()}")
    if not FAKE_GITHUB:
        webbrowser.open(page.as_uri())


def _check_7_13(rep: Report) -> None:
    index = _head("docs/source/index.rst")
    if not rep.add(index is not None, "the documentation is committed (docs/source/index.rst)",
                   "run T.copy_docs(), then the commit cells"):
        return
    rep.add("ADD THIS LINE" not in index, "the table of contents names the page code, nothing else",
            "in index.rst, the line must be   code   (3 spaces, then code)")
    conf = _head("docs/source/conf.py") or ""
    rep.add("'_static'" not in conf and '"_static"' not in conf, "conf.py does not ask for a _static folder",
            "in conf.py: html_static_path = []")
    code, out = _call(["sphinx-build", "-W", "-q", "-b", "html", "docs/source", "docs/build"])
    rep.add(code == 0, "sphinx-build -W builds without a warning",
            (out.strip().splitlines() or [""])[-1][-160:])
    _clean(rep)


def _ref_7_13() -> None:
    if not (REPO / "docs").is_dir():
        copy_docs()
    _call(["pre-commit", "run", "--files", *[p.relative_to(REPO).as_posix() for p in (REPO / "docs").rglob("*")
                                             if p.is_file() and "build" not in p.parts]])
    _edit("docs/source/index.rst", "   code  <-- ADD THIS LINE", "   code")
    _edit("docs/source/conf.py", 'html_static_path = ["_static"]', "html_static_path = []")
    _commit("Add the documentation", "docs")


# ---- 7.14
def site() -> str | None:
    gh = github()
    return f"https://{gh[0].lower()}.github.io/{gh[1]}/" if gh else None


def _check_7_14(rep: Report) -> None:
    jobs = _jobs(_head(".github/workflows/tests.yml"))
    deploy = next((j for j in jobs.values() if "deploy-pages" in str(j)), None)
    rep.add(deploy is not None, "the workflow has a job that deploys to GitHub Pages",
            "paste the jobs docs and deploy at the end of tests.yml")
    rep.add(any("sphinx-build -W" in str(j) for j in jobs.values()), "the documentation is built with -W",
            "warnings must stop the build: sphinx-build -W ...")
    data = _yaml(_head(".github/workflows/tests.yml")) or {}
    rep.add((data.get("permissions") or {}).get("pages") == "write", "the workflow may write to Pages (permissions)",
            "paste the block permissions: above jobs:")
    _clean(rep)
    if _is_repo() and git("remote"):
        _pushed(rep)
    url = site()
    if url:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "tdd-class"}), timeout=15):
                rep.add(True, f"your documentation is online: {url}")
        except (urllib.error.URLError, OSError) as exc:
            rep.note(f"{url} does not answer yet ({type(exc).__name__}). Is Pages set to GitHub Actions in Settings? "
                     "Has the deploy job finished?")


def _ref_7_14() -> None:
    _write(".github/workflows/tests.yml", workflow(14))
    _commit("Publish the documentation on GitHub Pages", ".github")
    if git("remote"):
        _call(["git", "push"])


STEPS: dict[str, Step] = {
    "7.1": Step("Your own repository", _check_7_1, _ref_7_1),
    "7.2": Step("Install the gate", _check_7_2, _ref_7_2),
    "7.3": Step("flake8 finds a bug", _check_7_3, _ref_7_3),
    "7.4": Step("black tidies up", _check_7_4, _ref_7_4),
    "7.5": Step("Invisible mistakes", _check_7_5, _ref_7_5),
    "7.6": Step("Three things that never go into git", _check_7_6, _ref_7_6),
    "7.7": Step("A broken workflow file", _check_7_7, _ref_7_7),
    "7.8": Step("Past the gate with --no-verify", _check_7_8, _ref_7_8),
    "7.9": Step("Your repository on GitHub", _check_7_9, _ref_7_9),
    "7.10": Step("The same gate on GitHub", _check_7_10, _ref_7_10),
    "7.11": Step("Checks on a pull request", _check_7_11, _ref_7_11),
    "7.12": Step("Many Pythons at once", _check_7_12, _ref_7_12),
    "7.13": Step("Documentation from docstrings", _check_7_13, _ref_7_13),
    "7.14": Step("Publish on GitHub Pages", _check_7_14, _ref_7_14),
}


def report(step: str) -> Report:
    s = STEPS[step]
    rep = Report(step, s.title)
    if step != "7.1" and not _is_repo():
        rep.add(False, "my-calculator is a git repository", "run the cells of step 7.1 first")
    else:
        s.check(rep)
    return rep


def check(step: str) -> None:
    """Print [PASS] / [FAIL] for every part of a step."""
    print(report(step).text())


NOTEBOOKS = {"7a": ("7.1", "7.8"), "7b": ("7.9", "7.12"), "7c": ("7.13", "7.14")}


def cli(name: str, reset: bool = False) -> int:
    """For check.py: python check.py 7.3, python check.py 7, or the path of a notebook of lesson 7 (Ctrl+Shift+B)."""
    if reset:
        print("Lesson 7 works in your own repository my-calculator, so there is nothing to reset here.")
        print('Stuck in a step? Run its catch-up cell, for example T.catch_up("7.3"), in the notebook.')
        return 1
    names = list(STEPS)
    if name in STEPS:
        chosen = [name]
    else:
        stem = Path(name).name[:2]
        first, last = NOTEBOOKS.get(stem, (names[0], names[-1]))
        chosen = names[names.index(first): names.index(last) + 1]
    reports = [report(s) for s in chosen]
    if len(reports) == 1:
        print(reports[0].text())
    else:
        for s, rep in zip(chosen, reports):
            print(f"  [{'PASS' if rep.ok else 'FAIL'}] step {s}  {STEPS[s].title}")
        print(f"  {sum(r.ok for r in reports)} of {len(reports)} steps done.")
    return 0 if all(r.ok for r in reports) else 1


def catch_up(step: str) -> None:
    """Your version, if the step is done; otherwise the course finishes the step for you, so you can go on."""
    rep = report(step)
    if rep.ok:
        print(f"Step {step} is done: your version is used. Go on.")
        return
    if rep.ready:
        print(f"Your repository is as step {step} leaves it, so you can go on. But pre-commit never stopped you:")
        print("try the mistakes of this step later, they are the point of it.")
        return
    STEPS[step].reference()
    print(f"The course's version of step {step} is used now, so you can go on.")
    print(f'Come back later and try it yourself: T.check("{step}") tells you what is missing.')


def catch_up_to(step: str) -> None:
    """Every step up to this one (for example when you start with notebook 7b).

    Later steps change what earlier ones left (7.10 removes the mistake of 7.8), so the course starts after the
    latest step that is still in place, not at the first one that looks unfinished."""
    names = list(STEPS)[: list(STEPS).index(step) + 1]
    done = next((i for i in range(len(names) - 1, -1, -1) if report(names[i]).ready), -1)
    for name in names[done + 1:]:
        STEPS[name].reference()
    print(f"Your repository is ready for the step after {step}.")


# ============================================================================================ "do it for me"
def _say(changed: bool, what: str) -> None:
    print(("done: " if changed else "nothing to do (already done, or the file looks different): ") + what)


def plant(step: str) -> None:
    """Make the mistakes of a step, exactly as the table in the notebook says."""
    if step == "7.3":
        _say(_edit("calculator.py", "# calculator.py\n\n", "# calculator.py\nimport math\n\n"), "line 2 is import math")
        _say(_edit("calculator.py", "return (a + b) / 2", "return (a + c) / 2"), "average returns (a + c) / 2")
    elif step == "7.4":
        text = _read("calculator.py")
        if "def modulo" not in text:
            _write("calculator.py", text + MODULO_UGLY)
        _say("def modulo" not in text, "the ugly modulo is the last line of calculator.py")
    elif step == "7.6":
        _say(_edit("calculator.py", "        if b == 0:\n", "        breakpoint()\n        if b == 0:\n"),
             "breakpoint() is the first line of divide after its docstring")
    elif step == "7.7":
        _say(_edit(".github/workflows/tests.yml", "\n    steps:\n", "\n     steps:\n"), "one space more before steps:")
    elif step == "7.8":
        _say(_edit("test_calculator.py", "import unittest\n", "import unittest\nimport os\n"),
             "import os below import unittest")
    elif step == "7.11":
        _say(_edit("calculator.py", "return a / b", "return a // b"), "divide returns a // b (the bug of the branch)")
    else:
        print(f"Step {step} has no mistake to make.")


def fix(step: str) -> None:
    """Remove the mistakes of a step again."""
    if step == "7.3":
        _say(_edit("calculator.py", "import math\n", ""), "the line import math is gone")
        _say(_edit("calculator.py", "return (a + c) / 2", "return (a + b) / 2"), "average returns (a + b) / 2")
    elif step == "7.6":
        _say(_edit("calculator.py", "        breakpoint()\n", ""), "the line breakpoint() is gone")
        gitignore = _read(".gitignore")
        missing = [x for x in ("id_rsa", "data/") if x not in gitignore.splitlines()]
        _write(".gitignore", gitignore.rstrip("\n") + "\n" + "".join(x + "\n" for x in missing))
        _say(bool(missing), "the last lines of .gitignore are id_rsa and data/")
    elif step == "7.7":
        _say(_edit(".github/workflows/tests.yml", "\n     steps:\n", "\n    steps:\n"),
             "steps: is below runs-on: again")
    elif step in ("7.8", "7.10"):
        _say(_edit("test_calculator.py", "import unittest\nimport os\n", "import unittest\n"),
             "the line import os is gone")
    elif step == "7.13":
        _say(_edit("docs/source/index.rst", "   code  <-- ADD THIS LINE", "   code"), "index.rst names the page code")
        _say(_edit("docs/source/conf.py", 'html_static_path = ["_static"]', "html_static_path = []"),
             "conf.py: html_static_path = []")
    else:
        print(f"Step {step} has nothing to fix.")


def edit_for_me(step: str) -> None:
    """Make the editor change of a step in tests.yml, as the notebook shows it."""
    name = ".github/workflows/tests.yml"
    if step == "7.10":
        _say(_edit(name, "python -m unittest discover\n", "python -m unittest discover\n" + PRE_COMMIT_JOB)
             if "pre-commit:" not in _read(name) else False, "the job pre-commit is at the end of tests.yml")
    elif step == "7.11":
        _say(_edit(name, "    branches: [main]\n", PULL_REQUEST) if "pull_request" not in _read(name) else False,
             "pull_request: is below push:")
    elif step == "7.12":
        changed = _edit(name, "  tests:\n    runs-on: ubuntu-latest\n", "  tests:\n" + MATRIX)
        changed = _edit(name, '          python-version: "3.12"\n\n      - name: Run',
                        "          python-version: ${{ matrix.python }}\n\n      - name: Run") and changed
        _say(changed, "the job tests has a matrix of three Python versions")
    elif step == "7.14":
        text = _read(name)
        if "deploy-pages" in text:
            _say(False, "")
            return
        _write(name, text.replace("\njobs:\n", PERMISSIONS + "\njobs:\n", 1).rstrip("\n") + "\n" + PAGES_JOBS)
        _say(True, "permissions above jobs:, the jobs docs and deploy at the end")
    else:
        print(f"Step {step} has no change in tests.yml.")


# ============================================================================================ start of a notebook
def start(notebook: str) -> None:
    """The first cell of every notebook: are the tools there, and where is your repository?"""
    ok = True
    code, out = _call(["git", "--version"], where=ROOT)
    ok &= _line(code == 0, out.strip() or "git", "install git from git-scm.com, restart VS Code")
    code, out = _call(["pre-commit", "--version"], where=ROOT)
    ok &= _line(code == 0, out.strip() or "pre-commit",
                "python -m pip install -r requirements.txt, with the .venv kernel selected (top right)")
    print(f"Your repository: {REPO}" + ("" if REPO.is_dir() else " (made in step 7.1)"))
    first = {"7a": None, "7b": "7.8", "7c": "7.12"}[notebook]
    if first and not report(first).ready:
        print(f"[NOTE] Step {first} of the notebook before is not finished. To go on anyway, run:"
              f' T.catch_up_to("{first}")')
    if ok:
        print("Ready.")


def _line(ok: bool, what: str, hint: str) -> bool:
    print(f"[{'PASS' if ok else 'FAIL'}] {what}")
    if not ok:
        print(f"       Hint: {hint}")
    return ok
