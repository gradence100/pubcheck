"""Core checking logic for project publication readiness."""

import ast
import os
import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class CheckResult:
    """Result of a single check."""
    name: str
    passed: bool
    message: str
    severity: str


@dataclass
class Report:
    """Complete check report for a project."""
    project_path: str
    results: List[CheckResult] = field(default_factory=list)

    def add(self, name, passed, message, severity="error"):
        self.results.append(CheckResult(name, passed, message, severity))

    @property
    def passed_count(self):
        return sum(1 for r in self.results if r.passed)

    @property
    def failed_count(self):
        return sum(1 for r in self.results if not r.passed)

    @property
    def is_ready(self):
        return all(r.passed for r in self.results if r.severity == "error")


README_MIN_LENGTH = 100
LARGE_FILE_THRESHOLD = 1_000_000
TODO_PATTERN = re.compile(r"(TODO|FIXME|HACK|XXX):?", re.IGNORECASE)


def check_readme(path):
    readme_path = os.path.join(path, "README.md")
    if not os.path.isfile(readme_path):
        return CheckResult("README", False, "README.md not found.", "error")
    try:
        with open(readme_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        if len(content.strip()) < README_MIN_LENGTH:
            return CheckResult("README", False,
                f"README.md is only {len(content.strip())} chars (min {README_MIN_LENGTH}).", "warning")
        return CheckResult("README", True, f"README.md found ({len(content.strip())} chars).", "info")
    except OSError as e:
        return CheckResult("README", False, f"Cannot read README.md: {e}", "error")


def check_license(path):
    for name in ("LICENSE", "LICENSE.txt", "LICENSE.md"):
        if os.path.isfile(os.path.join(path, name)):
            return CheckResult("LICENSE", True, f"{name} found.", "info")
    return CheckResult("LICENSE", False, "No LICENSE file found.", "warning")


def check_gitignore(path):
    if os.path.isfile(os.path.join(path, ".gitignore")):
        return CheckResult(".gitignore", True, ".gitignore found.", "info")
    return CheckResult(".gitignore", False, ".gitignore not found.", "warning")


def check_tests(path):
    test_dir = os.path.join(path, "tests")
    if os.path.isdir(test_dir):
        test_files = [f for f in os.listdir(test_dir) if f.startswith("test_") or f.endswith("_test.py")]
        if test_files:
            return CheckResult("tests", True, f"tests/ found with {len(test_files)} test file(s).", "info")
        else:
            return CheckResult("tests", False, "tests/ exists but empty.", "warning")
    root_tests = [f for f in os.listdir(path) if f.startswith("test_") and f.endswith(".py")]
    if root_tests:
        return CheckResult("tests", True, f"Found {len(root_tests)} test file(s) in root.", "info")
    return CheckResult("tests", False, "No tests found.", "warning")


def check_empty_dirs(path):
    empty = []
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        if not filenames and not dirnames:
            rel = os.path.relpath(dirpath, path)
            if rel != ".":
                empty.append(rel)
    if empty:
        return CheckResult("empty_dirs", False, "Empty dirs: " + ", ".join(empty), "warning")
    return CheckResult("empty_dirs", True, "No empty directories.", "info")


def check_todos(path):
    todos = []
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != "__pycache__"]
        for f in filenames:
            if f.endswith(".py"):
                full = os.path.join(dirpath, f)
                try:
                    with open(full, "r", encoding="utf-8", errors="replace") as fh:
                        for i, line in enumerate(fh, 1):
                            if TODO_PATTERN.search(line):
                                rel = os.path.relpath(full, path)
                                todos.append(f"{rel}:{i}")
                except OSError:
                    pass
    if todos:
        return CheckResult("todos", False, f"TODO/FIXME markers ({len(todos)}): " + "; ".join(todos[:10]), "warning")
    return CheckResult("todos", True, "No leftover TODO/FIXME markers.", "info")


def check_large_files(path):
    large = []
    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for f in filenames:
            full = os.path.join(dirpath, f)
            try:
                size = os.path.getsize(full)
                if size > LARGE_FILE_THRESHOLD:
                    rel = os.path.relpath(full, path)
                    large.append(f"{rel} ({size // 1024} KB)")
            except OSError:
                pass
    if large:
        return CheckResult("large_files", False, "Large files: " + "; ".join(large), "warning")
    return CheckResult("large_files", True, "No large files.", "info")


def check_import(path):
    for item in os.listdir(path):
        item_path = os.path.join(path, item)
        init_file = os.path.join(item_path, "__init__.py")
        if os.path.isdir(item_path) and os.path.isfile(init_file):
            try:
                with open(init_file, "r", encoding="utf-8", errors="replace") as f:
                    ast.parse(f.read(), filename=init_file)
                return CheckResult("import", True, f"Package '{item}' parses clean.", "info")
            except SyntaxError as e:
                return CheckResult("import", False, f"Syntax error in {item}/__init__.py: {e}", "error")
    return CheckResult("import", True, "No Python package to check.", "info")


def run_all(path):
    report = Report(project_path=os.path.abspath(path))
    for check_fn in [check_readme, check_license, check_gitignore, check_tests,
                     check_empty_dirs, check_todos, check_large_files, check_import]:
        res = check_fn(path)
        report.add(res.name, res.passed, res.message, res.severity)
    return report
