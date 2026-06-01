"""Tests for pubcheck."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pubcheck.checker import (
    check_readme, check_license, check_gitignore, check_tests,
    check_empty_dirs, check_todos, check_large_files, check_import,
    run_all, Report, README_MIN_LENGTH
)


class TestChecks(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir)

    def _touch(self, path, content=""):
        full = os.path.join(self.tmpdir, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(content)
        return full

    def test_readme_missing(self):
        r = check_readme(self.tmpdir)
        self.assertFalse(r.passed)
        self.assertEqual(r.severity, "error")

    def test_readme_short(self):
        self._touch("README.md", "hi")
        r = check_readme(self.tmpdir)
        self.assertFalse(r.passed)
        self.assertEqual(r.severity, "warning")

    def test_readme_ok(self):
        content = "x" * (README_MIN_LENGTH + 10)
        self._touch("README.md", content)
        r = check_readme(self.tmpdir)
        self.assertTrue(r.passed)

    def test_license_missing(self):
        r = check_license(self.tmpdir)
        self.assertFalse(r.passed)
        self.assertEqual(r.severity, "warning")

    def test_license_found(self):
        self._touch("LICENSE", "MIT License")
        r = check_license(self.tmpdir)
        self.assertTrue(r.passed)

    def test_gitignore_missing(self):
        r = check_gitignore(self.tmpdir)
        self.assertFalse(r.passed)

    def test_gitignore_found(self):
        self._touch(".gitignore", "*.pyc")
        r = check_gitignore(self.tmpdir)
        self.assertTrue(r.passed)

    def test_tests_missing(self):
        r = check_tests(self.tmpdir)
        self.assertFalse(r.passed)

    def test_tests_dir_with_files(self):
        os.makedirs(os.path.join(self.tmpdir, "tests"))
        self._touch("tests/test_foo.py", "def test_foo(): pass")
        r = check_tests(self.tmpdir)
        self.assertTrue(r.passed)

    def test_tests_dir_empty(self):
        os.makedirs(os.path.join(self.tmpdir, "tests"))
        r = check_tests(self.tmpdir)
        self.assertFalse(r.passed)
        self.assertEqual(r.severity, "warning")

    def test_empty_dirs_none(self):
        self._touch("some_file.txt")
        r = check_empty_dirs(self.tmpdir)
        self.assertTrue(r.passed)

    def test_empty_dirs_found(self):
        os.makedirs(os.path.join(self.tmpdir, "empty_sub"))
        r = check_empty_dirs(self.tmpdir)
        self.assertFalse(r.passed)

    def test_todos_clean(self):
        self._touch("foo.py", "x = 1")
        r = check_todos(self.tmpdir)
        self.assertTrue(r.passed)

    def test_todos_found(self):
        self._touch("foo.py", "# TODO: fix this")
        r = check_todos(self.tmpdir)
        self.assertFalse(r.passed)

    def test_large_files_none(self):
        self._touch("small.txt", "a" * 100)
        r = check_large_files(self.tmpdir)
        self.assertTrue(r.passed)

    def test_import_ok(self):
        pkg = os.path.join(self.tmpdir, "mypkg")
        os.makedirs(pkg)
        with open(os.path.join(pkg, "__init__.py"), "w") as f:
            f.write("x = 1")
        r = check_import(self.tmpdir)
        self.assertTrue(r.passed)

    def test_import_syntax_error(self):
        pkg = os.path.join(self.tmpdir, "badpkg")
        os.makedirs(pkg)
        with open(os.path.join(pkg, "__init__.py"), "w") as f:
            f.write("def invalid syntax here")
        r = check_import(self.tmpdir)
        self.assertFalse(r.passed)
        self.assertEqual(r.severity, "error")

    def test_report_aggregation(self):
        r = run_all(self.tmpdir)
        self.assertIsInstance(r, Report)
        self.assertEqual(len(r.results), 8)

    def test_report_is_ready_false_when_errors(self):
        r = run_all(self.tmpdir)
        self.assertFalse(r.is_ready)

    def test_report_is_ready_true(self):
        self._touch("README.md", "x" * (README_MIN_LENGTH + 10))
        self._touch("LICENSE", "MIT")
        self._touch(".gitignore", "*.pyc")
        self._touch("test_foo.py", "def test(): pass")
        self._touch("foo.py", "x = 1")
        r = run_all(self.tmpdir)
        self.assertTrue(r.is_ready)


if __name__ == "__main__":
    unittest.main()
