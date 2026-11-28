# pretix-sqe: Software Quality Engineering of the pretix ticketing system

[![SQE CI Quality Gate](https://github.com/Zubairilyas1/pretix-sqe/actions/workflows/sqe_quality_gate.yml/badge.svg?branch=main)](https://github.com/Zubairilyas1/pretix-sqe/actions/workflows/sqe_quality_gate.yml)

> **Modified version of pretix for an academic project.** This repository is a **modified version** of the
> open-source ticketing system **[pretix](https://pretix.eu/)** (upstream: https://github.com/pretix/pretix), made
> **only for our university Software Quality Engineering project** (SE3002, Fall 2026, Section B). It was copied from
> pretix at commit `c0d887738b6c` on **25 November 2026** and modified between **25 and 28 November 2026**; the
> changes to pretix itself are listed in [section 2](#2-upstream-licence-and-modifications). It is **not** an
> official, authorised or supported distribution of pretix and it is not operated as a service. pretix is developed
> by pretix GmbH and its contributors; all credit for pretix itself belongs to them. This modified version is
> released under the same licence as pretix (GNU AGPL v3 with the pretix additional terms, see [`LICENSE`](LICENSE));
> the original pretix README is kept unchanged in [`README.rst`](README.rst). The repository is kept only for the
> assessment of the course and will be deleted afterwards.

## Contents
1. [About the project](#1-about-the-project)
2. [Upstream, licence and modifications](#2-upstream-licence-and-modifications)
3. [Team and area ownership](#3-team-and-area-ownership)
4. [System under test](#4-system-under-test)
5. [Results at a glance](#5-results-at-a-glance)
6. [Repository layout](#6-repository-layout)
7. [Getting started](#7-getting-started)
8. [Running the tests and tools](#8-running-the-tests-and-tools)
9. [Continuous integration quality gate](#9-continuous-integration-quality-gate)
10. [Deliverables](#10-deliverables)
11. [Use of generative AI](#11-use-of-generative-ai)
12. [Licence and acknowledgements](#12-licence-and-acknowledgements)

## 1. About the project
The course asks for automated testing of an existing open-source management information system: two related
workflows, white-box and black-box testing, API testing with generated test data, use-case, usability,
accessibility, security and performance testing, mutation analysis, a CI quality gate, and full test management
(plan, estimation, risk register, traceability, defect management with root cause analysis, monitoring and a
completion report with a release decision).

We selected **pretix**, a Django-based event ticketing system with a web interface, a REST API and persistent
storage, and tested the ticket-capacity and ordering part of its ticketing module. All our work is in
`src/tests/team/` (tests, tools, test management) and `docs/sqe/` (reports); pretix's own tests are untouched and
are not part of our results.

## 2. Upstream, licence and modifications
| | |
| :--- | :--- |
| Upstream project | pretix, https://github.com/pretix/pretix |
| Baseline commit | `c0d887738b6cd97f724b926718c55e2ae87c9901` (25 Nov 2026, "Remove unussed LockModel (#6808)") |
| Licence | GNU Affero General Public License v3 with additional terms (Section 7); some parts Apache License 2.0; see [`LICENSE`](LICENSE) |
| Our use | Local test environment only, with synthetic data; no hosted service, no sale of tickets, no third-party use |

**How we comply with the pretix licence terms**
* The full `LICENSE` and the original `README.rst` are kept unchanged; the complete upstream history is kept in git.
* The "powered by pretix" attribution at the bottom of every generated page is not removed or changed.
* pretix is not offered to third parties as a service (additional term 1).
* As required by additional term 3, every change to pretix itself compared with the baseline is listed here, so that
  this repository is not mistaken for an original pretix distribution:

| File | Change | Why |
| :--- | :--- | :--- |
| `src/pretix/base/services/quotas.py` | `QuotaAvailability` evaluates the waiting-list auto-disable date at `now_dt` instead of the real current time (6 lines) | Fix of defect D-Z01 found by our white-box review (issue [#16](https://github.com/Zubairilyas1/pretix-sqe/issues/16), pull request [#36](https://github.com/Zubairilyas1/pretix-sqe/pull/36)) |
| `src/pretix/control/templates/pretixcontrol/base.html` | `lang` attribute, decorative logo `alt=""`, `aria-label` on the sidebar arrow links (8 lines) | Accessibility fix of defect A3-D03 (WCAG 2.1 A), verified with Lighthouse and axe |
| `.github/workflows/sqe_quality_gate.yml` | new workflow | Our CI quality gate |
| `.gitignore` | ignore entries for local test data and tool output | Housekeeping |

Everything else that differs from the baseline is new test code, tools and documentation under `src/tests/team/`
and `docs/sqe/`. List it yourself with
`git diff --stat c0d887738b6cd97f724b926718c55e2ae87c9901 main -- . ':!src/tests/team' ':!docs/sqe'`.

## 3. Team and area ownership
| Member | Roll number | Area | Main folders |
| :--- | :--- | :--- | :--- |
| Zubair | 24I-3142 | **Area 1**: white-box unit testing (100 % statement and branch coverage, MCC, MC/DC), state-transition tests, mutation testing with Cosmic Ray and two custom operators, CI quality gate including SonarQube | `src/tests/team/zubair/`, `docs/sqe/zubair/`, `.github/workflows/` |
| Samiullah | 24I-3070 | **Area 2**: OpenAPI specification, EP/BVA test-data generator, API and integration tests | `src/tests/team/sami/` |
| Tawassul Akbar | 24I-3100 | **Area 3**: use cases and Playwright end-to-end tests, usability and accessibility, defensive security, performance and recovery, SonarQube analysis and CFG calculation | `src/tests/team/tawassul/` |
| All | | Test management: plan, estimation, risk register, traceability, defects and RCA, progress, completion report, AI-use record | `src/tests/team/shared_management/` |

## 4. System under test
| | Workflow | Start condition | Action | Expected outcome |
| :--- | :--- | :--- | :--- | :--- |
| **W1** | Organizer sets up capacity | event exists, organizer logged in | create a product and a quota of size N (or change N) | product and quota stored; quota availability `(OK, N)` |
| **W2** | Customer buys tickets | product on sale, free capacity | put k tickets in the cart, check out, pay | order created (pending, then paid); availability falls by k; a request beyond capacity is rejected and nothing is written |

**Shared record:** the `Quota`: W1 writes its size, W2 consumes it.
**Requirements:** FR-01 to FR-08. **Business rules:** BR-1 capacity limit (boundary), BR-2 purchasability (decision
with several Boolean conditions), BR-3 order state machine (change of state), BR-4 cart reservation expiry.
**Roles:** organizer (back office) and customer (shop), plus a read-only viewer for access-control tests.
Full test basis: [`src/tests/team/shared_management/TEST_PLAN.md`](src/tests/team/shared_management/TEST_PLAN.md).

## 5. Results at a glance
| Area | Result |
| :--- | :--- |
| White-box (`quotas.py`) | 218 tests; 239/239 statements, 143/144 branches (1 infeasible branch, justified); MCC/MC-DC for 9 decisions |
| Mutation testing | Cosmic Ray, 715 mutants: run 1 90.91 %, run 2 **96.78 %** (692 killed, 23 equivalent survivors); custom operators 30/30 and 15/15 killed |
| SonarQube (`quotas.py`) | coverage 99.7 %, 0 bugs, 0 vulnerabilities, all ratings A, quality gate passed |
| API (Area 2) | 322 generated test cases (234 EP, 88 BVA); 490 passed, 30 strict xfail = 12 logged API weaknesses |
| End-to-end (Area 3) | 6 use cases, 64 passed, 4 strict xfail; keyboard-only and task-based usability tests |
| Accessibility | organizer product form Lighthouse accessibility 81 -> 93 after the fix |
| Security | RBAC decisions for 3 roles, OWASP ZAP passive scan of both workflows, pip-audit |
| Performance (`POST orders/`) | 1 user p95 133 ms, 0 % failures (target met); 5 users p95 527 ms but 72 % failures, "database is locked" on SQLite (target not met) |
| Defects | 19 logged as [GitHub Issues](https://github.com/Zubairilyas1/pretix-sqe/issues) with severity, priority and triage; 2 RCAs; Pareto |
| **Release decision** | **HOLD**: EC-1 (coverage) met, EC-2 (mutation) met, EC-3 (performance) not met |

## 6. Repository layout
```text
pretix-sqe/
|-- README.md                      this file
|-- README.rst, LICENSE            original pretix README and licence (unchanged)
|-- .github/workflows/
|   `-- sqe_quality_gate.yml       CI quality gate (5 gates + gated deploy)
|-- src/pretix/                    pretix itself (baseline + the two fixes listed in section 2)
|-- src/tests/team/                our work
|   |-- conftest.py                shared fixtures (organizer, event, product, quota)
|   |-- requirements-sqe.txt       pinned extra tools
|   |-- zubair/                    Area 1: white-box, MCC/MC-DC, mutation/, ci/, coverage_gate.py
|   |-- sami/                      Area 2: openapi/, generator/, api/
|   |-- tawassul/                  Area 3: usecases/, usability_a11y/, security/, performance/, static_analysis/
|   `-- shared_management/        test plan, risk register, RTM, PERT, defect log, progress, completion, AI record
`-- docs/sqe/
    |-- final_report/              final report PDF, its builder and the evidence capture scripts
    |-- viva/                      viva and live demo guide
    |-- zubair/                    Area 1 reports (coverage, MCC/MC-DC, mutation, CI)
    `-- figures/                   Pareto chart
```

## 7. Getting started
Requirements: Windows, Linux or macOS; Python 3.11; Git; Node.js (only for building the back-office assets and for
Lighthouse); Docker (only for SonarQube and OWASP ZAP).

**Install**
```bash
git clone https://github.com/Zubairilyas1/pretix-sqe.git && cd pretix-sqe
git log --oneline | grep -m1 c0d887738          # the baseline commit is in the history
python -m venv .venv                             # or: uv venv --python 3.11
.venv/bin/pip install -e ".[dev]" -r src/tests/team/requirements-sqe.txt \
    -e src/tests/team/zubair/mutation/sqe_mutation_operators      # Windows: .venv\Scripts\pip
.venv/bin/python -m playwright install chromium
```

**Start the application**
```bash
cd src
../.venv/bin/python manage.py collectstatic --noinput
../.venv/bin/python manage.py migrate            # creates the administrator admin@localhost / admin
../.venv/bin/python manage.py runserver          # http://localhost:8000/control/
```

**Seed test data**
* Automated tests create their own synthetic data through fixtures (`src/tests/team/conftest.py`); nothing to seed.
* API test data is generated from the OpenAPI specification: `../.venv/bin/python tests/team/sami/generator/generate_test_data.py`.
* Data for manual exploration and load tests (organizer `organizer@sqe.test`, event `perf-org/perf-conf`):
  `PRETIX_CONFIG_FILE=tests/team/tawassul/performance/perf_pretix.cfg ../.venv/bin/python manage.py shell -c "exec(open('tests/team/tawassul/performance/seed_perf_event.py').read())"`

**Reset between runs**
* pytest-django creates a fresh test database for every test run.
* The seed script deletes and recreates its event, orders and carts; for a completely fresh instance stop the
  server, delete the data folder of the configuration used and run `migrate` again.
* Mutation testing restores the source file after every mutant; `git status` is clean afterwards.

## 8. Running the tests and tools
All commands from `src/`:
```bash
../.venv/bin/python -m pytest tests/team/zubair -q        # Area 1
../.venv/bin/python -m pytest tests/team/sami -q          # Area 2
../.venv/bin/python -m pytest tests/team/tawassul -q      # Area 3 (Playwright, about 6 minutes)

# Area 1 coverage gate: 100 % statement and branch coverage on the business-rule scope
../.venv/bin/python -m pytest tests/team/zubair --cov=pretix.base.services.quotas --cov-branch \
    --cov-report=json:../coverage-area1.json -q
../.venv/bin/python tests/team/zubair/coverage_gate.py ../coverage-area1.json

# Mutation testing (from the repository root); --shard i/n runs one slice, --merge combines slices
python src/tests/team/zubair/mutation/run_mutation.py --workers 6 --fail-under 85
```
SonarQube, Lighthouse, axe, OWASP ZAP, pip-audit and k6: step-by-step commands in
[`docs/sqe/VIVA_DEMO_GUIDE.md`](docs/sqe/VIVA_DEMO_GUIDE.md).

**Tool versions:** Python 3.11, Django 5.2, pytest 9.2, pytest-django 4.14, coverage.py 7.17, Cosmic Ray 8.9,
Playwright (Chromium), axe-core, Lighthouse 12, OWASP ZAP 2.17, pip-audit, Grafana k6 0.57, SonarQube Community
Build 25.1 with sonar-scanner-cli 11.1 (CI) or pysonar 1.11 (local), GitHub Actions `ubuntu-latest`. Extra Python
packages are pinned in `src/tests/team/requirements-sqe.txt`.

## 9. Continuous integration quality gate
[`.github/workflows/sqe_quality_gate.yml`](.github/workflows/sqe_quality_gate.yml) runs on every pull request:

| Gate | Blocks the pull request when |
| :--- | :--- |
| 1 Unit tests + coverage | an Area 1 test fails or a statement/branch of the business-rule scope is not covered |
| 2 API and integration tests | an Area 2 test fails or a tracked weakness changes behaviour (strict xfail) |
| 3 Playwright E2E, accessibility, RBAC, recovery | an Area 3 test fails |
| 4 SonarQube quality gate | coverage < 99 %, a rating worse than A, or duplication > 3 % |
| 5 Mutation score | Cosmic Ray score < 85 %, or a mutant was not executed (8 parallel shards, merged) |
| Deploy | runs only on `main` and only after all five gates pass |

`main` is protected: the five gates must pass before merging. Evidence: green pull request
[#15](https://github.com/Zubairilyas1/pretix-sqe/pull/15), deliberately blocked pull request
[#35](https://github.com/Zubairilyas1/pretix-sqe/pull/35) (an off-by-one oversell caught by Gates 1-4), and the
defect fix [#36](https://github.com/Zubairilyas1/pretix-sqe/pull/36) (regression test red, then fix green).
Details: [`docs/sqe/zubair/CI_QUALITY_GATE_REPORT.md`](docs/sqe/zubair/CI_QUALITY_GATE_REPORT.md).

## 10. Deliverables
| Deliverable | Location |
| :--- | :--- |
| Final report (PDF) | [`docs/sqe/final_report/Project_24I-3142_24I-3070_24I-3100_B.pdf`](docs/sqe/final_report/Project_24I-3142_24I-3070_24I-3100_B.pdf) |
| How the report and its evidence are produced | [`docs/sqe/final_report/README.md`](docs/sqe/final_report/README.md) |
| Test plan, risk register, traceability, estimation | `src/tests/team/shared_management/` |
| Defect log, RCA, Pareto | [`CONSOLIDATED_DEFECT_LOG.md`](src/tests/team/shared_management/CONSOLIDATED_DEFECT_LOG.md), [Issues](https://github.com/Zubairilyas1/pretix-sqe/issues) |
| Progress and completion reports | `PROGRESS_REPORTS.md`, `TEST_COMPLETION_REPORT.md` in `shared_management/` |
| Area 1 reports | `docs/sqe/zubair/` |
| Area 2 and Area 3 reports | `src/tests/team/sami/`, `src/tests/team/tawassul/` |
| Viva and live demo guide | [`docs/sqe/viva/VIVA_MASTER_DEMO_HELPER.pdf`](docs/sqe/viva/VIVA_MASTER_DEMO_HELPER.pdf) |

## 11. Use of generative AI
Generative AI tools were used in this project and are disclosed as required by the course: every use is recorded
with tool, purpose, output and what was checked or changed in
[`AI_USE_DISCLOSURE_LOG.md`](src/tests/team/shared_management/AI_USE_DISCLOSURE_LOG.md), and the prompts are kept in
`src/tests/team/shared_management/ai_prompts/`. The record also documents evidence that was withdrawn after an
internal review and replaced with real runs.

## 12. Licence and acknowledgements
* **pretix** is copyright (C) 2014-2020 Raphael Michel and contributors and (C) 2020-today pretix GmbH and
  contributors, licensed under the GNU AGPL v3 with additional terms (parts under the Apache License 2.0); see
  [`LICENSE`](LICENSE). "pretix" is the name of the upstream project; this repository is not affiliated with or
  endorsed by pretix GmbH.
* **Our additions** (test code, tools and documentation in `src/tests/team/` and `docs/sqe/`, and the CI workflow)
  are part of this combined work and are provided under the same licence as pretix (GNU AGPL v3 with the same
  additional terms).
* We thank the pretix maintainers and contributors for making pretix available as open source.
