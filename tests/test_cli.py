from pathlib import Path

from repo_health_check.cli import main


def test_cli_json_output(tmp_path: Path, capsys) -> None:
    (tmp_path / "README.md").write_text("# Demo\n\nInstall\nUsage\nRoadmap\nLicense\n", encoding="utf-8")

    exit_code = main([str(tmp_path), "--format", "json"])
    output = capsys.readouterr().out

    assert exit_code == 0
    assert '"score"' in output
    assert '"checks"' in output


def test_cli_fail_under(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")

    assert main([str(tmp_path), "--fail-under", "90"]) == 2

