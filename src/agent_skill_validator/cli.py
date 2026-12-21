"""Validate agent skill packages.

A skill package is a directory containing a ``SKILL.md`` file with YAML-like
frontmatter (``name`` and ``description``) followed by instructions. This
tool checks the mistakes that most often break skill loading in practice:

* missing or malformed frontmatter
* missing ``name`` / ``description``
* non-kebab-case or duplicated skill names
* relative Markdown links that point at files that do not exist

It has no third-party dependencies and never executes skill content.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

KEBAB_CASE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


@dataclass
class Issue:
    path: str
    level: str  # "error" or "warning"
    message: str


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Return the frontmatter mapping, or None if there is no frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line and not line.startswith((" ", "\t")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip("'\"")
    return None  # opening --- without a closing ---


def check_skill_file(path: Path) -> tuple[list[Issue], str | None]:
    issues: list[Issue] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    frontmatter = parse_frontmatter(text)

    if frontmatter is None:
        issues.append(Issue(str(path), "error", "missing or unclosed frontmatter"))
        return issues, None

    name = frontmatter.get("name", "")
    if not name:
        issues.append(Issue(str(path), "error", "frontmatter is missing 'name'"))
    elif not KEBAB_CASE.match(name):
        issues.append(
            Issue(str(path), "error", f"name '{name}' is not kebab-case")
        )

    description = frontmatter.get("description", "")
    if not description:
        issues.append(
            Issue(str(path), "error", "frontmatter is missing 'description'")
        )
    elif len(description) < 20:
        issues.append(
            Issue(
                str(path),
                "warning",
                "description is very short; agents use it to decide when to load the skill",
            )
        )

    for target in MARKDOWN_LINK.findall(text):
        target = target.strip().split("#", 1)[0]
        if not target or "://" in target or target.startswith(("mailto:", "#")):
            continue
        if not (path.parent / target).exists():
            issues.append(
                Issue(str(path), "error", f"broken relative link: {target}")
            )

    return issues, name or None


def validate(root: Path) -> list[Issue]:
    skill_files = sorted(root.rglob("SKILL.md")) if root.is_dir() else [root]
    if not skill_files:
        return [Issue(str(root), "error", "no SKILL.md files found")]

    issues: list[Issue] = []
    seen_names: dict[str, Path] = {}
    for skill_file in skill_files:
        file_issues, name = check_skill_file(skill_file)
        issues.extend(file_issues)
        if name:
            if name in seen_names:
                issues.append(
                    Issue(
                        str(skill_file),
                        "error",
                        f"duplicate skill name '{name}' (also in {seen_names[name]})",
                    )
                )
            else:
                seen_names[name] = skill_file
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-skill-validator",
        description="Validate SKILL.md packages for AI agents.",
    )
    parser.add_argument("path", nargs="?", default=".", help="skill file or directory")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument(
        "--strict", action="store_true", help="treat warnings as failures"
    )
    args = parser.parse_args(argv)

    issues = validate(Path(args.path))
    errors = [i for i in issues if i.level == "error"]
    warnings = [i for i in issues if i.level == "warning"]

    if args.json:
        print(json.dumps([asdict(i) for i in issues], indent=2))
    else:
        for issue in issues:
            print(f"{issue.level.upper()}: {issue.path}: {issue.message}")
        print(f"{len(errors)} error(s), {len(warnings)} warning(s)")

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
