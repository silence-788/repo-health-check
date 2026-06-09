# repo-health-check

`repo-health-check` is a small command line tool that scores an open source
repository for practical maintenance signals: README quality, license,
contribution guide, security policy, tests, CI, changelog, and project metadata.

The goal is to help maintainers spot the small missing pieces that make a
project easier to trust, contribute to, and reuse.

## Install

From a local checkout:

```bash
python -m pip install -e .
```

For development and tests:

```bash
python -m pip install -e .
python -m pip install pytest
```

## Usage

Scan the current repository:

```bash
repo-health-check
```

Scan another path:

```bash
repo-health-check /path/to/project
```

Return JSON for automation:

```bash
repo-health-check --format json
```

Return Markdown for issue comments or pull request summaries:

```bash
repo-health-check --format markdown
```

Fail a CI job when a repository score is too low:

```bash
repo-health-check --fail-under 80
```

## Example

```text
Repository: /workspace/example
Score: 76/100

Checks:
- PASS README: Found README.md.
- PASS License: Found LICENSE.
- MISS Security policy: Missing one of: SECURITY.md, .github/SECURITY.md.

Recommended next steps:
- Add SECURITY.md with responsible disclosure guidance.
```

## Roadmap

- Add rule configuration through a `.repo-health-check.yml` file.
- Add optional GitHub API checks for issue templates and recent release activity.
- Add richer Markdown reports for maintainers.
- Publish the package to PyPI after the CLI stabilizes.

## Contributing

Contributions are welcome. Please see `CONTRIBUTING.md` for local setup,
testing, and pull request guidelines.

## License

This project is licensed under the MIT License.

