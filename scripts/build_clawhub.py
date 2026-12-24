#!/usr/bin/env python3
"""Build and validate a self-contained ClawHub package using only the stdlib."""

import argparse
import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO_ROOT / "build" / "clawhub"
API_KEY_PATTERN = re.compile(r"al_[A-Za-z0-9_-]{20,}")
ABSOLUTE_PATH_PATTERNS = ("/Users/", "/Volumes/", "/tmp/")
REFERENCE_PATTERN = re.compile(r"\./(?:scripts|skills|presets|configs)/[A-Za-z0-9_./-]+")
IGNORED = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")

OPENCLAW_METADATA = """metadata:
  openclaw:
    requires:
      bins:
        - python3
      env:
        - ALPHALOOM_API_KEY
"""

RUNTIME_GUIDANCE = """## OpenClaw / Local Runtime

In OpenClaw or another MCP-capable local environment, prefer the `alphaloom` MCP tools exposed by `https://www.alphaloomlab.com/api/mcp`. When no MCP client is available, use the bundled zero-dependency client as the fallback:

```bash
export ALPHALOOM_API_KEY="al_xxx"
python3 ./scripts/alphaloom_client.py manifest
python3 ./scripts/alphaloom_client.py list --with-schema
python3 ./scripts/alphaloom_client.py call market_overview '{}'
```

"""


def rewrite_skill(source):
    text = source.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("Root SKILL.md has no YAML frontmatter")
    closing = text.find("\n---\n", 4)
    if closing < 0:
        raise ValueError("Root SKILL.md frontmatter is not closed")

    frontmatter = text[4:closing]
    body = text[closing + 5:]
    lines = frontmatter.splitlines()
    if any(line.startswith("metadata:") for line in lines):
        raise ValueError("Root SKILL.md already contains metadata; merge OpenClaw requirements explicitly")

    rewritten_lines = []
    has_name = False
    has_description = False
    for line in lines:
        if line.startswith("name:"):
            line = "name: alphaloom-a-share"
            has_name = True
        elif line.startswith("description:"):
            has_description = True
        rewritten_lines.append(line)
    if not has_name or not has_description:
        raise ValueError("Root SKILL.md frontmatter requires name and description")

    rewritten_lines.append(OPENCLAW_METADATA.rstrip())
    frontmatter = "\n".join(rewritten_lines)
    body = re.sub(
        r"(?<![\w./-])(?:scripts|skills|presets|configs)/",
        lambda match: "./" + match.group(0),
        body,
    )
    body = body.replace("## Connection Options\n", RUNTIME_GUIDANCE + "## Connection Options\n", 1)
    return "---\n" + frontmatter + "\n---\n" + body


def prepare_output(out):
    resolved = out.expanduser().resolve()
    if resolved == REPO_ROOT or resolved in REPO_ROOT.parents:
        raise ValueError("Output directory must not be the repository root or its parent")
    if resolved.exists():
        if not resolved.is_dir():
            raise ValueError("Output path exists and is not a directory: %s" % resolved)
        if any(resolved.iterdir()) and not (resolved / "SKILL.md").is_file():
            raise ValueError("Refusing to replace a non-build directory: %s" % resolved)
        shutil.rmtree(resolved)
    resolved.mkdir(parents=True)
    return resolved


def build_package(out):
    out = prepare_output(out)
    (out / "SKILL.md").write_text(rewrite_skill(REPO_ROOT / "SKILL.md"), encoding="utf-8")
    (out / "scripts").mkdir()
    shutil.copy2(REPO_ROOT / "scripts" / "alphaloom_client.py", out / "scripts" / "alphaloom_client.py")
    shutil.copytree(REPO_ROOT / "skills", out / "skills", ignore=IGNORED)
    shutil.copytree(REPO_ROOT / "presets", out / "presets", ignore=IGNORED)
    shutil.copytree(REPO_ROOT / "configs", out / "configs", ignore=IGNORED)
    return out


def iter_package_files(out):
    for path in sorted(out.rglob("*")):
        if path.is_file():
            yield path


def validate_package(out):
    errors = []
    skill_path = out / "SKILL.md"
    if not skill_path.is_file():
        raise ValueError("Built package has no SKILL.md")
    text = skill_path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        errors.append("SKILL.md frontmatter is missing or unclosed")
        frontmatter = ""
    else:
        frontmatter = text.split("\n---\n", 1)[0]
    for required in (
        "name: alphaloom-a-share",
        "description:",
        "metadata:\n  openclaw:\n    requires:\n      bins:\n        - python3\n      env:\n        - ALPHALOOM_API_KEY",
    ):
        if required not in frontmatter:
            errors.append("Missing frontmatter requirement: %s" % required.splitlines()[0])

    references = sorted(set(REFERENCE_PATTERN.findall(text)))
    for reference in references:
        if not (out / reference[2:]).exists():
            errors.append("Missing package-relative reference: %s" % reference)

    atomic_skills = sorted((out / "skills").glob("*/SKILL.md"))
    general_presets = sorted(path for path in (out / "presets").glob("*.md") if path.name != "README.md")
    dsh_presets = sorted((out / "presets" / "dsh").glob("*.md"))
    if len(atomic_skills) != 5:
        errors.append("Expected 5 atomic skills, found %d" % len(atomic_skills))
    if len(general_presets) != 12 or len(dsh_presets) != 12:
        errors.append("Expected 12 general and 12 DSH presets, found %d and %d" % (len(general_presets), len(dsh_presets)))

    absolute_matches = 0
    key_matches = 0
    for path in iter_package_files(out):
        content = path.read_text(encoding="utf-8")
        for pattern in ABSOLUTE_PATH_PATTERNS:
            count = content.count(pattern)
            absolute_matches += count
            if count:
                errors.append("Local absolute path %s found in %s" % (pattern, path.relative_to(out)))
        found_keys = API_KEY_PATTERN.findall(content)
        key_matches += len(found_keys)
        if found_keys:
            errors.append("API-key-shaped string found in %s" % path.relative_to(out))

    if errors:
        raise ValueError("Package validation failed:\n- " + "\n- ".join(errors))
    return {
        "files": sum(1 for _ in iter_package_files(out)),
        "skills": len(atomic_skills),
        "presets": len(general_presets) + len(dsh_presets),
        "references": len(references),
        "absolute_matches": absolute_matches,
        "key_matches": key_matches,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output directory (default: build/clawhub/)")
    args = parser.parse_args()
    try:
        out = build_package(args.out)
        summary = validate_package(out)
    except (OSError, ValueError) as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1
    print("ClawHub package built: %s" % out)
    print(
        "Validation passed: %(files)d files, %(skills)d atomic skills, %(presets)d presets, "
        "%(references)d relative references, %(absolute_matches)d local absolute paths, "
        "%(key_matches)d API-key-shaped strings." % summary
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
