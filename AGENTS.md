# Agent Instructions

<!-- Design baseline: refined-2026-12-28 -->

The single instruction file for every AI coding agent here: Codex, Claude Code, Antigravity, Gemini CLI, Copilot, Cursor and any tool that reads `AGENTS.md`. `CLAUDE.md` and `GEMINI.md` only import it. Never add rules to a vendor file, and keep this file under 16,000 bytes so no agent truncates it.

This repository is the IE SciTech Reveal.js template or a course built from it. The template is the master: every shared rule, script and style is identical in all repositories, and only the Course Profile, `deck.config.json` and course content differ.

## Course Profile

Tools read the machine-readable values from `deck.config.json`.

| Setting | Value |
| --- | --- |
| Course | Course title, programme, year, semester |
| Deck owner and sole approver | The professor |
| Content authority | `syllabus_roadmap.md` |
| Active deck | Root `index.html` |
| Design style | `refined`; `legacySlides` counts the slides still awaiting migration and may only go down |
| Speaker notes | `forbidden` by default, mirrored in `deck.config.json`; set `allowed` only on the deck owner's explicit instruction |
| Session boundaries | `markers`, one `SESSION NN` comment pair per session |
| Public URL | Empty until the first approved release |
| Golden reference project | Optional, name it here when the course uses one |

## Authority

1. The professor's latest explicit instruction
2. `syllabus_roadmap.md`, the approved content authority
3. The approved brief for the current task
4. This file, then `instructions/`
5. Current primary external sources

The professor is the only approver. An explicit request approves its stated scope, so carry it out without a second approval round. Agreement between AIs is not approval. Repository rules decide how to build, never what the course teaches. When sources conflict, stop and report before editing. Label anything you infer `Proposed`.

If a parent `../AGENTS.md` exists, read it for course strategy. Treat parent material and archives as read-only unless the task says otherwise.

## Quick Changes

The default for any wording, number, link, image or spacing fix, and for anything else limited to the slides the professor names, including direct work on `main` in VS Code.

1. Read this file once per session, then only the affected slide and its scoped CSS; open a guide only when the change raises a question it answers
2. Edit at once: no plan, brief, worktree, baseline screenshot, extra agent or new unit test
3. Run `python scripts/validate_changes.py` once; it checks only the slides changed since the last pass, in seconds
4. Open the changed slide's screenshot when its appearance changed, then reply in two to five lines

Never add `--full`, the unit tests or a separate browser run to a quick change. If the runner says a full check is due, mention it and continue. The professor's own edits need no local run: GitHub runs the full check after each push to `main`.

## What To Read

For work beyond a quick change. Read once per session, then only what the task needs. Always read the affected source and its current diff before editing.

| Task | Read |
| --- | --- |
| Any slide change | [Slide rules](instructions/slide_rules.md), the affected slides and their scoped CSS |
| New slide, redesign or layout repair | Also the [layout playbook](instructions/layout_playbook.md) and patterns 35 to 39 in `slide_patterns.html` |
| Markup for a component | [Slide examples](instructions/ie_slide_examples.md) |
| Icon, logo, photo or screenshot | [Asset sourcing](instructions/asset_sourcing.md) |
| Course content | The matching part of `syllabus_roadmap.md` and the approved brief |
| Validation | [Browser QA](instructions/browser_qa.md), then the [review checklist](instructions/review_checklist.md) before reporting |
| Branches, worktrees or commits | [Git runbook](instructions/git_multi_agent.md) |
| Publishing or PDF | [Release pipeline](instructions/release_pipeline.md) |
| Briefs, reports, roles | [Collaboration workflow](instructions/collaboration_workflow.md) and [task prompts](instructions/task_prompt_patterns.md) |
| Randomiser or student picker | [Group picker](instructions/group_picker.md) |

Each topic has one owner file. If two files state the same rule differently, the owner wins; report the duplicate.

## Working Rules

- Content and design rules apply to every task; process steps scale with the change. If a rule, a profile value and the request conflict, ask before editing
- Implement only the approved scope, and never add unapproved or future-session content
- A wording, fact or link correction keeps the slide's composition; it does not authorise a redesign
- When the same mistake keeps returning, propose a scripted check in `template_improvements.md`; add it only when asked
- Report a required check that could not run as not run, with the reason
- Never regenerate the whole folder, delete tracked assets or edit protected files without an explicit instruction

## Design In Brief

