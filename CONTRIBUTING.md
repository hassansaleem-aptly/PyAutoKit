# Contributing to PyAutoKit

Thank you for your interest in contributing!
**Author / Maintainer:** Hassan Saleem — [github.com/hassansaleem-aptly](https://github.com/hassansaleem-aptly)

---

## How to Contribute

- **Bug reports** → [Open an issue](.github/ISSUE_TEMPLATE/bug_report.md)
- **Feature requests** → [Open an issue](.github/ISSUE_TEMPLATE/feature_request.md)
- **Pull requests** → Fork → branch → PR against `main`

---

## Development Setup

```bash
git clone https://github.com/hassansaleem-aptly/PyAutoKit.git
cd PyAutoKit
pip install -e ".[dev]"
pre-commit install
```

---

## Code Style

- **ruff** for linting and import sorting
- **mypy** for type checking (strict mode)
- Line length: 88

```bash
make lint       # check
make format     # auto-fix
make typecheck  # mypy
```

---

## Running Tests

```bash
make test       # all tests — zero network calls
make test-cov   # with coverage report
```

---

## Adding a New Module

1. Create `src/pyautokit/your_module/` with `__init__.py` and your logic file
2. Add a CLI sub-command in `src/pyautokit/cli.py`
3. Add an API router in `src/pyautokit/api/routers/your_module.py`
4. Register the router in `src/pyautokit/api/app.py`
5. Add tests in `tests/test_your_module.py`
6. Add a scheduler action in `src/pyautokit/scheduler/runner.py`
7. Update `README.md` and `CHANGELOG.md`

---

## Commit Style

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add WhatsApp poster module
fix: handle IMAP SSL timeout gracefully
docs: add deployment guide
test: add scheduler trigger tests
```
