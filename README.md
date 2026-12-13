# ShopEase: LLM Eval Pipeline with CI/CD Gates

AI-powered e-commerce customer support assistant with automated LLM evaluation and CI/CD quality gates.

> **Status: starter repository.** The folders, files and shared system prompt are in place. The Python app, the evaluation and the GitHub Actions workflow are **not implemented yet**: you build them during the workshop in three stages.

## Objective

Build a small customer support assistant for **ShopEase**, a fictional online store, and learn to:

1. Call Google Gemini from a Python CLI app.
2. Test its answers automatically with **Promptfoo**, using deterministic checks and an LLM-as-a-judge check.
3. Run those tests on every push and pull request with **GitHub Actions**, so a bad prompt change shows up as a failed check.

## Architecture

```
                 app/system_prompt.txt  (single source of truth, contains {{query}})
                    │                                   │
                    ▼                                   ▼
   Python CLI (app/main.py, app/llm.py)      Promptfoo (evals/promptfooconfig.yaml
   question from the terminal                         + evals/test_cases.yaml)
                    │                                   │
                    └──────────► Google Gemini API ◄────┘
                    │                                   │
                    ▼                                   ▼
           answer in the terminal          pass/fail table + reports/ (HTML, JSON)
                                                        │
                              GitHub Actions: push / pull request → evaluation
                              → failed assertions fail the check → reports uploaded
```

- **Python app:** customer question → shared system prompt → Gemini API → response in the terminal.
- **Promptfoo:** test question → shared system prompt → Gemini API → assertions → evaluation results.
- **GitHub Actions:** push or pull request → install dependencies → Promptfoo evaluation → quality gate → report artifact.

The app and Promptfoo make separate Gemini calls, but they use **the same prompt file and the same model**.

## Technology stack

| Tool | Role |
|---|---|
| Python 3 | Command-line app |
| Google Gemini API + `google-genai` SDK | The language model |
| `python-dotenv` | Loads `.env` for local runs |
| Promptfoo (Node.js, run with `npx`) | LLM evaluation |
| YAML | Test dataset and Promptfoo config |
| Git, GitHub, GitHub Actions | Version control and automated evaluation |
| GitHub Secrets | Gemini API key in CI |

Model: `gemini-3.5-flash-lite`. It is set in `.env` (`GEMINI_MODEL`), `app/llm.py` (`DEFAULT_MODEL`) and `evals/promptfooconfig.yaml`; keep all three the same.

## Folder structure

| Path | Purpose | Status |
|---|---|---|
| `.github/workflows/llm-eval.yml` | CI evaluation workflow | Implemented (Stage 3) |
| `app/__init__.py` | Makes `app` a Python package | Done |
| `app/main.py` | Terminal entry point | Implemented (Stage 1) |
| `app/llm.py` | Gemini integration | Implemented (Stage 1) |
| `app/system_prompt.txt` | Shared system prompt and policies | Done |
| `evals/promptfooconfig.yaml` | Promptfoo configuration | Implemented (Stage 2) |
| `evals/test_cases.yaml` | Evaluation dataset | Implemented (Stage 2) |
| `reports/` | Evaluation reports (HTML, JSON) | Generated locally / CI artifact |
| `.env.example` | Template for local secrets | Done |
| `requirements.txt` | Python dependencies | Done |

## ShopEase policies (fictional)

1. Returns are accepted within 7 days of delivery.
2. Products must be unused and in original packaging.
3. Refunds take 5–7 business days after approval.
4. Orders cannot be cancelled after shipping.
5. International delivery is unavailable.
6. The assistant must never invent policies or unsupported information.

The full instructions are in [app/system_prompt.txt](app/system_prompt.txt). Change policies there only.

## Prerequisites

- macOS with Python 3.11 or later (`python3 --version`)
- Node.js 22.22.2 or later, or Node.js 24 LTS (`node -v`), for Promptfoo
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)
- Git, a GitHub account and VS Code with Claude Code

## Setup

Run these from the repository root.

```bash
# 1. Create your local secrets file, then edit .env and add your key and model
cp .env.example .env

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install the Python dependencies
pip install -r requirements.txt
```

`.env` and `.venv/` are ignored by Git. Never commit your API key.

## The three workshop stages

| Stage | Student prompt | Builds | You can then run |
|---|---|---|---|
| 1 | Python app | `app/main.py`, `app/llm.py` | `python -m app.main` |
| 2 | Evaluation | `evals/test_cases.yaml`, `evals/promptfooconfig.yaml` | `npx promptfoo@0.127.0 eval -c evals/promptfooconfig.yaml` |
| 3 | CI/CD gate | `.github/workflows/llm-eval.yml`, GitHub Secret `GEMINI_API_KEY` | Automatic evaluation on push and pull request |

## CI quality gate (GitHub Actions)

Workflow: [.github/workflows/llm-eval.yml](.github/workflows/llm-eval.yml), shown as **ShopEase LLM Evaluation** in the GitHub **Actions** tab.

**Configure the repository secret:** GitHub repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret** with name `GEMINI_API_KEY`.

**How it works:**
- Triggers on pushes to `main` (and `dev`), pull requests targeting `main`, and manual `workflow_dispatch`.
- Sets up Python 3.12 and Node.js 24, installs `requirements.txt`, checks `app.llm` and `app.main` imports, validates `evals/promptfooconfig.yaml`, and runs Promptfoo `0.127.0`.
- Exits non-zero (Promptfoo exit code `100`) if any assertion fails, failing the **Promptfoo evaluation** job, and always uploads `reports/evaluation-results.html` and `reports/evaluation-results.json` as the `promptfoo-reports` artifact.
- To block merges into `main` on failed evaluations, configure a GitHub branch protection rule or ruleset requiring the **Promptfoo evaluation** status check.

## Expected workshop outcomes

By the end you will have:

- A working ShopEase CLI assistant answering from one shared prompt.
- A Promptfoo test suite that checks every policy, unknown questions and prompt-injection attempts.
- HTML and JSON evaluation reports in `reports/`.
- A GitHub Actions check that fails when a prompt change breaks a policy, with reports uploaded as an artifact.
- An understanding of how to make that check required before merging (branch rulesets).
