---
name: scientific-schematics
description: "Create publication-quality vector architecture diagrams, especially ML pipelines (data ingestion, feature stores, training, evaluation, model registry, serving, monitoring, retraining loops), plus model architectures, system/block diagrams and flowcharts. Claude draws them in TikZ, renders to PDF/PNG, reviews each render against a quality threshold, and refines until it passes. Use when the user asks for an architecture diagram, pipeline diagram, system diagram, schematic or flowchart for a paper, report, README, resume project, poster or slides."
---

# Scientific Schematics (TikZ, ML pipelines first)

Turn a description of a system into a clean vector diagram, then review and refine it until it clears the quality bar for where it will be used. Everything is drawn in TikZ by Claude: exact labels, vector output, fully offline. No AI image generation.

Output goes in `figures/` under the user's current project unless they name another place. Each figure keeps its `.tex` source next to the `.pdf` and `.png`.

## Files

- `templates/ml_pipeline.tex`: two-lane ML pipeline (offline training / online serving) with the shared style set. **Start every ML pipeline diagram from this file.**
- `templates/model_arch.tex`: transformer encoder block, bottom to top, with tensor shapes on arrows and residuals routed left of the stack. Start model architecture figures here.
- `templates/flowchart.tex`: PRISMA-style top-to-bottom flowchart with exclusions branching right. Start CONSORT/PRISMA and other process flowcharts here.
- `scripts/render_tikz.py <file.tex> [--dpi 300]`: compiles to `<name>.pdf` and a `<name>.png` preview in the same folder; on failure prints only the LaTeX errors.

## Visual vocabulary for ML pipelines

Use these styles (defined in the template) consistently so a reader learns them once:

