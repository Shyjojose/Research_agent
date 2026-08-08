# Research Agent

This repository contains a research agent scaffold that spawns parallel subagents (researcher, verifier, analyzer) per task, collects their outputs as Markdown, and produces an aggregated HTML report for easy viewing.

**Architecture Overview**

- The system follows a supervisor → router → per-task subgraph pattern. Each task runs a small loop: researcher -> verifier -> verifier router -> aggregate. The supervisor collects per-task markdown and reduces state into a final combined document.
- Visual diagram (Mermaid):

```mermaid
graph TD
    START([START])
    Plan[supervisor_plan_node]
    Router{parallel_router}
    Research[researcher_node]
    Verify[verifier_node]
    V_Router{verifier_router}
    Aggregate[aggregate_markdown]
    Combine[supervisor_combine_node]
    Analyze[analyzer_node]
    END([END])
    START --> Plan
    Plan --> Router
    Router -.->|Send payload per SubTask| Research
    Research --> Verify
    Verify --> V_Router
    V_Router -->|Loop: status != success & count < 2| Research
    V_Router -->|Exit: success or max loops reached| Aggregate
    Aggregate -->|State Reducer Accumulation| Combine
    Combine --> Analyze
    Analyze --> END
```

**Goal**: ensure the final output is a single Markdown document containing all subagent outputs and an HTML file that renders that Markdown for human review.

**Repository layout (created files)**
- `.github/` — GitHub helpers and CI workflow.
- `.gemini-cli/` — Gemini CLI config template for model integration.
- `scripts/collect_markdown.py` — helper to gather Markdown files and render HTML.
- `templates/aggregate.html` — basic HTML wrapper used when generating the report.

**How to generate the final report**

1. Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

run python3 -m src.main | tee output_general_intelligence/run.log
watch live in another terminal tail -f output_general_intelligence/run.log

3. Run the collector. By default it searches the repository for Markdown files and writes `output/combined.md` and `output/combined.html`.

```bash
python3 scripts/collect_markdown.py --out output/combined
```

4. Open the HTML file in your browser:

```bash
open output/combined.html
```

**Collector behavior**
- It finds Markdown files recursively, excluding common meta folders (`.git`, `.github`, `.venom`, `.venv`, `.mypy_cache`).
- Each file is appended with a level-1 heading that includes its relative path for traceability.
- The generated HTML uses `templates/aggregate.html` as a simple wrapper.

**Customizing**
- To change which files are included, pass one or more `--src` arguments to `collect_markdown.py` (e.g., `--src subagents --src src/prompt`).
- To change the HTML template, edit `templates/aggregate.html`.

**Next steps I can help with**
- Scaffold per-language CI (Node/Python) in `.github/workflows/ci.yml`.
- Add README badges, CODEOWNERS, or issue templates.
- Wire the Gemini CLI config to actual automation scripts.
