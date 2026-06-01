"""Command-line interface for pubcheck."""

import argparse
import sys
import os as osmod

from .checker import run_all


def format_report(report):
    """Format check report as human-readable text."""
    sep = "=" * 55
    lines = []
    lines.append(sep)
    lines.append("  pubcheck - Publication Readiness Report")
    lines.append(sep)
    lines.append(f"  Project: {report.project_path}")
    lines.append("")

    severity_order = {"error": 0, "warning": 1, "info": 2}
    sorted_results = sorted(report.results, key=lambda r: (severity_order.get(r.severity, 99), r.name))

    for r in sorted_results:
        if r.severity == "error":
            icon = "X"
        elif r.severity == "warning":
            icon = "!"
        else:
            icon = "v"
        lines.append(f"  [{icon}] {r.name}: {r.message}")

    lines.append("")
    dash = "-" * 55
    lines.append(dash)
    ready_str = "YES" if report.is_ready else "NO"
    lines.append(f"  Passed: {report.passed_count}/{len(report.results)}  "
                 f"Ready: {ready_str}")
    lines.append(dash)
    return chr(10).join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Check if a project directory is ready for GitHub publication.")
    parser.add_argument(
        "directory", nargs="?", default=".",
        help="Project directory to check (default: current directory)")
    parser.add_argument(
        "--json", action="store_true",
        help="Output results as JSON")
    parser.add_argument(
        "--quiet", action="store_true",
        help="Suppress output, use exit code only")
    parser.add_argument(
        "--version", action="store_true",
        help="Show version and exit")

    args = parser.parse_args()

    if args.version:
        from . import __version__
        print(f"pubcheck v{__version__}")
        return

    report = run_all(args.directory)

    if args.json:
        import json
        data = {
            "project_path": report.project_path,
            "is_ready": report.is_ready,
            "passed": report.passed_count,
            "total": len(report.results),
            "results": [
                {"name": r.name, "passed": r.passed,
                 "message": r.message, "severity": r.severity}
                for r in report.results
            ]
        }
        print(json.dumps(data, indent=2, ensure_ascii=False))
    elif not args.quiet:
        print(format_report(report))

    sys.exit(0 if report.is_ready else 1)


if __name__ == "__main__":
    main()
