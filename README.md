# pubcheck

**Publication readiness checker for GitHub projects.**

A zero-dependency Python CLI that checks if a local project directory is ready for GitHub publication. Scans for common quality issues before you push.

## Why

Before publishing any open source project, you want to know: does it have a README? A LICENSE? Tests? Leftover TODOs? Empty directories? pubcheck answers all that in one command.

## Usage

```bash
# Check the current directory
python -m pubcheck

# Check a specific project
python -m pubcheck /path/to/project

# JSON output (for CI)
python -m pubcheck --json

# Quiet mode (exit code only)
python -m pubcheck --quiet
```

## Checks

| Check | What it looks for | Severity |
|-------|------------------|----------|
| README | README.md exists and is meaningful | error / warning |
| LICENSE | LICENSE file present | warning |
| .gitignore | .gitignore present | warning |
| tests | tests/ directory or test_*.py files | warning |
| empty_dirs | Directories with no files | warning |
| todos | TODO/FIXME/HACK markers in code | warning |
| large_files | Files over 1 MB | warning |
| import | Python package parses without syntax errors | info |

## Exit codes

- **0**: All error-level checks pass (warnings allowed)
- **1**: One or more error-level checks fail

## Requirements

Python 3.8+, no third-party dependencies.

## License

MIT
