from pathlib import Path

from repo_health_check.scanner import scan_repository


def write(path: Path, content: str = "content") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_scan_scores_complete_repository(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Demo\n\nInstall\nUsage\nRoadmap\nLicense\n")
    write(tmp_path / "LICENSE")
    write(tmp_path / "CONTRIBUTING.md")
    write(tmp_path / "CODE_OF_CONDUCT.md")
    write(tmp_path / "SECURITY.md")
    write(tmp_path / "CHANGELOG.md")
    write(tmp_path / ".gitignore")
    write(tmp_path / "tests" / "test_demo.py")
    write(tmp_path / ".github" / "workflows" / "ci.yml")
    write(tmp_path / "pyproject.toml")

    report = scan_repository(tmp_path)

    assert report.score == 100
    assert report.recommendations == ()


def test_scan_recommends_missing_health_files(tmp_path: Path) -> None:
    write(tmp_path / "README.md", "# Demo\n\nUsage only\n")

    report = scan_repository(tmp_path)

    assert report.score < 50
    assert any("license" in item.lower() for item in report.recommendations)
    assert any(check.name == "README" and check.passed for check in report.checks)

