# Review Checklist

Run for new or redesigned slides, shared changes and releases. A quick change, as defined in `AGENTS.md`, needs only the local check and a look at its screenshot. Never rerun the runner's component commands separately.

## Automated Gates

- `python scripts/validate_changes.py` passes the checks selected from the actual diff; `instructions/browser_qa.md` owns selection rules
- Every warning is fixed or explained, and checks outside the affected scope are marked not applicable
- Selected browser checks retain full strength: zero console errors, zero missing assets, no spill, no text outside the canvas, approved takeaway strips, no clashes and applicable download clicks over `file://`
- Every visually changed slide has a screenshot that you inspected; its fit scale is 0.75 or higher, or the low value is explained
- Report targeted slide ids or full-deck coverage, relevant test modules and any incomplete or failed required check

## Visual QA

- Titles fit and are left-aligned
- Every element sits on the canonical gridlines in `instructions/slide_rules.md`, section Grid, or on a line shared by the slide or its family; any `data-grid-exception` states a specific reason
- One logo per slide, with the accent variant matching the region beneath it
- No clipped, overlapping, or illegible text; tables readable without shrinking
- Multi-statement table cells use compact `- ` prefixes at the existing cell text edge, with no browser-default list indentation; labels and single statements remain unbulleted
- Background classes valid and never combined with `ie-light` or `ie-dark`
- Green-card overlays align with the baked cards, with the logo opposite the card area
- Full-bleed media-card images and overlays run from the card's inner left border to its inner right border; repeated overlays share one height
- Photo-background text stays in the non-photo area
- Comparison slides use `ie-compare` with no `ie-activity-panel` around numbered rows, no decorative bullet beside a row number, and one takeaway spanning both halves
- Every source line uses `.ie-source-line` bottom left, with the logo moved top right
- Quote slides show only the quotation and attribution
- Icons in one rail or flow share one Tabler variant and stroke width
- Only palette tokens; no new hex values; accents pass contrast on their background
- Surfaces match the refined style: hairline panels, no shadow, top bar or fill, one key item, opaque content
- Print view renders: open `?print-pdf` or use `scripts/release_pdf.py`
- Every takeaway strip follows the two approved looks at 24 px
- An image modal opens only from its strip or figure, works by keyboard and closes on Escape, outside click and slide change
- Motion plays once, explains order, size or a second beat, and leaves the full slide visible for reduced motion and print
- Each resource has one named action, and no raw web address is printed
- Nothing clashes with the IE logo, and no takeaway strip overlaps any other element; the browser test fails on any overlap above 3 px, and you confirm it on the screenshot

## Design QA

Ask these against the full-size screenshot. A "no" needs a correction within the approved scope.

- Was the scope respected: a correction kept the composition, and a redesign kept the message, evidence and id?
- Does a new or redesigned slide declare `data-design-style="refined"` and match patterns 35 to 39 in surface weight, figure weight and spacing?
- Does one visual show the shape of the idea, rather than text in boxes, a list or a table that could be drawn?
- Does the layout prove the takeaway without narration?
- Does the eye land on one clear focal point?
- Does the body use the height below the header, with no short stack above an unexplained empty half?
- Do peers share headings, baselines, icon sizes and gutters?
- Is every word readable from the back of the room, with body text at 19 px or larger and a fit scale of 0.85 or higher?
- Do charts state source, period, units and scale, start bars at zero and tag modelled or illustrative values?
- Do meanings survive without colour, and do complex visuals have an accessible description?
- Do dashed, faded and lime elements keep their deck-wide meaning?
- Does the slide differ enough from its neighbours, and look as good as the best of them?

## Structure QA

- Every top-level slide has a stable kebab-case id inside the course sentinels
- Sessions follow the boundary mode in the Course Profile, in the approved order
- Only approved sessions exist; no future-session placeholders
- Repeated slides use `data-slide-ref`, not copied HTML
- One-off CSS is scoped by slide id in `index.html`; no shared pattern is duplicated or restyled inline
- Speaker notes follow the Course Profile

## Writing QA

- No em dash characters and no bullet line ending with a full stop
- Titles under 12 words; body text 45 words or fewer; one message per slide
- Body text at regular weight; emphasis by colour, never `<strong>`
- Uncommon acronyms defined at first use; International System of Units
- Content matches the approved brief and stays student-facing

## Traceability QA

Review each change against, in order: the professor's instruction, `syllabus_roadmap.md`, the approved brief, repository rules, and the implemented `index.html`.

- Content stays inside the approved scope for the session and is traceable to its roadmap entry
- No approved objective, activity, output, risk, fallback, or dependency is silently dropped
- No requirement, assessment rule, integration, or architecture is invented
- Proposed or unresolved content is not presented as approved
- Any deliberate deviation is documented and approved before implementation

## Logic QA

Check that each slide is true, not only plausible:

- Every process or flow follows real-world order: step N genuinely precedes step N+1
- Every consequence follows from its paired cause, evidence, or card
- The takeaway follows from what the slide shows
- An applied example maps one to one to the framework it illustrates, with the same categories and headers
- Names, numbers, thresholds, and evidence labels match their sources and stay consistent across slides
- No hypothesis, vendor claim, or AI inference is labelled as observed or confirmed evidence
- Every live demo slide shows code that exists in the runnable demo and output captured from actually running it, with the Before, After and Run it figures telling one consistent story

## Multi-Agent And Git QA

- Concurrent implementation used an isolated worktree under the main checkout's `tmp/worktrees/`, or direct `main` work met the conditions in `AGENTS.md`
- `git --no-optional-locks status --short` shows only intended files; all task-created temporary artifacts stayed under `tmp/`, including ignored files
- Disposable task output was removed after inspection; any retained evidence is still needed for active review and its `tmp/` path is reported
- Completed merged worktrees and branches were removed when no session used them, or a remaining blocker is reported
- After merging `main`, your content and other agents' recent changes to the same slides are both present
- Agent-branch commits follow Conventional Commits with a `Co-Authored-By` agent trailer
- No `--no-verify`, force-push, hard reset, discarded work, or stale `.lock` file left behind

## Release QA

Only for publishing or PDF work; see `instructions/release_pipeline.md`.

- Static and runtime slide counts agree, and denominators match the source total
- Published output contains exactly slides 1 to N; the first excluded slide is absent
- A requested PDF has exactly the selected pages with fragments collapsed; a blank PDF input produces no PDF
- Aliases whose canonical slide falls outside the selection still render
- Deployment runs only after every validation passes, through the `github-pages` environment
- The workflow summary records commit, totals, cutoffs, slide identities, and result

## Report Artifacts

Routine reports stay in chat, using relevant fields from `instructions/task_prompt_patterns.md`. A separate report file requires a professor request and belongs under `agent-handoff/`; report any temporary evidence retained for active review and any cleanup blocker

## Download review

- Official title-side icon or exact registered legacy exception, checked by static QA
- Actual background and all interaction states inspected in screenshots; browser contrast checks pass
- File and HTTP saves have the exact filename and bytes, with no new window or navigation
- Follow `instructions/slide_rules.md`, section Downloads; do not approve an exception yourself
