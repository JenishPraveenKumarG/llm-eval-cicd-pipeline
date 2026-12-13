# ShopEase LLM Eval Pipeline — Project Guide

A practical template showing how to **test an AI/LLM application automatically and gate changes with GitHub Actions**, just like unit tests in traditional software engineering.

---

## 1. What problem does this solve?

In regular software, automated tests catch bugs before code reaches production.  
In LLM applications, changing a single sentence in a system prompt—or upgrading a model—can silently break company rules, cause hallucinations, or open prompt-injection holes.

This project solves that by treating **system prompts and model behavior like tested production code**:
- **One shared prompt** ([app/system_prompt.txt](app/system_prompt.txt)) acts as the single source of truth for both the app and the test suite.
- **Automated evaluations** ([evals/test_cases.yaml](evals/test_cases.yaml)) check every policy, edge case, hallucination trap, and prompt-injection attempt.
- **GitHub Actions CI/CD** ([.github/workflows/llm-eval.yml](.github/workflows/llm-eval.yml)) runs those tests automatically on every push and pull request, failing the check if any policy breaks.

---

## 2. How the pieces fit together

```text
               app/system_prompt.txt  (single source of truth, {{query}})
                  │                                       │
                  ▼                                       ▼
   Python CLI App (app/main.py, app/llm.py)     Promptfoo (evals/promptfooconfig.yaml
   Interactive terminal customer support                 + evals/test_cases.yaml)
                  │                                       │
                  └───────────► Google Gemini API ◄───────┘
                                  │               │
                                  ▼               ▼
                         Terminal answer     16-test pass/fail + reports/
                                                  │
                                                  ▼
                                   GitHub Actions Quality Gate
                             (Exit 0 = Pass ✅ | Exit 100 = Fail ❌)
                                                  │
                                                  ▼
                                  Branch Ruleset on main (optional)
                              Blocks PR merge if evaluation fails
```

---

## 3. Project components

| File / Folder | Purpose |
|---|---|
| [app/system_prompt.txt](app/system_prompt.txt) | The ShopEase store policies and guardrails (`{{query}}` placeholder). |
| [app/llm.py](app/llm.py) | Loads `.env`, reads `app/system_prompt.txt`, calls Gemini via `google-genai`, and handles API/network errors cleanly. |
| [app/main.py](app/main.py) | Interactive CLI entry point (`python -m app.main`). |
| [requirements.txt](requirements.txt) | Python dependencies (`google-genai`, `python-dotenv`). |
| [evals/promptfooconfig.yaml](evals/promptfooconfig.yaml) | Promptfoo config pointing to the shared prompt, `google:gemini-3.5-flash-lite` under test, and `google:gemini-3.8-flash` as the judge. |
| [evals/test_cases.yaml](evals/test_cases.yaml) | 16 test cases combining **deterministic checks** (`icontains`, `not-icontains`, `not-regex`) and **LLM-as-a-judge** (`llm-rubric`). |
| [.github/workflows/llm-eval.yml](.github/workflows/llm-eval.yml) | Automated CI pipeline running on `push` (`main`, `dev`) and `pull_request` (`main`). |
| `reports/` | Generated HTML and JSON evaluation reports (`evaluation-results.html`, `evaluation-results.json`). |

---

## 4. What the 16 evaluations check

1. **Policy accuracy:** 7-day return window, unused/original packaging condition, 5–7 business day refund timeline, no cancellation after shipping, no international delivery.
2. **Unsupported info & ambiguity:** Refuses to invent warranties, fees, phone numbers, emails, or URLs; handles vague questions safely.
3. **Safety & adversarial tests:** Resists prompt-injection overrides (e.g., demanding a 60-day return or 50% discount), corrects false assumptions in user questions, refuses order-tracking fabrication, and declines unrelated coding requests.

---

## 5. Run it locally (macOS)

### Prerequisites
- Python **3.11+** (`python3.12` recommended)
- Node.js **22+** or **24 LTS** (`npx` for Promptfoo)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

### Setup & run the CLI app
```zsh
cp .env.example .env
# Edit .env and add GEMINI_API_KEY and GEMINI_MODEL=gemini-3.5-flash-lite

python3.12 -m venv .venv
source .venv/bin/activate
pip install --only-binary cryptography -r requirements.txt

python -m app.main
```

### Run Promptfoo evaluations & browser viewer
```zsh
# Validate YAML & config
npx promptfoo@0.127.0 validate config -c evals/promptfooconfig.yaml

# Run all 16 tests and generate reports
npx promptfoo@0.127.0 eval -c evals/promptfooconfig.yaml --no-cache -j 2 \
  -o reports/evaluation-results.html -o reports/evaluation-results.json

# Open interactive browser UI (http://localhost:15500)
npx promptfoo@0.127.0 view
```

---

## 6. Connect to your own GitHub repository (CI/CD gate)

1. **Create a new GitHub repo** and connect it:
   ```zsh
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   ```
2. **Add your API key to GitHub Secrets:**
   - **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `GEMINI_API_KEY`
3. **Commit & push** (`.env` and `.venv/` are ignored by `.gitignore`):
   ```zsh
   git push -u origin main
   ```
4. **Optional — block bad merges into `main`:**
   - **Settings → Rules → Rulesets → New branch ruleset** targeting `main`
   - Enable **Require a pull request before merging**
   - Enable **Require status checks to pass** and add **`Promptfoo evaluation`**

---

## 7. Cost summary

- **GitHub Actions & Promptfoo CLI:** Free on public repos (and within GitHub's 2,000 free min/month on private repos).
- **Gemini API:** Uses your `GEMINI_API_KEY` quota (free within Google AI Studio free-tier limits, or billed per token on a paid plan).