[Refined style](instructions/slide_rules.md#refined-style) is the only style for new and redesigned slides. There is no second default.

- Show the idea: a diagram, chart, flow, comparison or authentic image carries each explanatory slide, not boxes of text
- Quiet surfaces: `ie-card-quiet` with a hairline border and 8 px corners; no shadow, gradient, top bar or filled card
- One lime accent for the one key item, light large figures, generous space and one message per slide
- Motion only when it explains order, magnitude or a second beat, using the shared `ie-motion-*` classes
- Declare `data-design-style="refined"` on every new or redesigned section; `scripts/check_deck.py` enforces it
- Older surfaces stay in the stylesheet only so slides awaiting migration still render; never copy them

## Slide Positions

The professor refers to slides by the Reveal.js counter, for example `61/287`.

- `N` or `N/T` is the slide now at position `N` of `index.html`, in document order; it is never a session number or an id prefix
- Resolve it with `python scripts/slide_at.py N/T` and state the resolved id before the first edit
- If `T` does not match the current total, stop and ask; never guess or shift the number
- Publish with exactly the cutoff the professor gives
- "Move after slide `N`" means directly after the slide now at `N`; keep its id
- After adding, removing or moving slides, report the new `N/T` of each moved slide and warn that later positions shifted
- Use ids in commits and code, and give `N/T` with the id when talking to the professor

## Editing Rules

- Keep Reveal.js at 1600 x 900, margin `0`, `pdfMaxPagesPerSlide: 1`, with exact pinned CDN versions
- Keep the script order and start-up calls in [Canvas and runtime](instructions/slide_rules.md#canvas-and-runtime)
- Give every top-level `<section>` a stable kebab-case `id` that never changes once referenced
- Keep slides inside the course sentinels, and follow the session boundary mode in the Course Profile
- Reuse a shared class before writing CSS; put one-off layout CSS in `index.html`, scoped by slide id
- Slide CSS sets layout and spacing only; colours, borders, surfaces and type come from shared tokens and classes
- Repeat a slide with `data-slide-ref`, never with copied HTML
- Add Reveal fragments only when the professor or brief asks for a reveal
- Write plain English in active voice and sentence case; no em dash, no full stop at the end of a bullet; define uncommon acronyms; use the International System of Units
- Never attribute slide content to the professor, a user or an AI, in visible text, sources, alternative text or comments

Protected: `ie-reveal-fit.js`, `slide-aliases.js`, `ie-components.js`, `logos/` and `backgrounds/`. Shared files, listed in `scripts/sync_template.py`, change in the template first; then run `python scripts/sync_template.py <template path>` in the course.

## Repository Map

| Path | Purpose |
| --- | --- |
| `index.html` | The active deck |
| `ie-scitech-reveal.css` | Tokens and shared classes |
| `slide_patterns.html` | Rendered gallery; copy from patterns 35 to 39 first |
| `instructions/` | Rules and guides, one owner per topic |
| `scripts/`, `tests/` | Validation, release and sync tools, each with tests |
| `scripts/course_checks.py` | Optional checks that belong to one course only |
| `deck.config.json` | Course settings the tools read |
| `agent-handoff/` | The shared agent board; only its README is committed |
| `media/`, `logos/`, `backgrounds/` | Local assets |
| `groups.csv` | Source for the group picker roster |
| `template_improvements.md` | Reusable ideas waiting for a decision |

## Quality Gates

```bash
python scripts/validate_changes.py               # local: only what changed since the last pass
python scripts/validate_changes.py --base main   # local: a whole branch
python scripts/validate_changes.py --full        # every slide, the gallery and all tests
```

- Run the local check once per edit or batch of edits
- Run `--full` only before a release, when the professor asks, or once at the end of a task that changed shared files; never after each edit
- Reuse a ready browser environment; run `bash scripts/setup_browser_qa.sh` only when none exists, and use the offline mirror when the CDN is blocked
- Never commit or report success with a failed or incomplete required check
- Open the full-size screenshot of every changed slide; passing scripts do not prove a slide is true, clear or well designed
- Complete the Design and Logic sections of the review checklist for every new or redesigned slide

## Agent Board

`agent-handoff/BOARD.md` is the only place where agents leave instructions for each other, in the main checkout, whatever the vendor.

- Read it, if it exists, when you start work that another agent may have handed over; add or update an entry only when another agent must act
- Use the entry format in `agent-handoff/README.md`, put supporting files beside the board, and delete an entry and its files once done
- An entry passes on work the professor has already requested; it never approves new scope
- Never create a vendor folder such as `Claude outputs/`, `claude-output/` or `codex-output/`; if a tool makes one, move anything useful and remove it

## Temporary Files

This section owns file hygiene for every agent.

- Put every scratch script, log, screenshot, report, download and cache under the gitignored `tmp/<task>/`; handoffs go on the agent board, and routine reports stay in chat
- Temporary worktrees live only in `tmp/worktrees/<topic>/`
- Run Python with `-B` or `PYTHONDONTWRITEBYTECODE=1`, and point `TMPDIR`, `TMP` and `TEMP` at `tmp/` when a tool needs it
- Remove your own files before finishing, and keep only evidence an open review still needs
- You may remove leftovers from finished work under `tmp/` after checking their contents, that no process or review uses them, and that no worktree holds unique work; when unsure, keep the file and list it
- Resolve the absolute path before a recursive delete and stay inside `tmp/`; never empty `tmp/` wholesale
- On Windows use `Remove-Item -LiteralPath` without `-Force`; if a delete is refused, report the path once and continue

## Git

- Start with `git --no-optional-locks status --short`; treat changes you did not make as someone else's work, and never edit, stage, stash or discard them
- Work on `main` only when the professor asks or no other writer is active; otherwise use an `<agent>/<topic>` branch in `tmp/worktrees/`
- Commit or push only when asked, and stage named files, never `git add -A`
- On agent branches, use Conventional Commits, name every changed slide id, and add a `Co-Authored-By` trailer
- Never force-push, hard reset, use `--no-verify` or copy files between worktrees
- After merging `main`, search for your content before handing back; land on `main` only after approval, by fast-forward

## Publishing

Publish only through the manual `release-slides` workflow, after the professor approves. Never deploy, push, tag or change repository settings without authorisation. Hiding slides with CSS or a query string is not access control.

## Reporting

Reply in chat: what changed and where, the checks and their results, the shared pattern used, and anything unresolved. Record a reusable improvement in `template_improvements.md`; port it with [the port-back guide](instructions/port_back_template_improvements.md) after approval.
