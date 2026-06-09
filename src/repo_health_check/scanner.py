from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    weight: int
    message: str
    recommendation: str | None = None

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "passed": self.passed,
            "weight": self.weight,
            "message": self.message,
            "recommendation": self.recommendation,
        }


@dataclass(frozen=True)
class HealthReport:
    path: str
    score: int
    checks: tuple[CheckResult, ...]
    recommendations: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "path": self.path,
            "score": self.score,
            "checks": [check.to_dict() for check in self.checks],
            "recommendations": list(self.recommendations),
        }


def scan_repository(path: Path) -> HealthReport:
    root = path.expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Repository path does not exist or is not a directory: {root}")

    checks = (
        _file_check(root, "README", ("README.md", "README.rst", "README.txt"), 20, "Add a README with install, usage, and project status."),
        _file_check(root, "License", ("LICENSE", "LICENSE.md", "COPYING"), 15, "Add an open source license so users know their rights."),
        _file_check(root, "Contributing guide", ("CONTRIBUTING.md", ".github/CONTRIBUTING.md"), 10, "Add CONTRIBUTING.md with setup and contribution steps."),
        _file_check(root, "Code of conduct", ("CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"), 8, "Add a code of conduct for community expectations."),
        _file_check(root, "Security policy", ("SECURITY.md", ".github/SECURITY.md"), 8, "Add SECURITY.md with responsible disclosure guidance."),
        _file_check(root, "Changelog", ("CHANGELOG.md", "HISTORY.md"), 7, "Add CHANGELOG.md to track releases."),
        _file_check(root, "Git ignore rules", (".gitignore",), 5, "Add .gitignore for generated files and local tooling."),
        _directory_check(root, "Tests", ("tests", "test"), 10, "Add tests for core behavior."),
        _directory_check(root, "Continuous integration", (".github/workflows", ".gitlab-ci.yml"), 10, "Add CI to run tests on every change."),
        _metadata_check(root),
        _content_check(root),
    )

    total_weight = sum(check.weight for check in checks)
    earned = sum(check.weight for check in checks if check.passed)
    score = round((earned / total_weight) * 100)
    recommendations = tuple(
        check.recommendation for check in checks if not check.passed and check.recommendation
    )

    return HealthReport(str(root), score, checks, recommendations)


def _file_check(
    root: Path,
    name: str,
    candidates: tuple[str, ...],
    weight: int,
    recommendation: str,
) -> CheckResult:
    found = _first_existing(root, candidates)
    if found:
        return CheckResult(name, True, weight, f"Found {found}.")
    return CheckResult(name, False, weight, f"Missing one of: {', '.join(candidates)}.", recommendation)


def _directory_check(
    root: Path,
    name: str,
    candidates: tuple[str, ...],
    weight: int,
    recommendation: str,
) -> CheckResult:
    found = _first_existing(root, candidates)
    if found:
        return CheckResult(name, True, weight, f"Found {found}.")
    return CheckResult(name, False, weight, f"Missing one of: {', '.join(candidates)}.", recommendation)


def _metadata_check(root: Path) -> CheckResult:
    candidates = ("pyproject.toml", "package.json", "Cargo.toml", "go.mod", "pom.xml")
    found = _first_existing(root, candidates)
    if found:
        return CheckResult("Project metadata", True, 4, f"Found {found}.")
    return CheckResult(
        "Project metadata",
        False,
        4,
        f"Missing one of: {', '.join(candidates)}.",
        "Add language-specific package metadata.",
    )


def _content_check(root: Path) -> CheckResult:
    readme = _first_existing(root, ("README.md", "README.rst", "README.txt"))
    if not readme:
        return CheckResult("README depth", False, 3, "README is missing.", "Document purpose, installation, usage, and roadmap.")

    text = (root / readme).read_text(encoding="utf-8", errors="ignore").lower()
    expected_terms = ("install", "usage", "roadmap", "license")
    missing = [term for term in expected_terms if term not in text]
    if not missing:
        return CheckResult("README depth", True, 3, "README covers install, usage, roadmap, and license.")
    return CheckResult(
        "README depth",
        False,
        3,
        f"README is missing these sections or terms: {', '.join(missing)}.",
        "Expand the README with practical setup, examples, roadmap, and license information.",
    )


def _first_existing(root: Path, candidates: tuple[str, ...]) -> str | None:
    for candidate in candidates:
        if (root / candidate).exists():
            return candidate
    return None

