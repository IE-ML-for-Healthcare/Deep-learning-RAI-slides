# IE Reveal.js Slide Rules

<!-- Design baseline: refined-2026-12-28 -->

Owner of every fixed design rule for IE School of Science and Technology decks. [The layout playbook](layout_playbook.md) explains which structure to choose. `scripts/check_deck.py` and `scripts/check_browser_qa.py` enforce what a script can measure.

## Canvas and runtime

- Every deck uses a 1600 x 900 px, 16:9 canvas: Reveal.js `width: 1600`, `height: 900`, `margin: 0`
- Set `pdfMaxPagesPerSlide: 1` so print export never splits a slide across pages; the release tooling adds `pdfSeparateFragments: false` for PDFs
- Pin exact CDN versions, for example `reveal.js@5.2.1`; never a floating major such as `reveal.js@5`
- Load `ie-scitech-reveal.css` after the Reveal.js base and theme stylesheets
- Load `reveal.js`, then `ie-reveal-fit.js`, `slide-aliases.js`, and `ie-components.js`
- Call `IESlideAliases.resolve()` and `IEComponents.prepare()` before `Reveal.initialize`
- Call `IEComponents.init()` and `IERevealFit.fitAll()` only inside `Reveal.initialize(...).then(...)`
- Typography is sized in px on the fixed canvas; never use `vw` or `vh` units, which follow the browser window instead of the slide
- Content slide titles use `var(--ie-title-size)` (54 px), or `var(--ie-title-size-compact)` (44 px) when the layout is dense; leads use `var(--ie-lead-size)` (28 px) or `var(--ie-lead-size-compact)` (22 px); display and quote slides may exceed these only with a CSS comment stating why
- Logo placement uses the shared classes: default bottom-left, `ie-logo-tr` for top-right, `ie-logo-br` for bottom-right; do not write per-slide logo rules unless a documented clash requires it
- `ie-auto-fit` only shrinks content, never enlarges it, and floors at 0.50; aim for 0.85 or higher, and split or simplify below 0.75
- Inside a `safe-frame`, `ie-reveal-fit.js` widens and heightens the scaled box by `1 / scale`, so scaled content always spans the frame margin to margin; never size a box with `var(--fit-scale)` in slide CSS, `scripts/check_deck.py` fails it
- Do not run custom scaling logic, and keep all deck JavaScript scoped to the slide it serves

## Slide structure

```html
<section id="market-sizing" class="ie-slide ie-light ie-logo-tr" data-design-style="refined" data-transition="fade">
```

- The id is stable kebab-case and never changes once referenced; an existing session prefix is only an anchor and does not assign a session
- Every normal slide has one `.ie-logo`, one main layout block and one student-facing message
- All slides sit between the course sentinels, with no nested sections
- In `markers` mode each session sits in one paired `SESSION NN START` and `SESSION NN END` comment whose number matches the roadmap
- In `agenda` mode the professor's agenda slides define sessions; omit numbered markers and record only confirmed groups in the roadmap
- Agenda slides use `ie-agenda-stack`; a session opens with a title, purpose and agenda when the approved scope includes them
- Quote slides show the quotation and attribution only

## Refined style

The one style for every new slide and every redesign. It is minimal in surface and rich in explanation: remove clutter, keep the imagery, diagrams, charts and depth that teach.

Declare `data-design-style="refined"` on the section. The static check then rejects older filled cards on that slide. With `"designStyle": "refined"` in `deck.config.json`, every slide must declare it, except the backlog counted by `legacySlides`, which may only go down.

### Reference values

Start from gallery patterns 35 to 39 in `slide_patterns.html`: statistics, process, architecture, dashboard and evidence.

