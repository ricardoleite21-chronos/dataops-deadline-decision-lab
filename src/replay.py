from __future__ import annotations
import argparse, csv, json, random, sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = {
    "handoff": (70, 30, 9, 9, 8, 4),
    "transient": (70, 9, 34, 9, 8, 4),
    "shared-source": (70, 9, 9, 42, 8, 4),
}
KINDS = ("normal", "handoff", "transient", "shared", "blocked", "near-limit")
POLICIES = {
    "baseline": ("No change", 0, 0),
    "warn": ("Earlier warning", 110, 75),
    "retry": ("Targeted retries", 175, 105),
    "upstream": ("Upstream fix", 240, 145),
}
# Per-policy fixed four-week cash charges and one-off setup minutes.
HOURLY = 40
OBSERVATION = -45
DAYS = 20
SEED = 41107

@dataclass(frozen=True)
class Run:
    run: str
    day: int
    critical: bool
    kind: str
    due: int
    ready: int
    base: int
    error: int | None = None
    safe: bool = False
    family: str = ""

def sample(scenario, seed=SEED):
    r = random.Random(seed)
    for day in range(1, DAYS+1):
        for i in range(8):
            due = 245 + i*12
            kind = r.choices(KINDS, weights=SCENARIOS[scenario])[0]
            critical = i in (0, 1, 3, 5)
            error, safe, family = None, False, ""
            if kind == "normal":
                ready, base = -r.randint(51, 80), -r.randint(14, 31)
            elif kind == "handoff":
                ready, base = -r.randint(18, 32), r.randint(4, 27)
            elif kind == "transient":
                ready, base = -r.randint(47, 65), r.randint(10, 34)
                error, safe = -r.randint(15, 40), r.random() < .84
            elif kind == "shared":
                ready, base = -r.randint(13, 27), r.randint(13, 36)
                family = "feeder-17" if r.random() < .90 else "other-feeder"
            elif kind == "blocked":
                ready, base = r.randint(8, 29), r.randint(42, 70)
            else:
                ready, base = -r.randint(32, 44), -r.randint(1, 7)
            # A fixed, explicit stress case: the early warning cannot clear the blocker.
            if day == 1 and i == 0:
                kind, ready, base, error, safe, family = "blocked", 16, 51, None, False, ""
            yield Run(f"D{day:02d}-{i+1:02d}", day, critical, kind, due,
                      due+ready, due+base, due+error if error is not None else None, safe, family)

def replay(runs, policy):
    runs = list(runs)
    # Per-day slots reset. Critical deliveries rank first, then time of observation.
    warnings = set()
    if policy == "warn":
        for day in sorted({x.day for x in runs}):
            queue = sorted((x for x in runs if x.day == day and x.ready > x.due+OBSERVATION),
                           key=lambda x: (not x.critical, x.due, x.run))
            # Preserve two critical slots; an optional non-critical alert is allowed
            # only after the published critical schedule's final checkpoint.
            last_critical = max((x.due for x in runs if x.day == day and x.critical), default=0)
            critical = [x for x in queue if x.critical][:2]
            spare = [x for x in queue if not x.critical and x.due>last_critical][:1]
            selected = critical + (spare if len(critical)<2 else [])
            warnings.update(x.run for x in selected)
    for x in runs:
        final, action, minutes, signal = x.base, "none", 0, None
        if policy == "warn" and x.run in warnings:
            action, minutes, signal = "warning", 7, x.due+OBSERVATION
            # Simulated intervention only helps an actionable hand-off.
            # It cannot expedite permanent or shared-source blockers.
            if x.kind == "handoff":
                final = min(x.base, max(signal+20, x.base-34))
        elif policy == "retry" and x.error is not None and x.safe and x.error + 17 <= x.due:
            action, minutes, signal = "one safe retry", 4, x.error
            final = min(x.base, x.error+17)
        elif policy == "upstream" and x.family == "feeder-17":
            action, minutes = "prevention on known feeder", 0
            final = x.base-40
        yield {**asdict(x), "policy": policy, "final": final, "action": action,
               "minutes": minutes, "lead": x.due-signal if signal is not None else None}

def measure(rows):
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE events(critical INT, due INT, base INT, final INT, action TEXT, minutes INT)")
        db.executemany("INSERT INTO events VALUES(?,?,?,?,?,?)",
                       [tuple(e[k] for k in ("critical","due","base","final","action","minutes")) for e in rows])
        db.row_factory = sqlite3.Row
        return [dict(v) for v in db.execute((ROOT/"sql"/"scorecard.sql").read_text(encoding="utf-8"))][0]
    finally:
        db.close()

def build(seed=SEED):
    metrics, detail = {}, []
    for s in SCENARIOS:
        runs = list(sample(s, seed))
        metrics[s] = {}
        for policy, (_, fixed, setup) in POLICIES.items():
            rows = list(replay(runs, policy))
            x = measure(rows)
            # Fixed pilot setup, allocated labour and actual intervention time.
            x["cost"] = round(fixed + (setup+x["manual_minutes"])*HOURLY/60, 2)
            metrics[s][policy] = x
            detail.extend({"scenario":s, **r} for r in rows)
    return metrics, detail

def recommend(scores, cap):
    reference = scores["baseline"]["critical_late"]
    eligible = [p for p in POLICIES if p != "baseline" and
                scores[p]["cost"] <= cap and scores[p]["critical_late"] < reference]
    return min(eligible, key=lambda p: (scores[p]["critical_late"], scores[p]["cost"], p), default="baseline")

def main():
    cli=argparse.ArgumentParser(description="Replay a fictional BI delivery system.")
    cli.add_argument("--seed", default=SEED, type=int)
    cli.add_argument("--out", default=ROOT/"results", type=Path)
    cli.add_argument("--dashboard", default=ROOT/"dashboard.html", type=Path)
    args=cli.parse_args()
    metrics, detail=build(args.seed)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/"scorecard.json").write_text(json.dumps(metrics, indent=2)+"\n",encoding="utf-8")
    with (args.out/"event-replay.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(detail[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(detail)
    dataset={"metrics":metrics,"detail":[r for r in detail if r["policy"]=="warn" and r["run"]=="D01-01"],"labels":{p:v[0] for p,v in POLICIES.items()},"seed":args.seed}
    payload=json.dumps(dataset, separators=(",",":")).replace("</","<\\/")
    template=(ROOT/"src"/"dashboard.template.html").read_text(encoding="utf-8")
    args.dashboard.write_text(template.replace("___DATA___",payload),encoding="utf-8")
    for s in SCENARIOS:
        print(s, recommend(metrics[s], 400), recommend(metrics[s], 200))
if __name__ == "__main__":
    main()
