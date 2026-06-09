from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .scanner import HealthReport, scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-health-check",
        description="Score an open source repository for basic maintenance health signals.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Repository path to scan. Defaults to the current directory.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json", "markdown"),
        default="text",
        help="Output format.",
    )
    parser.add_argument(
        "--fail-under",
        type=int,
        metavar="SCORE",
        help="Exit with status 2 when the score is below this value.",
    )
    return parser


def render_text(report: HealthReport) -> str:
    lines = [
        f"Repository: {report.path}",
        f"Score: {report.score}/100",
        "",
        "Checks:",
    ]
    for check in report.checks:
        mark = "PASS" if check.passed else "MISS"
        lines.append(f"- {mark} {check.name}: {check.message}")

    if report.recommendations:
        lines.extend(["", "Recommended next steps:"])
        for item in report.recommendations:
            lines.append(f"- {item}")

    return "\n".join(lines)


def render_markdown(report: HealthReport) -> str:
    lines = [
        "# Repository Health Report",
        "",
        f"- Repository: `{report.path}`",
        f"- Score: **{report.score}/100**",
        "",
        "| Check | Status | Details |",
        "| --- | --- | --- |",
    ]
    for check in report.checks:
        status = "Pass" if check.passed else "Missing"
        lines.append(f"| {check.name} | {status} | {check.message} |")

    if report.recommendations:
        lines.extend(["", "## Recommended Next Steps", ""])
        for item in report.recommendations:
            lines.append(f"- {item}")

    return "\n".join(lines)


def render_json(report: HealthReport) -> str:
    return json.dumps(report.to_dict(), indent=2)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    report = scan_repository(Path(args.path))

    if args.format == "json":
        output = render_json(report)
    elif args.format == "markdown":
        output = render_markdown(report)
    else:
        output = render_text(report)

    print(output)

    if args.fail_under is not None and report.score < args.fail_under:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