| Element | Treatment | Class or token |
| --- | --- | --- |
| Panel, row or tile | 1 px hairline, 8 px corners, translucent surface | `ie-card-quiet` |
| The one key item | 3 px lime left edge | `ie-card-quiet is-key`, `--ie-card-bar` |
| Separate or cross-cutting item | Dashed hairline | `ie-card-quiet is-cross` |
| Column divider | Hairline | `ie-hairline-left` |
| Diagram rail or connector | 2 px | `--ie-diagram-stroke` |
| Panel heading | 24 px, sentence case, line height 1.15 | Heading level that fits the outline |
| Body text | 21 px, line height 1.32, never below 19 px | `ie-text-quiet` |
| Small label or kicker | 15 px, tracked uppercase, 14 to 17 px allowed | `ie-label` |
| Order or family number | 15 px index, only when order matters | `ie-index` |
| Statistic | 56 px, weight 300; 64 px for one hero figure | `ie-stat`, `ie-stat is-hero` |
| Evidence tag | Solid for observed, dashed for modelled or illustrative | `ie-tag`, `ie-tag is-model` |
| Horizontal bars | Zero baseline, one highlighted row, direct values | `ie-bars` |
| Linked brand mark | One named action | `ie-logo-btn` |
| Spacing | 20 to 28 px between groups, 20 to 26 px inside panels | Grid gap and padding |

### Surfaces and accents

- No shadow, gradient, top bar, filled card, thick rule or decorative border
- Use a panel only when it groups something; a hairline, column or space often does the job
- Mark one key item per slide; small semantic labels and one chart series may reuse the accent
- On light slides use the darker green tokens for text and chart marks, because lime on white fails contrast
- Shared classes own colour, border, radius and surface; slide CSS sets only layout and spacing
- Keep text, icons and images fully opaque; never set `opacity` on a panel
- States keep one meaning across the deck: dashed for separate, modelled or blocked; faded dashed for disposable; lime for the key item or a passing outcome

### Refined frame

- Put the heading, one `ie-body` and an optional takeaway strip inside `safe-frame` and `ie-auto-fit`; `ie-body` takes all the free height
- Let the main visual fill that height with its own grid; never leave a short stack above an empty lower half, and never pad or enlarge text only to fill space
- Keep peer headings, baselines, icons and logos aligned

### Display statements

- One short claim or figure may fill the slide at 76 to 150 px, weight 300 to 800, when the statement itself is the message
- Add a `Display exception` comment on the scoped rule, keep one supporting line and a source, and use it at most once per section

### Motion

- The slide transition is the standard fade
- Motion is allowed only when it explains something, plays once when the slide opens and never hides required content

| Purpose | Class | Duration |
| --- | --- | --- |
| A second beat, such as the turn in a statement | `ie-motion-rise` | 0.5 s |
| Data magnitude, such as bars growing from zero | `ie-motion-grow` | 0.65 s |
| Causal order, such as steps in a chain | `ie-motion-step` | 0.45 s |

- Set the order with `--d`, for example `style="--d:.14s"`, and finish the whole sequence within 1.2 s
- The shared classes switch off for reduced motion and print; a slide-local animation must do the same
- No looping, bouncing, parallax or decorative motion; a click-by-click reveal still needs the professor's request

### Visual explanation

- Give each explanatory slide one dominant visual that shows a relationship, mechanism, comparison, scale or result; icons beside paragraphs and boxes around bullets do not count
- Vary structures across a session, and never repeat one pattern on more than two consecutive content slides outside a deliberate sequence
- A dashboard answers one question: one lead view, aligned supporting views, one shared period and unit
- Title, quote, agenda, code, activity and genuine reference slides keep the format that serves them
- Every arrow, lane and box is factually true

### Visual evidence and accessibility

- Identify the source, date or period, population, units and relevant denominator of data graphics; distinguish measured results, estimates and explicitly labelled illustrative data
- Match the chart to the question: bars or dots for category comparisons, lines for change over time, distributions for spread and scatter plots for relationships
- Use a zero baseline for bars; disclose non-zero or logarithmic axes where appropriate, keep scales comparable across related views and retain uncertainty that affects the conclusion
- Label important values, series, axes and units directly where practical; use readable labels and redundant cues such as line style or shape so colour never carries meaning alone
- Give informative images a meaningful short alternative; provide an accessible description or data table for essential values and relationships that short alternative text cannot convey
- Keep required evidence visible in the normal slide and print view; tooltips, hover states and modals hold optional detail only
- Preserve authentic source graphics; generated illustrations must never impersonate measured plots, real screenshots, official logos or source documents
- Tag modelled, estimated and illustrative values on the slide with `ie-tag is-model`

