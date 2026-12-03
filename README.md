# scientific-schematics

A Claude skill that turns a description, sketch, or codebase into a publication-quality vector diagram. Claude draws the figure in TikZ, renders it to PDF and PNG, scores the render against a quality rubric, and refines it until it clears the threshold for its destination (journal, conference, README, poster, slides).

It is tuned for ML pipelines (data ingestion, feature stores, training, evaluation, model registry, serving, monitoring, retraining loops) and also handles model architectures, system/block diagrams, and flowcharts.

![Example ML pipeline](examples/ml_pipeline.png)

*The bundled ML pipeline template rendered as-is: [`examples/ml_pipeline.tex`](examples/ml_pipeline.tex) → [PDF](examples/ml_pipeline.pdf).*

| Model architecture | Flowchart |
|---|---|
| ![Transformer encoder block](examples/model_arch.png) | ![PRISMA flowchart](examples/flowchart.png) |
| [`model_arch.tex`](examples/model_arch.tex) · [PDF](examples/model_arch.pdf) | [`flowchart.tex`](examples/flowchart.tex) · [PDF](examples/flowchart.pdf) |

## Features

- **Vector output, exact labels.** Everything is TikZ; no AI image generation, fully offline.
- **Consistent visual vocabulary.** Compute steps, stores, models, external actors, gates, monitoring, and feedback loops each have a fixed shape and Okabe-Ito color, so figures survive grayscale and colorblind viewing.
- **Self-review loop.** Each render is scored 0–10 on accuracy, clarity, labels, layout, and look, logged to `figures/<name>_review.json`, and refined (max 3 iterations by default).
- **Sketch formalization.** Accepts Lucidchart CSV + PNG exports, draw.io XML, Excalidraw JSON, Mermaid, or a screenshot/whiteboard photo, and keeps your topology while cleaning up the geometry.

## Requirements

- `pdflatex` with TikZ (`texlive-latex-extra` on Debian/Ubuntu, MacTeX on macOS)
- `pdftoppm` (`poppler-utils` / `brew install poppler`)
- Python 3

```bash
sudo apt install texlive-latex-extra poppler-utils
```

## Install

### Claude Code (plugin)

This repo is its own plugin marketplace:

```bash
claude plugin marketplace add sweekrit-b/scientific-schematics
```

```bash
claude plugin install scientific-schematics@scientific-schematics
```

### Claude Code (plain skill)

```bash
git clone https://github.com/sweekrit-b/scientific-schematics.git
```

```bash
cp -r scientific-schematics/skills/scientific-schematics ~/.claude/skills/
```

### claude.ai

Download `scientific-schematics.zip` from the latest GitHub release and upload it under **Settings → Capabilities → Skills**. To build the zip yourself:

```bash
mkdir -p dist && (cd skills && zip -r ../dist/scientific-schematics.zip scientific-schematics)
```

## Examples

Ask Claude in plain language. The skill triggers on requests for architecture, pipeline, or system diagrams, schematics, and flowcharts.

**1. ML pipeline for a README**

> Draw an architecture diagram for my recommender: events land in S3, a Spark job builds features into Feast, we train a two-tower model nightly, evaluate it, and push passing models to MLflow. Online, the API pulls features from Feast and serves from the registry. Drift monitoring triggers retraining.

Output: `figures/recsys_pipeline.{tex,pdf,png}` plus a review log, scored against the 7.5 README threshold.

**2. Diagram from your code**

> Look at this repo and make a pipeline diagram of how data moves from ingestion to the served model. It's for the paper's Methods section.

Claude reads the code to find the real components, then targets the 8.0 conference threshold.

**3. Formalize a Lucidchart sketch**

> Here's my Lucidchart export (`arch.csv` and `arch.png`). Turn it into a clean figure for my thesis.

The CSV gives exact nodes and arrows; the PNG gives the arrangement. The original sketch is saved next to the output as `figures/<name>_sketch.*`.

**4. Model architecture**

> Make a figure of a ViT encoder block: patch embedding, LayerNorm, multi-head attention, residual, LayerNorm, MLP, residual. Show tensor shapes on the arrows. Single column width.

Starts from `templates/model_arch.tex`: layers become `proc` boxes, shapes become arrow labels, residuals route around the stack.

**5. Flowchart**

> PRISMA flowchart: 1,240 records identified, 310 duplicates removed, 930 screened, 812 excluded on title/abstract, 118 full-text assessed, 47 excluded (wrong population 21, no outcome 26), 71 included.

Starts from `templates/flowchart.tex`: boxes run top to bottom with exclusions branching right.

### Using the output

LaTeX:

```latex
\begin{figure}[t]\centering
\includegraphics[width=\linewidth]{figures/recsys_pipeline.pdf}
\caption{Recommender training and serving pipeline.}\label{fig:recsys_pipeline}
\end{figure}
```

Markdown:

```markdown
![recsys_pipeline](figures/recsys_pipeline.png)
```

### Rendering by hand

The render script works on its own:

```bash
python3 skills/scientific-schematics/scripts/render_tikz.py examples/ml_pipeline.tex --dpi 300
```

It writes `ml_pipeline.pdf` and `ml_pipeline.png` next to the `.tex` and prints only the LaTeX errors on failure.

## Development

```bash
python3 tests/test_render.py
```

The smoke test compiles every template in `templates/` and checks that a broken file reports its LaTeX error. CI (`.github/workflows/ci.yml`) runs it on every push and pull request.

To release, bump `version` in `.claude-plugin/plugin.json`, commit, and push a matching tag. The release workflow fails if the tag and version differ.

```bash
git tag v1.0.0 && git push origin v1.0.0
```

## Layout

```
.claude-plugin/
  plugin.json             Claude Code plugin manifest
  marketplace.json        lets this repo act as a plugin marketplace
  icon.svg                plugin icon
.github/workflows/
  ci.yml                  renders every template on push
  release.yml             attaches the claude.ai zip to tagged releases
skills/scientific-schematics/
  SKILL.md                instructions Claude follows
  scripts/render_tikz.py  .tex -> .pdf + .png
  templates/              ml_pipeline, model_arch, flowchart starting points
tests/test_render.py      smoke test
examples/                 rendered templates
```

## More skills

- [resume-tailor](https://github.com/sweekrit-b/resume-tailor): tailored one-page LaTeX resumes and cover letters, built only from your own Experience List.

## License

MIT