| Style | Shape / color | Use for |
|---|---|---|
| `proc` | blue rounded box | compute steps: ETL, validation, feature engineering, evaluation, inference service, batch jobs |
| `store` | orange cylinder | anything persistent: data lake, warehouse, feature store, model registry, vector DB, artifact store |
| `model` | green, bold | training / the model itself (one or two per diagram, it's the focal point) |
| `ext` | dashed white box | outside actors: users, clients, upstream systems, third-party APIs |
| `data` | thin white box | intermediate quantities passed between steps (fluxes, embeddings, features, uncertainty signals) |
| `gate` | yellow box | weighting / routing decisions (mixing weights, confidence gates, selectors) |
| `mon` | purple box | logging, monitoring, drift detection, alerting, human review |
| `arr` | solid arrow | data or control flow; label with what flows (`features`, `batch`, `gRPC`) when not obvious |
| `feedback` | dashed vermilion arrow | loops back upstream: retraining triggers, active learning, human feedback |
| `train` | dashed vermilion arrow | training-only inputs (targets, pretraining data) in a prediction-time figure; add a legend |
| `lane` | light gray panel with bold title | phase or environment boundaries: offline/online, train/serve, edge/cloud, per-team ownership |

Color always pairs with shape (cylinder vs box vs dashed), so the figure survives grayscale and colorblind viewing.

## Layout rules

- Main flow left-to-right inside each lane; lanes stacked top-to-bottom (offline above online).
- Align lanes on shared columns (`at={(train |- row2)}`) so the panels have the same width and vertical arrows are straight.
- Components shared between lanes (feature store, registry) sit between lanes or on the boundary.
- Give every node its own entry point when two arrows enter it (`[xshift=±5mm]node.north`). Never let two different flows merge into one line.
- Route feedback loops around the outside of the lanes, not through other nodes.
- 5-7 nodes per row max. If more, split into sub-stages or make a second figure; a pipeline figure that needs zooming has failed.
- Labels: `\footnotesize` for nodes, `\scriptsize` for arrow labels, never smaller. Name components generically ("Feature store") and put the specific tool in a second line only if it matters ("Feature store\\(Feast)").

## Quality thresholds

| Target | Threshold |
|---|---|
| journal | 8.5 |
| conference, thesis, grant | 8.0 |
| preprint, report, README, default | 7.5 |
| poster | 7.0 |
| slides | 6.5 |

Max 3 render iterations unless the user asks for more.

## Review rubric (0-2 each, total out of 10)

Open the PNG with Read after every render and score:
1. **Accuracy**: every component the user named is present, flows go the right direction, nothing invented.
2. **Clarity**: you can trace the main path in one pass; offline vs online (or other phases) obvious.
3. **Labels**: all present, spelled right, none clipped or sitting on top of a line.
4. **Layout**: aligned columns, no overlaps, no merged arrows, no arrows crossing nodes, lanes equal width.
5. **Look**: consistent styles from the vocabulary above, white background, balanced whitespace.

Log each review to `figures/<name>_review.json` (`iteration`, `score`, `strengths`, `issues`, `verdict`). Be strict: a wrong component, a misspelled label, or two flows merged into one line caps the score at 7.

## Starting from the user's sketch (preferred input)

The user often sketches the diagram in a quick tool and asks Claude to formalize it. Accept any of these, best first:

| Input | How to read it |
|---|---|
| **Lucidchart (user's main tool)**: *File → Export → CSV of Shape Data* **plus** a PNG export of the same page | The CSV gives the exact topology: one row per shape or line. Read the header first; expect columns like `Id`, `Name` (shape type), `Contained By` (container/lane), `Line Source`, `Line Destination`, `Source Arrow`, `Destination Arrow`, `Text Area 1..n` (labels). Rows with a `Line Source`/`Line Destination` are arrows; their `Text Area` is the arrow label. Shape names like `Database`/`Cylinder` → `store`, containers/swimlanes → `lane`, dashed lines → `feedback`. The CSV carries no positions, so read the PNG for the arrangement. If only one is given: CSV alone → choose the layout yourself; PNG alone → treat as a screenshot (below). `.vsdx` and `.svg` exports also work (vsdx is a zip of XML with text and connections; svg has text and positions). |
| draw.io / diagrams.net `.drawio` or `.xml` | Parse the XML: each `mxCell` with `vertex="1"` is a node (`value` = label, `mxGeometry` x/y/width/height = position), `edge="1"` cells are arrows (`source` → `target`, `value` = arrow label). Shapes: `shape=cylinder*` → `store`, `dashed=1` → `ext` or `feedback`, swimlane/container cells → `lane`. Uncompressed: if `<diagram>` holds base64 text, it's deflate-compressed; decode with `base64` + `zlib.decompress(data, -15)` + URL-unquote. |
| Excalidraw `.excalidraw` (JSON) | `elements[]`: rectangles/ellipses/diamonds are nodes; `text` elements with `containerId` give their labels; `arrow` elements use `startBinding.elementId` / `endBinding.elementId` for source/target. Frames → lanes. |
| Mermaid (`flowchart LR ...`) | Nodes and edges are explicit; `subgraph` → lane; `[(name)]` → `store`; `-.->` → `feedback`. |
| PNG/JPG screenshot, whiteboard photo, hand sketch | Read the image; transcribe nodes, labels and arrows into a list and **show the list to the user to confirm** before drawing, since handwriting and arrow endpoints are easy to misread. |

Formalizing rules:
- **Keep the user's topology and intent; improve the geometry.** Same components, same connections, same rough left/right/top/bottom arrangement. Snap to aligned rows/columns, equalize sizes, apply the visual vocabulary, and fix label spelling and capitalization.
- Infer the style of each node from its role (a box labeled "Postgres" is a `store` even if they drew a rectangle). Mention these reclassifications in the review.
- Don't add or drop components. If the sketch looks wrong or incomplete (an arrow with no target, a model never deployed), ask; don't silently "fix" the architecture.
- Save the original sketch next to the output (`figures/<name>_sketch.*`) so the source of truth is kept.

## Workflow

1. **Spec.** If the user gave a sketch, build the spec from it (see above). List components, how data moves between them, which lane each belongs to, feedback loops, target (paper/README/slides) and width (single column ~89 mm, double ~183 mm, README ~any). If the user points at code or a repo, read it to get the real components instead of guessing. Ask only if something essential is missing.
2. **Draft.** Copy `templates/ml_pipeline.tex` to `figures/<name>.tex`, replace nodes and arrows, keep the styles.
3. **Render**: `python3 <skill dir>/scripts/render_tikz.py figures/<name>.tex` (skill dir is `~/.claude/skills/scientific-schematics` in Claude Code; on claude.ai use the folder this SKILL.md was loaded from). Needs `pdflatex` with TikZ and `pdftoppm`; if missing, install `texlive-latex-extra`/`poppler-utils` or tell the user.
4. **Review** with the rubric and log it. Tell the user the score and the main issues in a line or two.
5. **Refine** if below threshold: fix the specific issues in the `.tex` and re-render. Stop when it passes or after 3 iterations.
6. **Deliver**: paths to `.pdf` (for LaTeX), `.png` (for README/slides), final score, and a snippet:
   ```latex
   \begin{figure}[t]\centering
   \includegraphics[width=\linewidth]{figures/<name>.pdf}
   \caption{...define every abbreviation...}\label{fig:<name>}
   \end{figure}
   ```
   For a README: `![<name>](figures/<name>.png)`.

## Other diagram types

The same styles and workflow cover model architectures (layers as `proc`, tensor shapes as arrow labels, residual connections as curved `arr` with `bend left`), system/block diagrams, and flowcharts (CONSORT/PRISMA: `proc` boxes top-to-bottom, exclusions to the right). Start from `templates/model_arch.tex` or `templates/flowchart.tex`; they use the same styles. For other block diagrams, start from `templates/ml_pipeline.tex` and delete the lanes if not needed.

## Splitting into several figures

When a sketch or method has both a training story and a prediction story, make separate figures: one **prediction-time** figure (how one output is computed; matches the method's equation) with training-only sources as dashed `train` arrows, and one **data/training** figure using lanes per stage. Mixing the two in one row of boxes is the most common sketch mistake. Cross-reference them in captions instead of duplicating steps.

When formalizing from a written method (paper, proposal), check the sketch against the text and list mismatches to the user before drawing: missing components, wrong anchoring (what is added to what), training data drawn as a runtime input, typos in names.

## Pitfalls

- `cylinder` nodes are narrower than boxes at the same `text width`; that's expected. Align on centers, not edges.
- `-|` / `|-` paths put labels at the corner by default; use `pos=0.25`-`0.3` to slide a label onto the straight part.
- Hyphenated words in nodes ("sur-rogate") look broken; the template sets `\hyphenpenalty=10000`. If a word still won't fit, shorten the label rather than shrinking the font.
- Don't invent style macros like `{\sub ...}`; TikZ styles aren't commands. Use `{\scriptsize ...}` inside node text.
- Arrows that leave a lane (e.g. a routed-under arrow) mean the lane `fit` needs an extra coordinate below them.
- Facts in the figure (ensemble sizes, case counts) must come from the user's sketch or text; flag any you had to assume.
- If `pdflatex` errors on `\&` or `_`, escape them in node text (`\&`, `\_`).