References: [complex images, World Wide Web Consortium](https://www.w3.org/WAI/tutorials/images/complex/) and [charts, Government Analysis Function](https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts/).

## Variants

Solid variants: `ie-light`, `ie-dark`

Image background variants, each a 1600 x 900 file in `backgrounds/`:

- `ie-bg-light-circles`, `ie-bg-light-circles-alt`, `ie-bg-light-students`
- `ie-bg-dark-science`, `ie-bg-dark-abstract`
- `ie-bg-green-dark-left`, the standard composition for true 50/50 `ie-lr` slides
- `ie-bg-green-cards-right`, `ie-bg-green-cards-left`, with four card panels baked into the image

Rules:

- Never combine `ie-light` or `ie-dark` with an `ie-bg-*` class
- Dark image variants add a legibility overlay automatically; their direct children sit above it at zero specificity, so a component's own positioning always wins
- On green-card backgrounds, add text overlays only, aligned to the baked cards: navy text on white and lime cards, white text on the dark card, logo opposite the card area
- Photo-background slides keep text in the non-photo area, with a clear gap between text and image

## Layout

- Normal content slides use `safe-frame` with one `ie-auto-fit` inside it
- Choose the safe frame inset with one modifier class on the `safe-frame` element, never with a slide-scoped rule: default (no modifier, 86 px top, 96 px sides, 130 px bottom), `safe-frame--open` (88 / 96 / 96 / 96 px), `safe-frame--dense` (74 / 84 / 70 / 84 px) for tables, checklists, and rubrics, or `safe-frame--full-bleed` (0 px) for quote and full-canvas slides
- A slide whose content cannot fit legibly in any variant keeps a scoped inset rule with a `Safe frame exception` comment stating why; never shrink text to fit a variant
- Every quote slide uses one size: `source-quote` or `ie-quote-text` at 50 px light italic, `ie-quote-emphasis` for the lime bold phrases, and a 30 px attribution that starts with `- `; only a quote over 40 words adds `source-quote--long` (30 px); any other size needs a `Display exception` comment on its scoped rule and its rendered value on the element, for example `data-display-exception="36px"`; keep quote text 16 px clear of a portrait
- Full-bleed media cards use `ie-card--media-bleed` on the card, `ie-card-media--full-bleed` on the media wrapper, and `ie-card-overlay--full-width` on the quote or text overlay
- Full-bleed card images set width and height to 100 %, remove inherited max-width, max-height, and horizontal margins, and run from the card's inner left border to its inner right border
- Full-width overlays use the same inner left and right edges; never rely on the browser's default blockquote width, margin, or max-width
- Repeated media-card rows use `ie-card-grid--equal-overlays` with `--ie-card-overlay-height` sized for the longest copy so all peer overlays share one height and bottom edge
- `scripts/check_browser_qa.py` enforces the full-bleed media-card edge and equal-overlay contracts
- A side by side comparison or two-sided activity uses the `ie-compare ie-compare-dark` template, never a one-off two column layout
- Agenda cards use `ie-agenda-stack`; do not restyle `agenda-card` text sizes per slide
- `ie-two-col` is two content columns inside the normal frame
- `ie-split` is an asymmetric media and text split
- `ie-lr` is a true 50/50 structural slide: padding-free halves, content inside `ie-lr-panel`, side-specific title with the logo in the opposite top corner, aligned panel starts, a reserved `ie-lr-footer` band, and either one shared takeaway or one takeaway per half
- Every left versus right comparison uses `ie-compare ie-compare-dark`, unless the professor approves another treatment for that slide; five rows per side is the tuned maximum
- Keep visible content inside the 96 px side margins and never let it spill outside the canvas
- Titles and subtitles are left-aligned
- Use image-only slides only when intentionally designed

## Grid

Every element sits on a gridline. `scripts/check_browser_qa.py` enforces them on `index.html` and fails the run on a breach; other decks, including the gallery, only warn.

Vertical lines (x):

| Line | Value | Use |
| --- | --- | --- |
| Canvas edges | 0 and 1600 px | Full-bleed images, panels and bands |
| Source line | 44 px | `.ie-source-line` only |
| Logo edge | 48 px | Bottom-left logo and footer elements |
| Content margins | 96 and 1504 px | Titles, content, strips on default and open frames; the top-right logo ends on 1504 |
| Dense margins | 84 and 1516 px | Titles, content and strips on `safe-frame--dense` |
| Logo-clear line | 360 px | Left edge of a strip that shares the bottom band with a bottom-left logo |
| Centre axis | 800 px | `ie-lr` halves and centred compositions; a two-column gutter sits symmetrically on it |
| Split text line | 736 px | Text column beside a 640 px `ie-split` image panel |
| Hero indent | 192 px | Session or section title slides only |

Horizontal lines (y):

| Line | Value | Use |
| --- | --- | --- |
| Top-right logo | 52 px | `ie-logo-tr` top, level with compare titles |
| Frame top | 86, 88 or 74 px | Default, open or dense frame; the title box sits on it |
| Eyebrow offset | frame top + 28 px | Title top when a kicker or eyebrow sits above it |
| Quote copy | 154 px | Top of every quote, at x 96 px; a `source-quote--long` quote starts on 86 px |
| Frame bottom | 770, 804 or 830 px | Default, open or dense frame |
| Bottom-left logo | 852 px | Logo bottom edge, 48 px above the canvas edge (top-right logo: right edge 1504 px, top 52 px; `ie-logo-br`: right edge 1552 px, bottom 852 px); nothing full width may cross the logo at x below 258 px |

Rules:

- Pick a safe-frame variant, never an ad hoc inset; a `Safe frame exception` may change the bottom inset only, the top and sides stay on the lines above
- The title starts on the frame margin and its top sits on the frame top line, or 28 px lower under an eyebrow; never centre a whole slide stack vertically so the title floats
- A takeaway strip spans its content column, frame margin to frame margin or the column it closes; it never floats centred at a width that matches no other element. Beside a bottom-left logo it starts on the 360 px logo-clear line
- Card grids use a 28 px gutter (20 px for dense rows); keep one gutter per grid
- Repeated families (agenda, checkpoint, rubric, checklist, core tool, applied example) share identical lines from slide to slide, so nothing jumps on a page turn
- Quote copy starts at x 96 px, y 154 px, 800 px wide at most
- A new layout may add a gridline when the design needs it: align every element on the slide to it, reuse it across the family, and record it in this table when a second slide uses it
- Mark a labelled diagram with `data-diagram-clearance`, its connectors with `data-diagram-connector` and a full-height layout with `data-layout-fill` to have the browser check their clearance and closing gap
- A slide that cannot follow the grid carries `data-grid-exception="<reason>"` on its section; the browser QA reports the reason instead of failing. Keep exceptions rare and specific

## Clash-free layout

Hard rule, tested on every slide by `scripts/check_browser_qa.py`, which fails the run on any breach.

- No text, image, or takeaway strip may overlap the IE logo
- No takeaway strip may overlap any other text, image, table, or figure
- The tolerance is 3 px; anything larger is a failure, not a warning
- Fix a clash by simplifying or moving content, or with a slide-scoped margin; never hide the collision by shrinking the logo or clipping content
- Inspect the screenshot of every changed slide as well, because the test measures boxes and a person judges whether the result looks right

## Key takeaway strips

A takeaway is any closing message, rule or question below the content. It is optional when the visual already makes the point. When present it is always one of two strips, enforced by the stylesheet and both checks.

| Surface | Background | Left edge | Text |
| --- | --- | --- | --- |
| Light or image-light slide | White at 40 % opacity | 8 px lime | Navy |
| Dark slide | White at 10 % opacity | 10 px lime | White |

- One size: 24 px (22 to 26 px allowed), weight 400, line height 1.25, padding 12 px 24 px, left aligned
- One message of under 20 words, with no bold, lime text, inline code or final full stop
- Shared classes: `ie-band`, `ie-takeaway`, `deck-takeaway-card`, `ie-compare-takeaway`, `ie-lr-takeaway-left`, `ie-lr-takeaway-right`, `ie-lr-takeaway-shared`, `ie-process-takeaway` and `ie-step-takeaway`
- A course-specific class also carries `ie-takeaway`; older course classes are listed in `takeawayClasses` in `deck.config.json`, never in the shared registries
- Slide CSS may set margin and position only; colour, background, border and size belong to the shared rule
- A new shared strip class goes in the stylesheet, `STRIP_CLASSES` and the browser `STRIP` selector together

## Text

- Titles 3 to 7 words where possible, never 12 or more
- Body text 45 words or fewer per slide, sentence case, active voice; annotated diagrams may go over when each label stays short
- Body text is regular weight; bold is reserved for titles, headings, subheadings, and structural markers
- Emphasis inside prose uses colour, for example lime or the pattern's `*-emphasis` class, never `<strong>`
- No em dash characters, and bullet lines never end with a full stop

## Colour

- Use only the palette tokens in `ie-scitech-reveal.css`: navy, white, off-white, dark, dark green, lime, scitech green, mint, soft grey, and the documented semantic tokens
- For translucency use the channel tokens, for example `rgb(var(--ie-navy-950-rgb) / 0.2)`; never a new hex value
- When an accent fails contrast on its background, most often lime or scitech green on a light slide, derive a darker variant of the same hue and confirm WCAG AA, 4.5 to 1 for body text, before using it
- Charts and diagrams use the same palette, with axis labels and legends at 18 px or larger

## Tables

- Every data or reference table uses `ie-table`, which owns the navy header, 25 px body and 22 px header text, borders, alignment, and alternating lime rows
- Set every column width with a `<colgroup>`
- Use `ie-table-numeric` for centred, non-wrapping numeric columns and `ie-table-value` only for genuinely critical figures
- Use `ie-table-compact` only for six or more rows; it keeps the shared visual style
- Never restyle table colours, sizes, borders, or striping in slide-scoped CSS; split a long table instead of shrinking it
- Every table spans its frame margin to margin; the browser QA fails a table that stops short of, or runs past, its safe frame
- Highlight one decisive row with `ie-table-key-row` on the `tr` (lime bar plus 26 px clearance so text never touches the bar), and add `ie-table-key-row--bold` only for one short statement; never use a scoped inset shadow, a heavy border or a filled row, and never more than one key row per table
- Keep every cell of a column the same size, for example one source column style, never mixed sizes
- When a cell contains more than one independent statement or block item, prefix every statement with the literal `- ` at the existing cell text edge
- Do not use `<ul>` or `<ol>` for these compact table bullets because browser-default indentation wastes cell width; preserve category labels and single statements without bullets
- Short-text tables keep the shared 25 px and default padding; only long-text `ie-table-compact` rubrics may use a documented 20 px Table exception
- A table that names tools, products, or brands shows each mark in its first column with the shared brand-mark classes: `ie-table-brand-cell` on the `td`, `ie-table-brand` around the mark and name, `ie-table-brand-link` linking the mark to the official page (`target="_blank" rel="noopener noreferrer"` and an `aria-label` naming the destination), `ie-table-brand-name`, and optional `ie-table-brand-note`; see `slide_patterns.html` pattern-31
- Store brand marks locally under `media/brands/`, record the official source and retrieval date in an HTML comment beside the rows, give the mark an empty `alt` because the visible name carries the meaning, and use a Tabler icon without a link for a generic or default row

## Sources and citations

- Cite the actual document, dataset, publication or official product page, never the professor, a user, an AI or an instruction
- Every footnote-style source uses `.ie-source-line`, bottom left, outside the 96 px content margin; use `.is-wrap` for a second line
- Place the logo top right on any slide with a source line
- The source colour follows the section background class; a slide whose scoped CSS changes the bottom-left background sets the colour explicitly and is contrast-checked
- Record source details for photos, quotations, and screenshots in visible citations or an approved source record, never only in speaker notes
- `.ie-source-line` is the one reserved place at the bottom of a slide for both Sources and Notes; a Source cites where a claim or figure comes from, a Note spells out an abbreviation or a term used inline. Never render either as a separate block, and never place one above the title, context bar, table, or main content
- Mark the term that needs a note with a small superscript number at the point it appears, using `<sup class="ie-note-marker">1</sup>`; repeat the same number in the Notes text at the bottom that explains it, wrapped in the same `ie-note-marker` class so both ends match in size
- Number notes in the order their markers first appear on the slide, starting at 1; reuse the same number for a repeated marker
- Order inside `.ie-source-line`: `Sources: ...` first, then `Notes: ...` after it. Show only `Notes: ...` when the slide has notes but no sources, and only `Sources: ...` when it has sources but no notes; never show an empty `Sources:` or `Notes:` label

## Links and click targets

- Give each resource one descriptive action, such as `Watch video` or the document title; the address stays in `href` and is never printed on the slide
- Keep the card, illustration and description passive; attach the action to the link or button, never to the whole card or section
- Keep a visible keyboard focus and an accessible label that names the destination
- Do not add a second link to a destination the slide already links

### Standard icon buttons

- Use the standard download button for file downloads, following [Downloads](#downloads), pattern-27
- Use the standard GitHub icon button for GitHub destinations when no visible text name is requested, following pattern-34; preserve an explicitly requested text label
- Use `ie-github-btn` with a local `media/brands/github-official.svg` carrying `ie-github-icon`
- Keep the shared 42 x 42 px button, 24 x 24 px mark, 8 px corner radius, 16 px heading gap, lime hover and visible 2 px keyboard-focus outline
- Place title-side links in `ie-title-with-link`; the existing `ie-title-with-download` heading class remains supported and can contain either control
- Choose `ie-github-btn--dark` on an actual dark surface; use the default treatment on a light surface, and check normal, hover and keyboard-focus contrast
- Use an anchor with a GitHub `href`, a destination-specific `aria-label`, a `title` tooltip, `target="_blank"` and `rel="noopener noreferrer"`; keep the mark's `alt=""` because the anchor names the action
- GitHub buttons navigate to their destination; reserve `download` and `data-download-source` for file downloads

```html
<h2 class="ie-title-with-link">Project resources
  <a class="ie-github-btn" href="https://github.com/OWNER/REPOSITORY"
     target="_blank" rel="noopener noreferrer"
     aria-label="Open the project repository on GitHub" title="Open repository on GitHub">
    <img class="ie-github-icon" src="media/brands/github-official.svg" alt="">
  </a>
</h2>
```

## Downloads

- The official download control is the compact title-side icon in pattern-27: `ie-title-with-download`, `ie-download-btn`, and the local `media/icons/tabler/download.svg` with `ie-download-icon`
- Place it beside the relevant heading; keep the 42 x 42 px button, 24 x 24 px glyph, 8 px corner radius, and 16 px title gap; resource cards and text links are not the default download button
- Choose the light treatment for an actual light surface and `ie-download-btn--dark` for an actual dark surface; inspect the rendered surface, including cards, gradients, and photos, rather than inferring contrast from the slide class
- Check the icon against its rendered background in normal, hover, and keyboard-focus states: minimum 3:1 contrast; keep a visible keyboard-focus outline of at least 2 px
- Contrast basis: [Web Content Accessibility Guidelines 2.2, non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html); the browser check measures rendered contrast and is not a full accessibility certification
- Existing professor-approved layout exceptions are listed narrowly by deck, slide, source, kind, count, and reason in `download-exceptions.json` and marked with `data-download-exception`; do not create or expand an exception without the professor's instruction
- Every control, including an exception, uses an anchor with an exact `download` filename, `data-download-source`, an accessible label, and a generated base64 `data:` URI; standard buttons also have a filename or file-type tooltip
- Generate and refresh payloads with `python scripts/sync_downloads.py`; never use a relative or external navigable URL, a new-window target, or an `onclick` handler for a download
- Prove the action with `scripts/check_browser_qa.py`: over both `file://` and HTTP, save the exact filename and source bytes with no popup, new tab, or same-tab navigation; an exception changes only presentation, never this behaviour
- See `instructions/ie_slide_examples.md` for the implementation and `instructions/browser_qa.md` for validation commands

## Interaction

- Reveal.js fragments only when the professor or the approved brief explicitly asks for a reveal sequence
- Speaker notes follow the Course Profile in `AGENTS.md` and `deck.config.json`; when forbidden, no `<aside class="notes">`, `class="notes"`, or hidden presenter comments
- `ie-tooltip` for optional one-sentence definitions of 12 words or fewer, with `tabindex="0"`, `data-tooltip`, and an `aria-label` holding the term and definition; never hide required meaning in a tooltip
- D3 is the chart library, loaded at a pinned version only in decks that use it; Mermaid diagrams render on Reveal `ready` and `slidechanged`
- See `instructions/ie_slide_examples.md` for working code, math, chart, diagram, download, alias, and roadmap snippets

### Image modal

- Use it for one optional, source-specific image that adds context or evidence; required evidence stays visible on the slide and in print
- The trigger is the exact takeaway strip, or the chart or figure that the modal enlarges; never the whole slide, a layout wrapper or an unrelated card
- A strip trigger keeps the shared "CLICK FOR IMAGE" pill; a `figure` trigger needs no pill, but shows a short visible cue such as `Click to enlarge` in its caption
- Use the shared `ie-image-modal-*` classes with `aria-controls`; `ie-components.js` wires click, Enter, Space, Escape, outside click and slide change, so add no local script
- Give the trigger `role="button"`, `tabindex="0"` and an action label; give the dialog `role="dialog"`, `aria-modal="true"`, `aria-hidden="true"` and a label
- Keep the dialog in the same section with a local image, and check it closed and open at 1600 x 900

## Code and live demo slides

Gallery pattern-33 is the reference; `instructions/ie_slide_examples.md`, section Live Demo Slide, holds the markup.

- Code, configuration files and terminal output always use the shared `ie-code` figure: a dark terminal-style panel with a file-name bar, 18 px monospace text and the shared highlight spans; never a screenshot of code and never a new highlight.js block
- A live demo or a code walkthrough uses the live demo slide: `ie-slide ie-dark ie-logo-tr`, `safe-frame safe-frame--dense`, a title starting with `Demo` (or `Demo N:`) of 3 to 7 words, one `ie-demo-lead` line, one `ie-demo-grid`, and one `ie-band ie-demo-band` takeaway
- The grid holds two columns: the change on the left as an `is-before` figure (dashed, faded, the code being replaced) above an `is-after` figure (lime top bar, the target), and the proof on the right as one `is-run` terminal figure with the real commands and their output; use `ie-demo-grid--wide-left` when the code lines are longer than the terminal lines, `ie-demo-grid--wide-right` when the After code is the widest
- A demo that only runs commands may replace the code column with an `ie-demo-legend` that explains the output; a demo whose output lines are wider than a column puts the terminal full width under the grid with `ie-demo-terminal`
- Every output line on a demo slide comes from actually running the code shown; shorten with `...`, never invent a result. Keep the runnable demo in the course's class exercises folder with a step-by-step demo script
- Place one demo slide after the explanation slides of each topic, so every topic closes with its proof; all demo slides in a block share the same layout, so nothing jumps between them
- Lines must fit their column without clipping: about 80 characters in the wide column, 52 in the narrow one, 78 in a full-width terminal at 17 px; shorten or split code instead of shrinking it, and keep `ie-auto-fit` at 0.85 or higher
- An annotated file on a light or dark slide (for example `config.yaml` or `.env`) uses the same `ie-code` figure, with `ie-tooltip` hot spots on the keys
- Build figures with `python scripts/code_figure.py` instead of hand-escaping code; slide-scoped CSS may only add margins or a font size between 17 and 19 px, never restyle the figure
- `data-teaching-mode="explanation"` marks a slide that only explains commands, and `"demo"` marks one that runs them; the static check rejects a Run it panel on the first and requires one on the second
- When a slide pairs commands with variants, use `data-command-comparison`, `data-command-summary` and `data-command-variants` so the check can match them in order

## Slide aliases

- Repeat an identical slide with `<section id="new-id" data-slide-ref="canonical-id"></section>`, never with copied HTML
- An alias points directly at a canonical slide, never at another alias, and keeps its own unique id
- Edit the canonical slide only; the resolver copies attributes and namespaces descendant ids per alias

## Assets

- Follow `instructions/asset_sourcing.md` for every icon, photo, logo, screenshot, or diagram
- Keep every icon in one rail, flow, or repeated family on the same Tabler variant and stroke width; the standard is `media/icons/tabler/thin/` at `stroke-width="1.25"`
- Store assets locally in optimised files; no runtime hotlinks and no embedded base64 images
- Reusable backgrounds are exactly 1600 x 900 px, resized with centre-crop in their original format; keep originals in Git history before replacing

## Logos

- `logos/ie-scitech-horizontal-light-accent.svg` over light, white, or clear regions
- `logos/ie-scitech-horizontal-dark-accent.svg` over dark regions
- On mixed backgrounds, choose from the actual region beneath the logo
- Never add the school name as text next to the logo; the lockup contains it

## Protected files

Do not modify `ie-reveal-fit.js`, `slide-aliases.js`, `ie-components.js`, `logos/`, or `backgrounds/` unless the task is explicitly about them.
