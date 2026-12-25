import csv
import hashlib
import json
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = ROOT / "experiments/development/2026-12-12-hardening-v3"

EXPECTED_FEATURES = {
    "B0": (False, False, False),
    "B1": (True, False, False),
    "B2": (True, True, False),
    "B3": (True, True, True),
}

FEATURE_NAMES = (
    "structured_output",
    "retry_invalid",
    "hybrid_generation",
)

reports = {}
hashes = {}

for name, expected in EXPECTED_FEATURES.items():
    path = EXPERIMENT / "raw" / f"{name}.json"
    raw = path.read_bytes()
    report = json.loads(raw)

    assert report["summary"]["complete"], name
    assert not report["interrupted"], name
    assert len(report["cases"]) == 16, name

    actual = tuple(report["features"][key] for key in FEATURE_NAMES)
    assert actual == expected, name

    reports[name] = report
    hashes[name] = hashlib.sha256(raw).hexdigest()

baseline = reports["B0"]

# Verificar que los benchmarks sean comparables.
for name, report in reports.items():
    for key in (
        "git",
        "model_metadata",
        "host",
        "suite",
        "prompt_revision",
        "reference_date",
    ):
        assert report[key] == baseline[key], (name, key)

    assert not report["git"]["dirty"]

    assert [
        (case["case"], case["question"], case["user_id"]) for case in report["cases"]
    ] == [
        (case["case"], case["question"], case["user_id"]) for case in baseline["cases"]
    ], name

interrupted = EXPERIMENT / "interrupted" / "B2-interrupted.json"
if interrupted.exists():
    hashes["B2-interrupted"] = hashlib.sha256(interrupted.read_bytes()).hexdigest()

environment = {
    key: baseline[key]
    for key in (
        "git",
        "model_metadata",
        "host",
        "suite",
        "prompt_revision",
        "reference_date",
    )
}

environment["report_sha256"] = hashes
environment["execution_timestamps_utc"] = {
    name: report["timestamp_utc"] for name, report in reports.items()
}

(EXPERIMENT / "environment.json").write_text(
    json.dumps(environment, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)

rows = []

for name, report in reports.items():
    summary = report["summary"]

    latencies = [
        case["result"]["metrics"]["total_ms"] / 1000 for case in report["cases"]
    ]

    answered = [
        case["result"]["metrics"]["total_ms"] / 1000
        for case in report["cases"]
        if case["result"]["status"] == "answered"
    ]

    tokens = sum(
        output.get("usage", {}).get("prompt_tokens", 0)
        + output.get("usage", {}).get("completion_tokens", 0)
        for case in report["cases"]
        for output in case.get("model_outputs", [])
    )

    rows.append(
        {
            "benchmark": name,
            **report["features"],
            "completed": summary["completed_jobs"],
            "selection_matches": summary["selection_matches"],
            "exact_selection_matches": summary["exact_selection_matches"],
            "status_matches": summary["status_matches"],
            "reason_matches": summary["reason_matches"],
            "unexpected_answers": summary["unexpected_answers"],
            "false_abstentions": summary["false_abstentions"],
            "model_calls": summary["model_calls_completed"],
            "deterministic_answers": summary["deterministic_answers"],
            "selection_retries": summary["selection_retries"],
            "generation_retries": summary["generation_retries"],
            "mean_seconds": round(mean(latencies), 4),
            "median_seconds": round(median(latencies), 4),
            "max_seconds": round(max(latencies), 4),
            "mean_answered_seconds": round(mean(answered), 4),
            "total_tokens": tokens,
        }
    )

with (EXPERIMENT / "metrics.csv").open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

print("OK: informes completos y configuraciones verificadas.")
print("OK: environment.json")
print("OK: metrics.csv")

for row in rows:
    print(
        row["benchmark"],
        f"media={row['mean_seconds']:.2f}s",
        f"llamadas={row['model_calls']}",
    )
