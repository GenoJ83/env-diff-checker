# Env Diff Checker

[![CI](https://github.com/GenoJ83/env-diff-checker/actions/workflows/ci.yml/badge.svg)](https://github.com/GenoJ83/env-diff-checker/actions)
[![Release](https://img.shields.io/badge/release-v1.1.0-brightgreen)](https://github.com/GenoJ83/env-diff-checker/releases/tag/v1.1.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A **zero-dependency `.env` schema drift auditor**, **inferred type mismatch detector**, and **template secret-leak scanner** with native **SARIF 2.1.0** export and severity-based CI exit gating.

---

## Table of Contents

- [Architecture & Audit Flow](#architecture--audit-flow)
- [Installation](#installation)
- [CLI Reference & Quickstart](#cli-reference--quickstart)
- [Audit Rule Catalog (`ENV001`–`ENV005`)](#audit-rule-catalog-env001env005)
- [Captured Audit Output](#captured-audit-output)
- [Project Structure](#project-structure)
- [Testing & CI Quality Gates](#testing--ci-quality-gates)
- [Contributing & Security](#contributing--security)

---

## Architecture & Audit Flow

```mermaid
flowchart LR
    T[".env.example (Schema Template)"] & A[".env.staging / .env.prod"] --> Parser["EnvParser (Quotes, export, Inline Comments)"]
    Parser --> Engine["EnvDiffEngine (ENV001–ENV005 Rules)"]
    Engine --> Table["Terminal Drift Table"]
    Engine --> JSON["Structured JSON"]
    Engine --> SARIF["SARIF 2.1.0 (GitHub Code Scanning)"]
    Engine --> Gate["Severity CI Exit Gate (--fail-level)"]
```

---

## Installation

```bash
git clone https://github.com/GenoJ83/env-diff-checker.git
cd env-diff-checker

pip install -e ".[dev]"
```

---

## CLI Reference & Quickstart

```bash
# Audit staging against .env.example (exits 1 on HIGH/CRITICAL findings)
python -m src.cli --template examples/.env.example --input examples/.env.staging

# Verify production config passes all checks (exits 0)
python -m src.cli --template examples/.env.example --input examples/.env.prod --fail-level low

# Export SARIF 2.1.0 for GitHub Security tab
python -m src.cli --template examples/.env.example --input examples/.env.staging --format sarif --fail-level none
```

| Flag | Default | Description |
|---|---|---|
| `--template`, `-t` | *(optional)* | Reference `.env.example` schema template |
| `--input`, `-i` | *(optional)* | Target `.env` file to audit |
| `--format` | `table` | Output renderer: `table`, `json`, or `sarif` |
| `--json` | `False` | Shorthand for `--format json` |
| `--fail-level` | `high` | Exit `1` if findings reach `low`, `medium`, `high`, `critical`, or `none` |

---

## Audit Rule Catalog (`ENV001`–`ENV005`)

| Rule ID | Severity | Condition | Remediation |
|---|---|---|---|
| `ENV001` | `HIGH` | Key declared in template is missing from target `.env` | Define key in target environment |
| `ENV002` | `HIGH` | Inferred type mismatch (`integer`/`boolean`/`url`/`string`) | Match template value format |
| `ENV003` | `MEDIUM` | Required key present with an empty value | Populate non-empty runtime value |
| `ENV004` | `LOW` | Undocumented extra key present in target `.env` | Document in `.env.example` or remove |
| `ENV005` | `CRITICAL` | Non-placeholder secret committed inside `.env.example` | Blank out template & rotate credential |

---

## Captured Audit Output

```text
Env Drift Audit (examples/.env.example -> examples/.env.staging)
  [HIGH    ] ENV001 (REDIS_TTL_SECONDS) Required key 'REDIS_TTL_SECONDS' is missing from target environment
  [HIGH    ] ENV002 (APP_PORT) Type drift for 'APP_PORT': expected integer, got string
  [MEDIUM  ] ENV003 (DB_PASSWORD) Key 'DB_PASSWORD' is present but empty in target environment
  [LOW     ] ENV004 (EXTRA_FEATURE_FLAG) Undocumented key 'EXTRA_FEATURE_FLAG' is absent from template
```

---

## Project Structure

```text
env-diff-checker/
├── .github/workflows/ci.yml           # Python 3.10–3.12 matrix (Ruff, Mypy, Pytest + Coverage)
├── examples/
│   ├── .env.example                   # Canonical schema template
│   ├── .env.staging                   # Drifted fixture (triggers ENV001–ENV004)
│   └── .env.prod                      # Clean fixture (0 findings)
├── src/
│   ├── cli.py                         # `env-diff` CLI entrypoint
│   ├── core/env_model.py              # EnvEntry type inference & EnvFinding
│   ├── parsers/env_parser.py          # Dotenv parser
│   └── engine/diff_engine.py          # ENV001–ENV005 auditor & SARIF 2.1.0 exporter
├── tests/test_e2e_env_diff_cli.py     # Rule coverage, SARIF & CLI exit-code tests
└── pyproject.toml
```

---

## Testing & CI Quality Gates

```bash
ruff check src/core/env_model.py src/parsers/env_parser.py src/engine/diff_engine.py src/cli.py tests/test_e2e_env_diff_cli.py
mypy src/core/env_model.py src/parsers/env_parser.py src/engine/diff_engine.py src/cli.py
PYTHONPATH=. pytest --cov=src/core --cov=src/parsers --cov=src/engine --cov-report=term-missing tests/
```

---

## Contributing & Security

- Contribution guide: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security policy: [SECURITY.md](SECURITY.md)
- License: [MIT License](LICENSE)
