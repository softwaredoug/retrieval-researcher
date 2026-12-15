# HTML slide-deck template for coding agents

Use this guide when creating educational HTML slides. Treat the HTML, CSS,
JavaScript, and fonts in `slides/` as reference assets. Keep this guide outside
`slides/`; it is agent instructions, not a page to publish. The result should
be a standalone static site that works in a browser, with or without Livepage.

## Purpose and philosophy

Build a **visual storyboard**, not a document chopped into presentation-sized
paragraphs. Teach one idea at a time by changing a diagram, table, or code
example in a sequence of deliberate steps.

- Prefer diagrams, spatial relationships, annotated code, and concrete
  examples over explanatory prose.
- Keep slide copy short. A title, a few labels, and one concise note are
  usually enough.
- Give each animation step a teaching purpose: introduce an object, reveal a
  relationship, compare a result, or make a trade-off visible.
- Reuse the same example and visual objects across neighboring slides when
  that helps learners see what changed.
- Use a specific, memorable example instead of abstract placeholders.
- Use sketches and pseudocode when they communicate the idea better than a
  complete runnable program. Label illustrative numbers and behavior honestly.
- Keep the deck understandable without animation: the initial state and each
  revealed state should have clear meaning.

Before implementing a deck, write a short storyboard: for each slide, state
its teaching point, what is on screen, and what each forward step reveals. If a
slide cannot be described visually, reconsider whether it belongs in the deck.

## Visual language

Use the supplied `slides.css` and related CSS as a design vocabulary, not as a
topic-specific visual identity. Keep or adapt its underlying language:

- **Warm paper background** with generous space and soft, restrained texture.
- **Dark forest-green ink** for text and high-contrast code panels.
- **Sage and mint** for diagrams, supporting surfaces, and relationships.
- **Muted rust/orange** for the primary accent, active marks, and emphasis.
- **Cream cards and diagram boards** with fine sage borders and subtle shadows.
- **Locally served typography:** Manrope for display headings, DM Sans for body
  copy, and DM Mono for code, labels, and small technical details.
- Responsive layouts that remain legible on narrow screens and avoid
  horizontal overflow except inside intentionally scrollable code or tables.

Favor consistent visual grammar over adding decorative styles. For example,
use color consistently for the same entity throughout a sequence, and reserve
the accent color for the most important current action or object.

### Attribution footer

Place a small attribution on the root index and every unit deck. On unit
slides, keep it fixed at the **bottom left**, just above the bottom navigation.
On the index, place it at the end of the page content. Follow the reference
deck's credit:

> (C) Doug Turnbull (authored with help from GPT-6 Luna + Sol)

Link “Doug Turnbull” to <http://softwaredoug.com>. Use the understated
`site-credit deck-credit` styling from `slides.css`; the credit should remain
readable but not compete with the slide. Keep enough space above the navigation
so the footer and slide content do not overlap, including on narrow screens.
When adapting this template for a different author or project, update the
attribution rather than leaving an incorrect credit.

### Code annotations

When explaining code, use numbered callouts: keep code in a dark panel and put
short numbered explanations beside the relevant block. Draw a restrained
outline around the relevant code area when it is revealed. Keep the code itself
plain; do not flash it, add shaded line-by-line highlights, or turn it into a
syntax-coloring showcase.

### Diagrams and animation

Use SVG or HTML diagrams for vectors, graphs, data flow, tables, queues, and
other domain objects. For 3D concepts, a clear illustrative SVG projection is
often enough; label it as a projection or sketch when appropriate.

Animation should be **discrete and user-controlled**:

- The bottom navigation has Back and Forward controls and a slide-jump menu.
- Forward reveals the next meaningful step, then advances to the next slide.
- Back hides the current step, then returns to the previous slide when already
  at the first step.
- Arrow keys mirror Back and Forward. Scroll can move between slides.
- Never autoplay. Do not add a separate play control.
- Respect `prefers-reduced-motion`; the story and controls must still work
  without decorative transitions.
- Give each slide a stable fragment identifier so its URL can be bookmarked.

Use the supplied deck JavaScript and its `data-step`, `data-reveal`, and
`data-event` conventions when adapting the existing animation system. Keep
animation code small and deterministic. Avoid requiring a framework or a build
step just to render the slides.

## HTML and Livepage compatibility

Slides must be plain, static HTML. They should render correctly when served by
`python -m http.server`, GitHub Pages, or another basic static server. Livepage
adds an optional editor at request time; it must not be required for normal
rendering.

### Use meaningful, stable HTML

- Put text in normal HTML text nodes, not in images, canvas drawings, SVG text
  alone, or strings created only by JavaScript.
- Use semantic text blocks: headings (`h1`–`h6`), paragraphs (`p`), list items,
  captions, and table cells.
- Use inline tags such as `em`, `strong`, `code`, and `a` for inline meaning
  and formatting. Keep the underlying text in the HTML source.
- Use structural elements such as `main`, `section`, `header`, and `div` to
  group layout, not as a substitute for headings and paragraphs.
- Use explicit opening and closing tags. Give each slide a stable `id`; unique
  IDs on every editable text element are not required.
- Keep markup reasonably shallow and separate neighboring labels or concepts
  into their own elements when they are meant to be edited independently.

### How double-click editing chooses a target

Livepage chooses a coherent text block, rather than blindly editing only the
smallest node under the pointer:

1. A click inside a heading or paragraph selects that entire heading or
   paragraph, including any inline emphasis. It does not climb to the
   surrounding layout container.
2. A click inside an inline element within a generic wrapper (such as `div`)
   joins the wrapper only when the wrapper has its own non-whitespace direct
   text and otherwise contains inline content. For example,
   `<div>foo bar <span>baz</span></div>` is one edit target.
