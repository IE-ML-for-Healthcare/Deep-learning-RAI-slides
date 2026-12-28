#!/usr/bin/env python3
"""Check a change locally in seconds; run the full regression only on request.

    python scripts/validate_changes.py                 # only what changed since the last pass
    python scripts/validate_changes.py --slides <ids>   # also check these slides
    python scripts/validate_changes.py --base main     # the changes of a whole branch
    python scripts/validate_changes.py --full          # every slide, the gallery and all tests
    python scripts/validate_changes.py --plan          # inspect selection without running

A local run never scans the whole deck. When a shared file changed, it checks a few slides that use the
changed classes and reports that a full check is due. A passing run is remembered in tmp/validation/state/
until the next commit, so later runs skip what already passed.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from hashlib import sha256
from html import unescape
import json
import os
import posixpath
from pathlib import Path
import re
import subprocess
import shutil
import sys
import time
from urllib.parse import unquote, urlsplit

from check_commit_scope import CSS_ID_RE, STYLE_RE, css_rules, split_top_level
from qa_common import ROOT

TOKENS = re.compile(r"<!--.*?-->|<script\b.*?</script\s*>|<style\b.*?</style\s*>|<(/?)section\b([^>]*)>", re.I | re.S)
ID = re.compile(r'''\bid\s*=\s*["']([^"']+)["']''', re.I)
ATTR = re.compile(r'''\b(?:src|href|poster|data-src|data-background(?:-(?:image|video|iframe))?|data-download-source)\s*=\s*["']([^"']+)["']''', re.I)
URL = re.compile(r'''url\(\s*["']?([^\s)'" ]+)["']?\s*\)''', re.I)
SHARED = {"scripts/download_controls.py", "download-exceptions.json", "ie-scitech-reveal.css", "ie-reveal-fit.js", "slide-aliases.js", "deck.config.json",
          "requirements-qa.txt", "environment.yml", "scripts/qa_common.py", "scripts/check_browser_qa.py"}
SAMPLE = 6  # slides checked locally when a shared rule changes
SHARDS = max(1, min(4, (os.cpu_count() or 1) // 4))  # browsers used by a full check
TESTS = {"scripts/download_controls.py": ["test_download_controls"], "download-exceptions.json": ["test_download_controls"], "scripts/check_deck.py": ["test_tools", "test_design_guidance"], "scripts/sync_downloads.py": ["test_tools"],
         "scripts/check_commit_scope.py": ["test_commit_scope", "test_validate_changes"],
         "scripts/check_browser_qa.py": ["test_tools", "test_browser_qa"],
         "scripts/validate_changes.py": ["test_validate_changes"],
         "scripts/release_slice.py": ["test_release_slice", "test_slide_at"], "scripts/slide_at.py": ["test_slide_at"],
         "scripts/sync_template.py": ["test_sync_template"], "scripts/course_checks.py": ["test_course_checks"]}


@dataclass
class Plan:
    files: list[str]
    slides: list[str] = field(default_factory=list)
    full_browser: bool = False
    gallery: bool = False
    static: bool = False
    downloads: bool = False
    roster: bool = False
    tests: list[str] = field(default_factory=list)
    full_tests: bool = False
    reasons: list[str] = field(default_factory=list)


def deck_parts(html: str) -> tuple[dict[str, str], str]:
    """Keep exact section text, ignoring only line-ending differences."""
    html = html.replace("\r\n", "\n").replace("\r", "\n")
    sections, outside, depth, start, end, sid = {}, [], 0, 0, 0, ""
    for match in TOKENS.finditer(html):
        if match.group(2) is None:
            continue
        if not match.group(1):
            if depth == 0:
                start = match.start()
                found = ID.search(match.group(2))
                sid = found.group(1) if found else ""
                outside.append(html[end:start])
            depth += 1
        elif depth:
            depth -= 1
            if depth == 0:
                if not sid or sid in sections:
                    raise ValueError("Slide ids are missing or duplicated; use full validation")
                sections[sid] = html[start:match.end()]
                end = match.end()
    if depth:
        raise ValueError("Unbalanced sections; use full validation")
    outside.append(html[end:])
    shell = STYLE_RE.sub("", "".join(outside))
    shell = re.sub(r"<!--.*?-->|<title\b.*?</title\s*>", "", shell, flags=re.I | re.S)
    shell = re.sub(r">\s+<", "><", shell)
    return sections, re.sub(r"\s+", " ", shell).strip()


def css_impact(old: str, new: str, ids: set[str]) -> tuple[set[str], bool]:
    def rules(html):
        return [rule for css in STYLE_RE.findall(html) for rule in css_rules(css)]
    old_rules, new_rules = rules(old), rules(new)
    before, after = Counter(old_rules), Counter(new_rules)
    changes = (before - after) + (after - before)
    common = before & after
    def common_order(sequence):
        remaining, result = common.copy(), []
        for rule in sequence:
            if remaining[rule]:
                result.append(rule)
                remaining[rule] -= 1
        return result
    imports = lambda html: re.findall(r"@(?:import|charset|namespace)\b[^;]*;", "\n".join(STYLE_RE.findall(html)))
    if imports(old) != imports(new):
        return set(), True
    def scope(selector):
        affected = set()
        # Attribute values and feature-query conditions are not slide anchors
        if re.search(r"@(?:supports|scope|keyframes)\b|\\", selector):
            return None
        selector = re.sub(r"\[[^\]]*\]", "", selector)
        # Only a positive slide-id anchor proves a rule is local
        selector = re.sub(r":(?:is|where)\((#[\w-]+(?:\s*,\s*#[\w-]+)*)\)",
                          lambda m: m.group(1).replace(",", " "), selector)
        for part in split_top_level(selector):
            anchors = set(CSS_ID_RE.findall(part)) & ids
            if not anchors or re.search(r":[\w-]+\(|[+~]", part):
                return None
            affected.update(anchors)
        return affected

    affected = set()
    for selector, _ in changes:
        scoped = scope(selector)
        if scoped is None:
            return affected, True
        affected.update(scoped)

    old_common, new_common = common_order(old_rules), common_order(new_rules)
    if old_common != new_common:
        scopes = {rule: scope(rule[0]) for rule in common}
        # A moved local block can cross shared rules without changing their
        # relative order. Only slides that can match those local rules need QA.
        shared = lambda sequence: [rule for rule in sequence if scopes[rule] is None]
        if shared(old_common) != shared(new_common):
            return affected, True
        for sid in ids:
            projected = lambda sequence: [rule for rule in sequence
                                          if scopes[rule] is None or sid in scopes[rule]]
            if projected(old_common) != projected(new_common):
                affected.add(sid)
    return affected, False


@lru_cache(maxsize=None)  # unchanged slides are read again for every changed file
def local_refs(text: str) -> frozenset[str]:
    refs = set()
    values = ATTR.findall(text) + URL.findall(text)
    values += re.findall(r'''@import\s*["']([^"']+)["']''', text, flags=re.I)
    for srcset in re.findall(r'''\bsrcset\s*=\s*["']([^"']+)["']''', text, flags=re.I):
        values.extend(item.strip().split()[0] for item in srcset.split(",") if item.strip())
    for value in values:
        url = urlsplit(unescape(value))
        if not url.scheme and not url.netloc and url.path:
            refs.add(posixpath.normpath(unquote(url.path)))
    return frozenset(refs)


def css_dependencies(root: Path, css_files: set[str]) -> set[str]:
    """Follow local stylesheet imports, resolving assets relative to each sheet."""
    pending, seen, assets = list(css_files), set(), set()
    root = root.resolve()
    while pending:
        relative = pending.pop()
        path = (root / relative).resolve()
        if path in seen or not path.is_relative_to(root) or not path.is_file():
            continue
        seen.add(path)
        for ref in local_refs(path.read_text(encoding="utf-8")):
            resolved = (path.parent / ref).resolve()
            if not resolved.is_relative_to(root):
                continue
            dependency = resolved.relative_to(root).as_posix()
            assets.add(dependency)
            if resolved.suffix.lower() == ".css":
                pending.append(dependency)
    return assets


def make_plan(files: list[str], old: str, new: str, full: bool = False, shared_assets: set[str] | None = None,
              gallery_assets: set[str] | None = None, available_tests: set[str] | None = None) -> Plan:
    plan = Plan(sorted(set(files)))
    try:
        before, old_shell = deck_parts(old)
        after, new_shell = deck_parts(new)
    except ValueError as exc:
        before, after, old_shell, new_shell = {}, {}, "", ""
        plan.full_browser = True
        plan.reasons.append(str(exc))
    ids = set(before) | set(after)
    affected = set()
    for path in plan.files:
        if path in (gallery_assets or set()):
            plan.gallery = True
            plan.reasons.append(f"Pattern gallery dependency changed: {path}")
        if path == "index.html":
            affected.update(sid for sid in ids if before.get(sid) != after.get(sid))
            scoped, shared_css = css_impact(old, new, ids)
            affected.update(scoped)
            if old_shell != new_shell or shared_css:
                plan.full_browser = True
                plan.reasons.append("Deck runtime, shared inline style or outer structure changed")
            if list(before) != list(after):
                def neighbours(order, sid):
                    if sid not in order:
                        return ()
                    i = order.index(sid)
                    return tuple(order[max(0, i - 1):i + 2])
                for sid in ids:
                    if neighbours(list(before), sid) != neighbours(list(after), sid):
                        affected.add(sid)
                plan.reasons.append("Slide order changed: include affected boundaries")
        elif path in SHARED or path.startswith(("logos/", "backgrounds/")) or Path(path).suffix in {".css", ".js"}:
            plan.full_browser = plan.gallery = True
            plan.reasons.append(f"Shared rendering dependency changed: {path}")
        elif path == "slide_patterns.html":
            plan.gallery = True
        else:
            referenced = {sid for sid, section in after.items() if path in local_refs(section)}
            affected.update(referenced)
            if referenced:
                plan.reasons.append(f"Validate consumers of changed asset or download: {path}")
            elif path in local_refs(old) | local_refs(new) | (shared_assets or set()) or (path.startswith("media/") and path in old + new):
                plan.full_browser = plan.gallery = True
                plan.reasons.append(f"Dependency has no provable slide scope: {path}")
        if path.startswith("scripts/") or path.startswith(".githooks/") or path == "requirements-qa.txt":
            if path in TESTS:
                plan.tests.extend(TESTS[path])
            else:
                plan.full_tests = True
        elif path.startswith("tests/test_") and path.endswith(".py"):
            plan.tests.append(Path(path).stem)
        if path == "groups.csv" or path == "scripts/sync_group_roster.py":
            plan.roster = True
    # Removed sections need a structural check, not an invalid browser id
    plan.slides = sorted(affected & set(after))
    plan.static = bool(affected or plan.full_browser or plan.gallery or plan.tests or plan.full_tests)
    plan.downloads = plan.static
    if full:
        plan.full_browser = plan.gallery = plan.static = plan.downloads = plan.roster = plan.full_tests = True
        plan.reasons.append("Full regression explicitly requested")
    if "test_template_standards" in (available_tests or set()) and (
            plan.full_browser or "scripts/check_deck.py" in plan.files or "slide_patterns.html" in plan.files):
        plan.tests.append("test_template_standards")
    # A deleted test file cannot run
    plan.tests = sorted(set(plan.tests) if available_tests is None else set(plan.tests) & available_tests)
    return plan


def class_consumers(old_css: str, new_css: str, sections: dict[str, str], limit: int = SAMPLE) -> list[str]:
    """Return a few slides that use the classes of the changed shared rules."""
    changed = Counter(css_rules(old_css))
    after = Counter(css_rules(new_css))
    selectors = [selector for selector, _ in (changed - after) + (after - changed)]
    wanted = [set(re.findall(r"\.([A-Za-z][\w-]*)", part)) - {"reveal", "slides"}
              for selector in selectors for part in split_top_level(selector)]
    wanted = [classes for classes in wanted if classes]
    found = []
    for sid, html in sections.items():
        used = {name for value in re.findall(r"""\bclass\s*=\s*["']([^"']+)""", html) for name in value.split()}
        if any(classes <= used for classes in wanted):
            found.append(sid)
            if len(found) == limit:
                break
    return found


def make_local(plan: Plan) -> list[str]:
    """Reduce a plan to the changed slides and return why a full check is still due."""
    due = []
    gallery = "slide_patterns.html" in plan.files
    if plan.full_browser or plan.full_tests or (plan.gallery and not gallery):
        due = [r for r in plan.reasons if not r.startswith(("Slide order", "Validate consumers"))]
        if plan.full_tests:
            due.append("A script without mapped tests changed")
    plan.full_browser = plan.full_tests = False
    plan.gallery = gallery
    return due


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


def since_pass(state: Path, head: str, files: list[str], old: str) -> tuple[list[str], str]:
    """Drop files unchanged since the last pass on this commit, and compare slides with that pass."""
    try:
        saved = json.loads((state / "state.json").read_text(encoding="utf-8"))
        passed = (state / "index.html").read_text(encoding="utf-8")
    except (OSError, ValueError):
        return files, old
    if saved.get("head") != head:
        return files, old
    known = saved["files"]
    return [f for f in sorted(set(files) | set(known)) if digest(ROOT / f) != known.get(f)], passed


def remember(state: Path, head: str, hashes: dict[str, str], html: str) -> None:
    state.mkdir(parents=True, exist_ok=True)
    (state / "index.html").write_text(html, encoding="utf-8")
    (state / "state.json").write_text(json.dumps({"head": head, "files": hashes}), encoding="utf-8")


def git(*args: str) -> str:
    result = subprocess.run(["git", "--no-optional-locks", *args], cwd=ROOT,
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def qa_python() -> tuple[str, dict[str, str]]:
    """Reuse this clone's existing environment, including its linked worktrees."""
    expected = re.search(r"^playwright==([^\s]+)", (ROOT / "requirements-qa.txt").read_text(encoding="utf-8"), re.M)
    if expected is None:
        raise RuntimeError("requirements-qa.txt must pin a Playwright version")
    roots = [ROOT] + [Path(line[9:]) for line in git("worktree", "list", "--porcelain").splitlines()
                      if line.startswith("worktree ")]
    candidates = [os.environ.get("IE_QA_PYTHON", "")]
    for root in roots:
        candidates += [str(root / folder / suffix) for folder in (".venv-reveal-qa", ".venv-reveal-qa-native")
                       for suffix in ("Scripts/python.exe", "bin/python")]
    candidates.append(sys.executable)
    for candidate in dict.fromkeys(candidates):
        if not candidate or not Path(candidate).is_file():
            continue
        try:
            probe = subprocess.run([candidate, "-c", "from pathlib import Path; from importlib.metadata import version; "
                                    f"assert version('playwright') == {expected.group(1)!r}; "
                                    "from playwright.sync_api import sync_playwright; "
                                    "p=sync_playwright().start(); ok=Path(p.chromium.executable_path).is_file(); p.stop(); "
                                    "raise SystemExit(0 if ok else 1)"], capture_output=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if probe.returncode == 0:
            env = os.environ.copy()
            if not env.get("IE_QA_CDN_MIRROR"):
                for root in roots:
                    mirror = root / ".cache/cdn-mirror"
                    if (mirror / "node_modules").is_dir():
                        env["IE_QA_CDN_MIRROR"] = str(mirror)
                        break
            return candidate, env
    raise RuntimeError("No ready QA environment with the pinned Playwright version in this clone or its worktrees. "
                       "Run bash scripts/setup_browser_qa.sh once")


def run_check(name: str, command: list[str], out: Path, env: dict) -> dict:
    start = time.perf_counter()
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    log = result.stdout + result.stderr
    (out / f"{name}.log").write_text(log, encoding="utf-8")
    elapsed = round(time.perf_counter() - start, 3)
    print(f"{'PASS' if result.returncode == 0 else 'FAIL'} {name}: {elapsed:.3f} s", flush=True)
    if result.returncode:
        print(log)
    return {"name": name, "seconds": elapsed, "exit_code": result.returncode, "command": command}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", default="HEAD", help="compare this commit with current files, including untracked files")
    parser.add_argument("--slides", default="", help="extra slide ids; cannot narrow shared-change validation")
    parser.add_argument("--full", action="store_true", help="every slide, the gallery and all tests; for releases and finished shared changes")
    parser.add_argument("--plan", action="store_true", help="print the plan without running checks")
    parser.add_argument("--out", default="tmp/validation")
    args = parser.parse_args()
    started = time.perf_counter()
    files = [p for p in git("diff", "--name-only", "--no-renames", "-z", args.base, "--").split("\0") if p]
    files += [p for p in git("ls-files", "--others", "--exclude-standard", "-z").split("\0") if p]
    old = git("show", f"{args.base}:index.html")
    new = (ROOT / "index.html").read_text(encoding="utf-8")
    gallery_assets = local_refs((ROOT / "slide_patterns.html").read_text(encoding="utf-8"))
    css_files = {ref for ref in local_refs(old) | local_refs(new) | gallery_assets if ref.endswith(".css")}
    shared_assets = css_dependencies(ROOT, css_files | {"ie-scitech-reveal.css"})
    available_tests = {path.stem for path in (ROOT / "tests").glob("test_*.py")}
    out = (ROOT / args.out).resolve()
    head = git("rev-parse", "HEAD").strip()
    hashes = {f: digest(ROOT / f) for f in files}
    select = lambda changed, before, full=False: make_plan(changed, before, new, full, shared_assets, gallery_assets, available_tests)
    due: list[str] = []
    if args.full:
        plan = select(files, old, True)
    else:
        sections, _ = deck_parts(new)  # a broken deck structure stops here, with the reason
        quick = (files, old) if args.base != "HEAD" else since_pass(out / "state/local", head, files, old)
        plan = select(*quick)
        make_local(plan)
        shared_css = [("\n".join(STYLE_RE.findall(quick[1])), "\n".join(STYLE_RE.findall(new)))] if "index.html" in plan.files else []
        if "ie-scitech-reveal.css" in plan.files:
            shared_css.append((git("show", f"{args.base}:ie-scitech-reveal.css"), (ROOT / "ie-scitech-reveal.css").read_text(encoding="utf-8")))
        for before, after in shared_css:
            unscoped = lambda css: "\n".join(f"{sel} {{{body}}}" for sel, body in css_rules(css) if "@" not in sel and not set(CSS_ID_RE.findall(sel)) & set(sections))
            if before != after:
                plan.slides = sorted(set(plan.slides) | set(class_consumers(unscoped(before), unscoped(after), sections)))
        full_base = (files, old) if args.base != "HEAD" else since_pass(out / "state/full", head, files, old)
        due = make_local(select(*full_base))
    plan.slides = sorted(set(plan.slides) | {s.strip() for s in args.slides.split(",") if s.strip()})
    if plan.slides:
        plan.static = plan.downloads = True
    if args.plan:
        print(json.dumps({**asdict(plan), "full_check_due": due}, indent=2), flush=True)
    else:
        print(f"{'Full' if args.full else 'Local'} check: {len(plan.files)} changed file(s), slides: {', '.join(plan.slides) or 'none'}", flush=True)
    if args.plan:
        return 0
    out.mkdir(parents=True, exist_ok=True)
    jobs = [("diff", ["git", "--no-optional-locks", "diff", "--check", args.base, "--"])]
    py, env = sys.executable, os.environ.copy()
    browser = plan.full_browser or plan.slides or plan.gallery
    test_py = browser_py = py
    if browser or plan.full_tests or plan.tests:
        try:
            browser_py, env = qa_python()
            test_py = browser_py  # some unit tests need the browser package too
        except RuntimeError:
            if browser:
                raise
    if plan.static:
        jobs.append(("static", [py, "scripts/check_deck.py"]))
    if plan.downloads:
        jobs.append(("downloads", [py, "scripts/sync_downloads.py", "--check"]))
    if plan.roster:
        jobs.append(("roster", [py, "scripts/sync_group_roster.py", "--check"]))
    if plan.full_tests:
        jobs.append(("tests", [test_py, "-B", "-m", "unittest", "discover", "-s", "tests"]))
    elif plan.tests:
        jobs.append(("tests", [test_py, "-B", "-m", "unittest", *["tests." + m for m in plan.tests]]))
    if args.base != "HEAD":
        jobs.append(("commit-scope", [py, "scripts/check_commit_scope.py", "--range", f"{args.base}..HEAD"]))
    shards: list[Path] = []
    if browser:
        print(f"Reusing QA Python: {browser_py}", flush=True)
        deck = [browser_py, "scripts/check_browser_qa.py", "--strict"]
        if plan.slides:
            jobs.append(("browser-deck", deck + ["--out", str(out / "deck"), "--slides", ",".join(plan.slides)]))
        if plan.full_browser:
            try:
                ids = list(deck_parts(new)[0])
            except ValueError:
                ids = []
            count = SHARDS if len(ids) >= 40 else 1
            for part in range(count):
                folder = out / f"full-{part + 1}"
                shutil.rmtree(folder, ignore_errors=True)
                scope = ["--slides", ",".join(ids[part::count])] if count > 1 else ["--full"]
                shards.append(folder / "qa_report.json")
                jobs.append((f"browser-full-{part + 1}", deck + ["--screenshots", "none", "--out", str(folder), *scope]))
        if plan.gallery:
            jobs.append(("browser-gallery", [browser_py, "scripts/check_browser_qa.py", "--deck", "slide_patterns.html",
                                            "--full", "--screenshots", "none", "--out", str(out / "gallery")]))
    with ThreadPoolExecutor(max_workers=SHARDS + 2) as pool:
        results = list(pool.map(lambda job: run_check(*job, out, env), jobs))
    failed = any(result["exit_code"] for result in results)
    if shards and not failed:
        reports = [json.loads(path.read_text(encoding="utf-8")) for path in shards]
        scanned = {slide["number"] for report in reports for slide in report["slides"]}
        if len(scanned) != reports[0]["total_slides"]:
            failed = True
            print(f"FAIL full coverage: {len(scanned)} of {reports[0]['total_slides']} slides scanned")
    if not failed and args.base == "HEAD" and {f: digest(ROOT / f) for f in files} == hashes:
        for name in ("local", "full") if args.full else ("local",):
            remember(out / "state" / name, head, hashes, new)
    summary = {"base": args.base, "full": args.full, "full_check_due": due, "plan": asdict(plan), "results": results,
               "elapsed_seconds": round(time.perf_counter() - started, 3)}
    (out / "validation_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"{'Full' if args.full else 'Local'} check {'FAILED' if failed else 'PASSED'} in {summary['elapsed_seconds']:.1f} s; report: {out / 'validation_report.json'}")
    if plan.slides and not failed:
        print(f"Screenshots: {out / 'deck'}")
    if due:
        why = list(dict.fromkeys(due))
        more = f"; and {len(why) - 2} more" if len(why) > 2 else ""
        print("Full check due once this work is finished, not after each edit: " + "; ".join(why[:2]) + more)
    return int(failed)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Validation FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
