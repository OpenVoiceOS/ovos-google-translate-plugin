# AGENTS.md

`ovos-google-translate-plugin` is an OpenVoiceOS plugin. It translates text and detects the language of a text with a web endpoint of Google Translate.

## Map

| Path | What it holds |
| :--- | :--- |
| `ovos_google_translate_plugin/__init__.py` | `google_tx` (the request), `GoogleLangDetectPlugin`, `GoogleTranslatePlugin` |
| `ovos_google_translate_plugin/version.py` | the version, written by the release workflows |
| `pyproject.toml` | dependencies and the two entry points |
| `test/test_translate.py` | tests of the two response shapes, with `google_tx` mocked |
| `docs/` | the user documentation and `check_examples.py` |
| `.github/workflows/` | calls to the reusable workflows of `OpenVoiceOS/gh-automations` |

## Test

`build-tests.yml` builds the package, installs the wheel and runs `test/` on each Python version that the file lists. A pull request that changes only documentation runs on the first version only. To run the same tests locally:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow . pytest
.venv/bin/python -m pytest test
```

## Lint

`lint.yml` runs `ruff check` and `actionlint`, and reports the results on the pull request. A `ruff` finding does not fail the job. An `actionlint` finding in a workflow file fails it.

```bash
ruff check .
actionlint -shellcheck= -pyflakes=
```

## Docs check

No workflow runs it. Run it after a change to the source, `pyproject.toml` or a page:

```bash
python3 docs/check_examples.py
```

## Rules

- `google_tx` gets two response shapes. An automatic source gives `[[translation, language]]`. An explicit source gives `[translation]`. The tests hold both shapes.
- Do not edit `version.py`. `release_workflow.yml` and `publish_stable.yml` write it.
- Open a pull request against `dev`. A merged pull request to `dev` publishes an alpha release, unless it changes only documentation.
- Documentation is the README, each Markdown file in the root or in `docs/`, and each figure in `docs/`. `CHANGELOG.md` and `docs/check_examples.py` are not documentation.
- Use a conventional title for a pull request. `conventional-label.yml` labels the pull request from it.
- `license_check.yml`, `pip_audit.yml`, `opm-check.yml` and `repo-health.yml` also run on a pull request.
