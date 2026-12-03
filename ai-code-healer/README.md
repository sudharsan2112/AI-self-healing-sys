# AI Code Healer (Autonomous Project Repair CLI)
> **Autonomous Code Repair & Debugging Engine**

An intelligent CLI tool that executes commands within any software project, intercepts runtime errors and stack traces, generates targeted code patches, applies them to source files, and verifies the resolution automatically in a closed self-correction loop.

---

## How It Works

```
[ Run Command ]  --->  [ Subprocess Execution ]
                              |
                     Exit Code != 0 ?
                              |
             +----------------v----------------+
             | Parse Traceback (File & Line)   |
             +----------------+----------------+
                              |
             +----------------v----------------+
             | Harvest Surrounding Context     |
             +----------------+----------------+
                              |
             +----------------v----------------+
             | Generate Code Fix               |
             | (Heuristic / AST / LLM)         |
             +----------------+----------------+
                              |
             +----------------v----------------+
             | Show Diff & Apply Safe Patch    |
             | (Creates Automatic .bak Backup) |
             +----------------+----------------+
                              |
             +----------------v----------------+
             | Re-run Command to Verify        |
             +----------------+----------------+
                     |                 |
                [ Passes ]         [ Still Fails ]
                     |                 |
             ✔ Commit & Done    Iterate (Up to N attempts)
                                (Safe Rollback on Failure)
```

---

## Quickstart

### 1. Run Directly with Python
From the `ai-code-healer` directory:

```bash
python -m code_heal.cli run "python examples/broken_project/app.py"
```

### 2. Install as a System-Wide Command
```bash
pip install -e .
```

Now you can run `code-heal` or `ai-fix` from **any project on your computer**:

```bash
# In any broken Python project:
code-heal run python app.py

# In a broken Node.js project:
code-heal run node server.js

# In a broken test suite:
code-heal run pytest tests/
```

---

## Features

- **Multi-Language Traceback Parsers:** Extracts exact file paths, line numbers, and error classifications for Python and JavaScript/Node.js.
- **Offline Heuristic & AST Engine:** Fixes missing imports (`json`, `math`, `sys`, etc.), typos, zero-division, missing colons, key/index errors without needing any API keys.
- **LLM Integration:** Optionally connects to Gemini, OpenAI, or Anthropic via standard environment variables (`GEMINI_API_KEY`, `OPENAI_API_KEY`).
- **Safe Atomic Rollback:** Backs up files before touching them. If an attempted fix does not solve the issue after `max_attempts`, all files are automatically restored to their pristine state.
- **Rich Terminal UI:** Formatted error panels, syntax-highlighted unified diffs, and step-by-step progress reports.