3. When inline-only siblings may be separate labels or phrases, the clicked
   inline element is the default target. The editor can offer **Edit parent**
   to expand the target explicitly.
4. A structural container holding separate blocks is never the default target.
   For example, clicking the `h1` in `<div><h1>Title</h1><p>Body</p></div>`
   edits the heading, not the outer `div`.

The selected block is outlined while editing. When text changes inside a block
with inline markup, the editor preserves the existing inline elements and
attributes; replacement text is literal text, not HTML. Prefer simple inline
markup around whole words or phrases so existing formatting has an intuitive
place to remain after edits.

Keep animated content that is constructed only by JavaScript out of editable
copy. It can still be an excellent visualization, but Livepage cannot persist
edits to text that does not exist in the source HTML. Keep headings, notes, and
code explanations in the original HTML.

See the [Livepage selection behavior guide](https://github.com/softwaredoug/livepage/blob/main/docs/element-selection.md)
for more examples and edge cases.

## Suggested repository structure

Every slide site needs an **index page at the root**. The root index introduces
the course or collection and links to its units. A unit is a standalone HTML
deck page; it can contain one slide or a sequence of related slides with
fragment links between them. For example, the Vector Bench starter's
`index.html` links to `pca.html` and `kmeans.html`, each a separate unit. The
Ipsum starter similarly has an `index.html` linking to `ipsum.html`.

For a course site, use the index's upper area for a concise course intro and an
instructor bio card at the upper right. The supplied index includes a local
headshot, role, short biography, and links to the instructor's blog and social
profiles. Keep the headshot in the published assets (for example,
`images/doug-turnbull.jpg`) so it works offline and on GitHub Pages. Replace
the image, biography, and links when adapting the template for a different
instructor.

Make the index useful, not just a list of filenames: give the collection a
title and short introduction, group links under a clear “Units” or “Sections”
heading, and give each link a readable unit title and one concise description.
Use relative links such as `href="pca.html"` so local preview and GitHub Pages
project URLs both work.

Keep all content intended for the published site in a top-level `slides/`
directory. The *contents* of `slides/`, not the repository root and not the
directory named `slides`, will be the root of the published website. This means
`slides/index.html` is the site home/index and each unit is linked from it:

```text
my-course/
├── .github/
│   └── workflows/
│       └── pages.yml
├── docs/                  # planning notes; not published
├── experiments/           # source code, if the course has it
└── slides/                # entire static website published at the URL root
    ├── index.html         # course/deck index
    ├── slides.css
    ├── deck.js
    ├── fonts/
    ├── assets/
    ├── pca.html           # unit 1
    ├── pca.css
    ├── kmeans.html        # unit 2
    └── kmeans.js
```

For a GitHub project repository named `my-course` owned by `OWNER`, the site
URL is typically `https://OWNER.github.io/my-course/`. `slides/index.html`
becomes that URL's home page; unit pages such as `slides/pca.html` and
`slides/kmeans.html` are linked from that index and published at
`https://OWNER.github.io/my-course/pca.html` and
`https://OWNER.github.io/my-course/kmeans.html`.

Use paths relative to the HTML file, for example `href="pca.html"` or
`src="assets/diagram.svg"`. Do not prefix links with `/slides/`: the published
site serves the *contents* of that directory at its site root. Relative paths
also work on GitHub Pages project sites, whose URL includes the repository
name.

## GitHub Pages deployment

Configure the repository to publish using **GitHub Actions** (Repository
Settings → Pages → Build and deployment → Source → GitHub Actions). Add a
workflow such as `.github/workflows/pages.yml`:

```yaml
name: Deploy slides to GitHub Pages

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v3
        with:
          path: slides
      - id: deployment
        uses: actions/deploy-pages@v4
```

The `path: slides` setting is important: it uploads that directory's contents
as the Pages artifact root. Keep workflow files and development notes outside
`slides/` so they are not part of the published site.

After pushing to `main`, check the Actions run and open the Pages URL shown in
the deployment. Test both the index and a nested deck page. Check that CSS,
scripts, fonts, images, navigation, and fragment links all load on the project
site path.

## Local development and verification

From the repository root, serve the same directory that Pages will publish:

```sh
python -m http.server --directory slides 8000
```

Open <http://localhost:8000/>. To edit text and save it back to the HTML source,
run Livepage against that directory instead:

```sh
livepage slides
```

Then double-click a heading, paragraph, or code element. These are two
alternative local servers; do not run both on the same port. Livepage injects
the editor only into its HTTP responses and does not add editor code to the
committed slide files.

Before publishing, verify:

- The root index links to every intended unit, and each unit deck has a clear
  title and stable slide anchors.
- Each slide has a stable ID and the navigation identifies it meaningfully.
- Forward and Back reveal the intended steps without autoplay.
- The complete deck remains understandable with reduced motion and without
  interacting with every animation.
- Keyboard navigation, narrow screens, code overflow, and color contrast are
  usable.
- Double-click edits the intended text block and saves through Livepage.
- The same pages render without Livepage, and all assets load from the
  published project URL.

## Assets and attribution

The included visual language, instructor bio, headshot, and examples are adapted
from the Vector Bench slide deck at <https://softwaredoug.github.io/vector-bench/>.
Treat them as inspiration and a starting point: replace course-specific names,
examples, instructor details, labels, and technical content with material for
the new repository.

The bundled Manrope, DM Sans, and DM Mono font files include their SIL Open
Font License notices in `fonts/`. Keep those notices with the font files if
you copy them. Check the source and license of any other copied content,
images, diagrams, or code before publishing.
