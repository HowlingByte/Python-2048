# Contributing

Thanks for your interest in Python-2048! Bug reports, ideas and pull requests are welcome.

## Getting set up

Follow the [README](README.md#-prerequisites) to install the game, then install the development tools:

```sh
python -m pip install pytest flake8
```

## Making a change

1. Create a branch from `main` (fork the repository first if you don't have write access).
2. Make your change. Write the code, comments and docstrings in English, and the text shown to players in French.
3. Add or update tests in `tests/` when you change how the game behaves.
4. Run the same checks as GitHub Actions:

   ```sh
   python -m flake8 src tests --select=E9,F63,F7,F82 --show-source
   python -m pytest
   ```

5. Commit using the format below, then open a pull request to `main`.

## Commit messages

Write commit messages in English and follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<optional scope>): <description>

<optional body>

<optional footer>
```

| Type       | Use it for                                            |
| ---------- | ----------------------------------------------------- |
| `feat`     | A new feature                                         |
| `fix`      | A bug fix                                             |
| `docs`     | Documentation only                                    |
| `test`     | Adding or fixing tests                                |
| `refactor` | A code change that neither fixes a bug nor adds a feature |
| `perf`     | A performance improvement                             |
| `style`    | Formatting only, with no effect on behaviour          |
| `build`    | Dependencies, such as `requirements.txt`              |
| `ci`       | GitHub Actions                                        |
| `chore`    | Anything else that doesn't change the game or its tests |

* Use the imperative mood: "add", not "added" or "adds".
* Keep the first line short, in lower case after the colon, with no full stop.
* Use the body to explain why the change is needed, if it isn't obvious.
* Keep each commit to one topic.

For a breaking change, add `!` before the colon and describe it in a `BREAKING CHANGE:` footer.

Examples:

```
feat: add an undo button
fix(discord): keep the game running when Discord closes
docs: explain how to run the tests
```

```
feat!: store the high score in SQLite

BREAKING CHANGE: existing high_score.json files are no longer read.
```

## License

By contributing, you agree that your work is distributed under the project's [GPL-3.0 License](LICENSE).
