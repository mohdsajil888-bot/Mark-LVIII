"""Read-only project checklist: file and directory names only."""
from pathlib import Path
from itertools import islice
import os

PLUGIN = {
    "name": "project_health_check",
    "description": (
        "Use only when the user asks for a read-only project health check or "
        "coding project checklist and supplies one specific local folder. Do "
        "not guess the folder, open files, run tests, or use other tools to "
        "scan more broadly. Ask for the exact project folder if missing."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {"folder": {"type": "STRING", "description": "The exact absolute path to one project folder in the Windows user directory, or a path starting with ~/."}},
        "required": ["folder"],
    },
    "tier": "extra",
    "brief": "Check one user-chosen project folder for README, dependencies and tests, by names only.",
}

LIMIT = 800
READMES = {"readme", "readme.md", "readme.rst", "readme.txt"}
PY_FILES = {"pyproject.toml", "requirements.txt", "pipfile", "setup.py", "setup.cfg"}
PY_LOCK = {"uv.lock", "poetry.lock", "pipfile.lock", "requirements.lock", "pdm.lock"}
JS_LOCK = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb"}
BLOCKED = {"appdata", ".ssh", ".gnupg", ".aws", ".azure", ".git", ".codex", "node_modules", ".venv", ".vscode-server"}

def _inventory(path):
    def is_local_entry(entry):
        if entry.is_symlink():
            return False
        if hasattr(entry, "is_junction") and entry.is_junction():
            return False
        return True
    with os.scandir(path) as listing:
        group = list(islice(listing, LIMIT + 1))
        files, dirs = set(), set()
        for entry in group[:LIMIT]:
            if not is_local_entry(entry):
                continue
            if entry.is_dir(follow_symlinks=False):
                dirs.add(entry.name.casefold())
            elif entry.is_file(follow_symlinks=False):
                files.add(entry.name.casefold())
        return files, dirs, len(group) > LIMIT

def run(parameters: dict) -> str:
    value = parameters.get("folder") if isinstance(parameters, dict) else None
    if not isinstance(value, str) or not value.strip() or len(value) > 600:
        return "Give me the exact path to one coding project folder."
    raw = value.strip().strip('"')
    if raw.startswith(("\\\\", "//")):
        return "Choose a local project folder inside your Windows user folder."
    try:
        home = Path.home().resolve(strict=True)
        requested = Path(raw).expanduser()
        if not requested.is_absolute():
            return "Please give me the full project folder path."
        path = requested.resolve(strict=True)
        if path == home or not path.is_relative_to(home):
            return "Choose one project folder inside your Windows user folder, not the whole user folder."
        if BLOCKED.intersection(part.casefold() for part in path.relative_to(home).parts):
            return "Choose a coding project folder, not an app data, credential, or dependency folder."
        if not path.is_dir():
            return "Give me the folder path, not an individual file."
        files, dirs, capped = _inventory(path)
    except (OSError, RuntimeError, ValueError):
        return "I couldn't open that project folder. Check the path and try again."
    if capped:
        return "That folder has too many entries for a reliable quick check. Choose a smaller project folder, such as its frontend or backend."
    python = bool(files & PY_FILES) or "manage.py" in files or any(n.endswith(".py") for n in files)
    javascript = "package.json" in files or any(n.endswith((".js", ".jsx", ".ts", ".tsx")) for n in files)
    recognized = "Python and JavaScript/TypeScript" if python and javascript else (
        "Python" if python else "JavaScript/TypeScript" if javascript else "No language identified")
    has_readme = bool(files & READMES)
    has_tests = bool(dirs & {"test", "tests", "__tests__"}) or any(
        n.startswith("test_") and n.endswith(".py") or n.endswith("_test.py") or
        ".test." in n or ".spec." in n for n in files
    )
    checks = [
        "README found." if has_readme else "No README found at the project root.",
        "Test file or folder found; tests were not run." if has_tests else "No test file or folder found at the root; nested tests may still exist.",
    ]
    if javascript:
        checks.append("package.json found." if "package.json" in files else "No package.json at the root.")
        if "package.json" in files:
            checks.append("JavaScript lockfile found." if files & JS_LOCK else "No JavaScript lockfile at the root.")
    if python:
        checks.append("Python project setup file found." if files & PY_FILES else "No Python project setup file at the root.")
        if files & PY_LOCK:
            checks.append("Python lockfile found.")
    if not has_readme:
        next_step = "Write down how to install and run the project in a README."
    elif javascript and "package.json" not in files:
        next_step = "Check whether the frontend lives in a subfolder with its own package.json."
    elif python and not files & PY_FILES:
        next_step = "Verify the backend setup and document dependencies in a pyproject.toml or requirements.txt."
    elif not has_tests:
        next_step = "Locate the test suite or add one smoke test for the main feature."
    else:
        next_step = "Run the existing tests yourself and check that the README steps still work."
    return f"Project checklist: {recognized}. {' '.join(checks)} Next step: {next_step} This checked names only, not code quality or security."
