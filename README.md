![Before the Deadline: a DataOps decision lab](assets/header.svg)

![Python 3.10 or later](assets/badge-python.svg)
![SQLite scorecard](assets/badge-sqlite.svg)
![Offline dashboard](assets/badge-offline.svg)
![Synthetic data](assets/badge-data.svg)
![Three operating scenarios](assets/badge-scenarios.svg)
![Credential evidence](assets/badge-evidence.svg)

# Before the Deadline

**Which single improvement should a BI delivery team fund first: earlier warnings, targeted retries or an upstream fix?**

A fictional team has four working weeks and a £400 pilot budget. This lab replays the same 160 deliveries (80 critical) under four choices in each of three operating settings. Python generates and replays the event histories; SQLite calculates the scorecard. The standalone report lets the reader change the mix of incidents and budget without installing anything.

## Open the case

- **Explore:** download and open [dashboard.html](dashboard.html) in a browser. It runs offline; GitHub's file preview displays the HTML source instead of this interactive view.
- **Read:** [Executive decision brief](docs/executive-brief.md) · [Model and KPI contract](docs/method.md) · [Module-to-decision map](docs/learning-map.md)
- **Verify:** [Programme and module evidence](certificate/README.md) · [JSON scorecard](results/scorecard.json) · [Event-level replay](results/event-replay.csv)

## Default replay at £400

| Operating setting | Selected option | Critical misses before → after | Four-week pilot cost |
| --- | --- | ---: | ---: |
| Delayed hand-offs | Earlier warning | 34 → 22 | £314.00 |
| Transient job errors | Targeted retries | 41 → 23 | £322.33 |
| Recurring feeder delays | Upstream fix | 32 → 12 | £336.67 |

At £200, none of the three settings funds an intervention under the stated assumptions. In the hand-off setting, an early warning is not necessarily a rescue: **D01-01** is flagged at 03:20 for a 04:05 deadline and still finishes at 04:56 because its source is blocked. All figures are simulated, not measured benefits or production forecasts.

## Reproduce

Requires Python 3.10 or later with SQLite in its standard library. No external packages, credentials, containers or employer systems are needed.

```text
python src/replay.py
python -m unittest discover -s tests -v
```

The default seed is 41107. Use `--seed` for sensitivity checks; the published brief refers only to the default seed. The script writes the HTML, JSON and row-level CSV. The dashboard needs a browser with JavaScript.

## Quality checks

[![Replay checks](https://github.com/ricardoleite21-chronos/dataops-deadline-decision-lab/actions/workflows/checks.yml/badge.svg)](https://github.com/ricardoleite21-chronos/dataops-deadline-decision-lab/actions/workflows/checks.yml)

Local verification (30 December 2026): **14/14 Python tests passed; 100% Python statement coverage (117/117)**. Two regression tests exercise the CLI, confirm the published outputs byte-for-byte, and reconcile an alternative seed against SQLite metrics. The existing Node DOM harness checks six dashboard interaction paths and offline loading. This is not a claim of full browser or production-system coverage.

GitHub Actions checks Python 3.11 and 3.12, enforces the coverage threshold, runs the dashboard harness and checks that regeneration leaves the published artifacts unchanged. Remote execution status is shown by the live badge above.

## Learning context

The case is independent work by **Ricardo Leite**, informed by the Business Fundamentals track of the **Santander Open Academy: Business for All Program 2026**. The programme credential was issued by Harvard Business Impact. Six module certificates are listed in the evidence index with their original titles. This is not an official assignment, endorsement, degree, or English-proficiency credential. No employer or customer data is included.

The code and fictional replay are the portfolio work. Issuer certificates are separate evidence; they are not part of the code or a grant to redistribute issuer material.
