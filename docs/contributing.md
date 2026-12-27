---
icon: lucide/code-xml
description: Set up the project, run tests and contribute changes.
---

# Contributing

Bug reports, ideas and pull requests are welcome.

## Development setup

Follow the [source installation](get-started.md#install-from-source), then install the development tools:

```sh
python -m pip install pytest flake8
```

## Make a change

1. Create a branch from `main`.
2. Make the change in English.
3. Add or update tests in `tests/` when game behaviour changes.
4. Run the blocking lint check:

   ```sh
   python -m flake8 src tests --select=E9,F63,F7,F82 --show-source
   ```

5. Run the test suite:

   ```sh
   python -m pytest
   ```

The window smoke test opens a real window. On Linux without a display, run:

```sh
xvfb-run -a python -m pytest
```

## Commit messages

Use the [Conventional Commits](https://www.conventionalcommits.org/) format:

```text
<type>(<optional scope>): <description>
```

Common types include `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `style`, `build`, `ci` and `chore`. Use the imperative mood and keep the description short.

## Build an executable

Install PyInstaller and build for the current system:

```sh
python -m pip install pyinstaller
pyinstaller Python-2048.spec
```

The executable is written to `dist/`.
