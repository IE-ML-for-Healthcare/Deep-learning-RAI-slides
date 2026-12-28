#!/usr/bin/env python3
"""Copy the shared template files into this course repository.

Run it in the course repository, never in the template:

    python scripts/sync_template.py <template path> --check   # list differences, exit 1 when any
    python scripts/sync_template.py <template path>           # update the shared files

The Course Profile in AGENTS.md stays as the course wrote it. deck.config.json, slides, media, the
roadmap, groups.csv, download exceptions, README.md and scripts/course_checks.py are never touched.
A course with "runtime": "v4" in deck.config.json keeps its own stylesheet, scripts and local guides,
and receives only the marked refined blocks of the stylesheet and the gallery.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = (
    "AGENTS.md", "CLAUDE.md", "GEMINI.md", "agent-handoff/README.md", ".gitattributes", ".githooks/commit-msg", ".githooks/pre-commit",
    ".github/workflows/qa.yml", ".vscode/tasks.json", "environment.yml", "requirements-qa.txt", "slide-aliases.js",
    "instructions/asset_sourcing.md", "instructions/browser_qa.md", "instructions/collaboration_workflow.md",
    "instructions/git_multi_agent.md", "instructions/ie_slide_examples.md", "instructions/layout_playbook.md",
    "instructions/new_ai_session_kickoff.md", "instructions/planner_project_instructions.md",
    "instructions/port_back_template_improvements.md", "instructions/release_pipeline.md",
    "instructions/review_checklist.md", "instructions/slide_rules.md", "instructions/task_prompt_patterns.md",
    "scripts/check_browser_qa.py", "scripts/check_commit_scope.py", "scripts/check_deck.py", "scripts/check_svg.py",
    "scripts/code_figure.py", "scripts/download_controls.py", "scripts/qa_common.py", "scripts/release_pdf.py",
    "scripts/release_slice.py", "scripts/setup_browser_qa.sh", "scripts/setup_offline_cdn.sh", "scripts/slide_at.py",
    "scripts/sync_downloads.py", "scripts/sync_group_roster.py", "scripts/sync_template.py",
    "scripts/validate_changes.py", "tests/test_browser_qa.py", "tests/test_code_figure.py",
    "tests/test_commit_scope.py", "tests/test_design_guidance.py", "tests/test_download_controls.py",
    "tests/test_release_slice.py", "tests/test_slide_at.py", "tests/test_sync_template.py", "tests/test_tools.py",
    "tests/test_validate_changes.py",
)
# The current runtime. A v4 course has its own versions of these.
RUNTIME = (
    ".github/workflows/release-slides.yml", "ie-components.js", "ie-reveal-fit.js", "ie-scitech-reveal.css",
    "slide_patterns.html", "instructions/group_picker.md", "tests/test_template_standards.py",
)
ASSETS = ("media/placeholders/placeholder-chart.png",)  # used by the refined patterns
PROFILE = re.compile(r"^## Course Profile\n.*?(?=^## )", re.M | re.S)
ROSTER = re.compile(r"<!-- GROUP ROSTER DATA START -->.*?<!-- GROUP ROSTER DATA END -->", re.S)
BLOCKS = {
    "ie-scitech-reveal.css": [re.compile(r"/\* =+\n   REFINED STYLE START.*?/\* REFINED STYLE END \*/", re.S)],
    "slide_patterns.html": [
        re.compile(r"/\* REFINED GALLERY STYLE START.*?/\* REFINED GALLERY STYLE END \*/", re.S),
        re.compile(r"<!-- REFINED PATTERNS START.*?<!-- REFINED PATTERNS END -->", re.S)],
}


def swap(pattern: re.Pattern, source: str, target: str, name: str) -> str:
    """Put the source's block where the target keeps its own, failing when either is missing."""
    ours, theirs = pattern.search(source), pattern.search(target)
    if not ours or not theirs:
        raise ValueError(f"{name}: marked block not found in the {'template' if not ours else 'course'}")
    return target[:theirs.start()] + ours.group(0) + target[theirs.end():]


def merged(name: str, template: str, course: str | None, v4: bool) -> str:
    if course is None:
        return template
    if name == "AGENTS.md" and PROFILE.search(course):
        return swap(PROFILE, course, template, name)
    if v4 and name in BLOCKS:
        for pattern in BLOCKS[name]:
            course = swap(pattern, template, course, name)
        return course
    if name == "slide_patterns.html" and ROSTER.search(course) and ROSTER.search(template):
        return swap(ROSTER, course, template, name)
    return template


def plan(template: Path, course: Path) -> list[tuple[Path, bytes]]:
    """Return every shared file whose text would change, keeping the course's line endings."""
    config = course / "deck.config.json"
    v4 = config.is_file() and json.loads(config.read_text(encoding="utf-8")).get("runtime") == "v4"
    changes = []
    for name in SHARED + (tuple(BLOCKS) if v4 else RUNTIME):
        source, target = template / name, course / name
        raw = target.read_bytes() if target.is_file() else None
        old = raw.decode("utf-8").replace("\r\n", "\n") if raw is not None else None
        new = merged(name, source.read_bytes().decode("utf-8").replace("\r\n", "\n"), old, v4)
        if new != old:
            crlf = raw is not None and b"\r\n" in raw
            changes.append((target, new.replace("\n", "\r\n").encode("utf-8") if crlf else new.encode("utf-8")))
    for name in ASSETS:
        if not (course / name).is_file():
            changes.append((course / name, (template / name).read_bytes()))
    return changes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("template", type=Path, help="path of the template repository")
    parser.add_argument("--check", action="store_true", help="report differences without writing")
    args = parser.parse_args()
    template = args.template.resolve()
    if template == ROOT or not (template / "scripts" / "sync_template.py").is_file():
        print("ERROR give the path of the template repository, and run this from a course repository")
        return 1
    try:
        changes = plan(template, ROOT)
    except ValueError as exc:
        print(f"ERROR {exc}")
        return 1
    for target, content in changes:
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        print(f"{'differs' if args.check else 'updated'}  {target.relative_to(ROOT).as_posix()}")
    print(f"{len(changes)} shared file(s) {'differ from' if args.check else 'updated from'} the template")
    return 1 if args.check and changes else 0


if __name__ == "__main__":
    sys.exit(main())
