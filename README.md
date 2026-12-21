# agent-skill-validator

A tiny, dependency-free validator for AI agent **skill packages** — directories
containing a `SKILL.md` file with `name` / `description` frontmatter.

Skill libraries grow fast, and the failures are boring: a missing frontmatter
field, a name that is not kebab-case, two skills claiming the same name, or a
reference link pointing at a file that was renamed months ago. Agents then
silently skip or mis-load the skill. This tool catches those problems in CI
before they ship.

## Install

```bash
pip install .
```

Or run it without installing:

```bash
PYTHONPATH=src python -m agent_skill_validator.cli path/to/skills
```

## Usage

```bash
# Validate every SKILL.md under a directory
agent-skill-validator path/to/skills

# Machine-readable output for CI
agent-skill-validator path/to/skills --json

# Fail on warnings too
agent-skill-validator path/to/skills --strict
```

Exit code is `1` when errors are found (or warnings, with `--strict`),
otherwise `0`.

## What it checks

| Check | Level |
| --- | --- |
| Frontmatter missing or unclosed | error |
| `name` missing or not kebab-case | error |
| `description` missing | error |
| `description` under 20 characters | warning |
| Duplicate skill names in one tree | error |
| Broken relative Markdown links | error |

The validator only reads files. It never executes skill content, so it is
safe to run on untrusted skill packages.

## Example

[`examples/good-skill/`](examples/good-skill/SKILL.md) is a minimal
well-formed package:

```bash
agent-skill-validator examples
# 0 error(s), 0 warning(s)
```

## Development

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
