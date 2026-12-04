#!/usr/bin/env python3
"""Offline descriptive and statistical reproduction of M7. Python 3.12+, pandas, numpy, matplotlib.
Includes Table VI, ablation CIs, and Figures 2-5. Requires scipy and statsmodels.
Run without -O; assertions are verification gates.
"""
import argparse
from pathlib import Path
import zipfile
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def display(value):
    print(value.to_string())

def main():
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--m6-zip', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path, help='New directory; must not exist')
    args = parser.parse_args()
    zip_path = args.m6_zip.resolve(strict=True)
    workspace = args.output.resolve()
    workspace.mkdir(parents=True, exist_ok=False)
    expected_commit = '8fa21e338f450cd3c55ed14d2bb3e6b65ff4a7f6'
    with zipfile.ZipFile(zip_path) as z:
        assert z.testzip() is None
        assert z.comment.decode().strip() == expected_commit
        for name in z.namelist():
            assert (workspace / name).resolve().is_relative_to(workspace)
        z.extractall(workspace)
    roots = [p for p in workspace.iterdir() if p.is_dir() and p.name.startswith("riyadh-travel-planner-m6-multi-agent-")]
    assert len(roots) == 1, "Expected one extracted repository root"
    project = roots[0]
    assert project.is_dir()

    import tarfile
    from collections import Counter

    evidence_dir = project / "openai_study/evidence/complete"

    records = workspace / "records"
    records.mkdir(exist_ok=True)

    archives = sorted(evidence_dir.glob("*.tar.xz"))

    print("Evidence archives:", len(archives))

    assert len(archives) == 11, "Unexpected archive count"

    for archive in archives:
        with tarfile.open(archive, "r:xz") as tar:
            tar.extractall(records, filter="data")
        print("Extracted:", archive.name)

    record_files = list(records.rglob("record.json"))

    print("\nTotal records:", len(record_files))

    assert len(record_files) == 542, "Unexpected record count"

    print("\nRecords by experiment:")

    counts = Counter(
        file.relative_to(records).parts[0]
        for file in record_files
    )

    for name, count in sorted(counts.items()):
        print(f"{name}: {count}")

    print("\nEvidence extraction: PASS")

    import subprocess
    import sys
    import time

    analysis_dir = workspace / "analysis"

    script = project / "scripts/Report_OpenAI_Study.py"

    assert script.is_file(), "Analysis script not found"

    start = time.time()

    print("Starting offline analysis...", flush=True)

    result = subprocess.run(
        [
            sys.executable,
            "-u",
            str(script),
            str(records),
            "--destination",
            str(analysis_dir)
        ],
        cwd=project
    )

    print("\nEXIT CODE:", result.returncode)
    print("Elapsed seconds:", round(time.time() - start, 2))

    assert result.returncode == 0, "Offline analysis failed"

    print("\nGenerated files:")

    for file in sorted(analysis_dir.rglob("*")):
        if file.is_file():
            print(file.relative_to(analysis_dir))

    print("\nOffline reproduction: PASS")

    original_dir = project / "reports/openai_review"
    import pandas as pd
    import numpy as np
    import json
    import math

    # 1. Compare CSV after sorting records
    print("=== CSV VERIFICATION ===")

    old_csv = pd.read_csv(
        original_dir / "COSTS_AND_REPAIRS.csv"
    )

    new_csv = pd.read_csv(
        analysis_dir / "COSTS_AND_REPAIRS.csv"
    )

    keys = ["grid", "record"]

    assert not old_csv.duplicated(keys).any()
    assert not new_csv.duplicated(keys).any()

    old_csv = old_csv.sort_values(keys).reset_index(drop=True)
    new_csv = new_csv.sort_values(keys).reset_index(drop=True)

    try:
        pd.testing.assert_frame_equal(
            old_csv,
            new_csv,
            check_exact=False,
            rtol=1e-12,
            atol=1e-12
        )
        print("CSV content: PASS")
        print("Verified records:", len(old_csv))

    except AssertionError as e:
        print("CSV content: DIFFERENCE")
        raise


    # 2. Compare JSON content
    print("\n=== JSON VERIFICATION ===")

    with open(original_dir / "STUDY_SUMMARY.json") as f:
        old_json = json.load(f)

    with open(analysis_dir / "STUDY_SUMMARY.json") as f:
        new_json = json.load(f)

    differences = []

    def compare_json(a, b, path="root"):

        if isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(set(a) | set(b)):
                if key not in a or key not in b:
                    differences.append(
                        (f"{path}.{key}", "Missing key")
                    )
                else:
                    compare_json(
                        a[key], b[key], f"{path}.{key}"
                    )

        elif isinstance(a, list) and isinstance(b, list):
            if len(a) != len(b):
                differences.append(
                    (path, "Different list lengths")
                )
            else:
                for i, (x, y) in enumerate(zip(a, b)):
                    compare_json(x, y, f"{path}[{i}]")

        elif isinstance(a, bool) or isinstance(b, bool):
            if type(a) != type(b) or a != b:
                differences.append((path, a, b))

        elif isinstance(a, int) and isinstance(b, int):
            if a != b:
                differences.append((path, a, b))

        elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if not math.isclose(
                a, b, rel_tol=1e-12, abs_tol=1e-12
            ):
                differences.append((path, a, b))

        elif a != b:
            differences.append((path, a, b))

    compare_json(old_json, new_json)

    print("JSON differences:", len(differences))

    for item in differences[:30]:
        print(item)

    if not differences:
        print("JSON content: PASS")
    else:
        print("JSON content: REVIEW REQUIRED")

    import copy

    old_normalized = copy.deepcopy(old_json)
    new_normalized = copy.deepcopy(new_json)

    # 1. Align per-attempt records
    print("=== RECORD ALIGNMENT ===")

    for grid in sorted(old_normalized["resources"]):

        for data in [old_normalized, new_normalized]:

            rows = data["resources"][grid]["per_attempt"]

            ids = [row["record"] for row in rows]

            assert len(ids) == len(set(ids)), \
                f"Duplicate records in {grid}"

            rows.sort(key=lambda row: row["record"])

        old_ids = [
            r["record"]
            for r in old_normalized["resources"][grid]["per_attempt"]
        ]

        new_ids = [
            r["record"]
            for r in new_normalized["resources"][grid]["per_attempt"]
        ]

        assert old_ids == new_ids, f"Record mismatch: {grid}"

        print(f"{grid}: {len(old_ids)} aligned records")


    # 2. Verify numerical replay tolerance
    print("\n=== NUMERICAL REPLAY ===")

    for grid in sorted(old_normalized["groups"]):

        for label, data in [
            ("Original", old_normalized),
            ("Reproduced", new_normalized)
        ]:

            replay = data["groups"][grid].get("numeric_replay")

            if replay is None:
                continue

            tolerance = replay["tolerance_route_km"]
            maximum = replay["maximum_difference_km"]

            assert tolerance == 1e-12
            assert 0 <= maximum <= tolerance

            print(
                f"{grid} | {label}: "
                f"max difference = {maximum:.3e} km | PASS"
            )

            # Remove only verified numerical diagnostics
            # from the temporary comparison copies.
            replay.pop("rounding_comparisons", None)
            replay.pop("maximum_difference_km", None)


    # 3. Compare normalized JSON
    print("\n=== NORMALIZED JSON COMPARISON ===")

    differences.clear()

    compare_json(old_normalized, new_normalized)

    print("Remaining differences:", len(differences))

    for item in differences[:40]:
        print(item)

    if not differences:
        print("JSON scientific content: PASS")
    else:
        print("JSON scientific content: REVIEW REQUIRED")
    assert not differences, "Scientific JSON mismatch"

    import pandas as pd

    scores_path = original_dir / "ATTEMPT_SCORES.csv"
    resources_path = analysis_dir / "COSTS_AND_REPAIRS.csv"

    assert scores_path.is_file(), "Scores file not found"
    assert resources_path.is_file(), "Resources file not found"

    scores = pd.read_csv(scores_path)
    resources = pd.read_csv(resources_path)

    assert len(scores) == 540
    assert len(resources) == 540

    keys = ["grid", "record"]

    assert not scores.duplicated(keys).any()
    assert not resources.duplicated(keys).any()

    assert set(map(tuple, scores[keys].values)) == \
           set(map(tuple, resources[keys].values))

    print("Evaluation records:", len(scores))
    print("Resource records:", len(resources))

    print("\nEvaluation columns:")
    print(scores.columns.tolist())

    print("\nResource columns:")
    print(resources.columns.tolist())

    print("\nRecords by configuration:")
    print(scores.groupby(["grid", "condition"]).size())

    print("\nRecord alignment: PASS")

    print("=== CODE AND DATA AVAILABILITY ===")

    required_paths = [
        "revision/cases/all.json",
        "revision/cases/feasibility_witnesses.json",
        "openai_study/evidence/complete",
        "reports/openai_review",
        "scripts/Report_OpenAI_Study.py",
        "reports/M6_Review_Report.md",
        "revision/workflow.py",
        "revision/tools.py",
        "openai_study/provider.py",
        "openai_study/PROTOCOL.md"
    ]

    for relative_path in required_paths:

        path = project / relative_path

        print(
            f"{'PASS' if path.exists() else 'FAIL'}"
            f" | {relative_path}"
        )

        assert path.exists(), f"Missing: {relative_path}"

    print("\nRepository path verification: PASS")

    import json
    import numpy as np
    import pandas as pd

    print("=== RAW RECORD SCORE VERIFICATION ===")

    checked = []
    mismatches = []

    score_index = scores.set_index(["grid", "record"])

    for grid in [
        "main-v1",
        "ablation-v1",
        "second-model-v1",
        "coordinator-v1"
    ]:

        raw_files = sorted(
            (records / grid).rglob("record.json")
        )

        print(f"\n{grid}: {len(raw_files)} records")

        for path in raw_files:

            raw = json.loads(
                path.read_text(encoding="utf-8")
            )

            record_id = path.parent.name
            saved = score_index.loc[(grid, record_id)]

            result = raw["result"]
            evaluation = result["evaluation"]

            metrics = evaluation["original_metrics"]
            constraints = evaluation["constraints"]

            assert result["success"] == (constraints["passed"] and not result["grounding_errors"])
            expected = {
                "case_id": raw["case_id"],
                "condition": raw["condition"],
                "repetition": raw["seed"],
                "repeat": raw["repeat"],
                "APM": metrics["APM"],
                "RBM": metrics["RBM"],
                "HBM": metrics["HBM"],
                "IFR": metrics["IFR"],
                "RTC": result["RTC"],
                "constraint_pass": (
                    100 if result["success"] else 0
                ),
                "violation_count": constraints["violation_count"],
                "repair_rounds": result["repair_rounds"],
                "tool_calls": result["tool_calls"],
                "http_requests": result["http_requests"],
                "system_wall_seconds": raw["system_wall_seconds"]
            }

            for metric, value in expected.items():

                saved_value = saved[metric]

                if isinstance(value, (int, float)):
                    equal = np.isclose(
                        value,
                        saved_value,
                        rtol=1e-12,
                        atol=1e-12,
                        equal_nan=True
                    )
                else:
                    equal = value == saved_value

                if not equal:
                    mismatches.append({
                        "grid": grid,
                        "record": record_id,
                        "metric": metric,
                        "raw": value,
                        "saved": saved_value
                    })

            checked.append((grid, record_id))

    print("\n=== VERIFICATION SUMMARY ===")
    print("Records checked:", len(checked))
    print("Fields per record:", len(expected))
    print("Total comparisons:", len(checked) * len(expected))
    print("Mismatches:", len(mismatches))

    assert len(checked) == 540
    assert len(set(checked)) == 540
    assert set(checked) == set(score_index.index)

    if mismatches:
        display(pd.DataFrame(mismatches).head(30))
        print("Score verification: REVIEW REQUIRED")
    else:
        print("Score verification: PASS")

    import json
    import pandas as pd
    from collections import Counter

    print("=== FAILURE LABEL REPRODUCTION ===")

    priority = (
        "no_output",
        "invented_place",
        "repeated_place",
        "budget",
        "distance",
        "preference",
        "structure",
        "uncheckable",
        "grounding"
    )

    failure_checks = []
    failure_mismatches = []

    score_index = scores.set_index(["grid", "record"])

    for grid in [
        "main-v1",
        "ablation-v1",
        "second-model-v1",
        "coordinator-v1"
    ]:

        raw_files = sorted(
            (records / grid).rglob("record.json")
        )

        for path in raw_files:

            raw = json.loads(
                path.read_text(encoding="utf-8")
            )

            result = raw["result"]
            record_id = path.parent.name

            labels = {
                v["kind"]
                for v in result["evaluation"]
                ["constraints"]["violations"]
            }

            if result["grounding_errors"]:
                labels.add("grounding")

            primary = next(
                (k for k in priority if k in labels),
                None
            )

            all_labels = ";".join(sorted(labels))

            saved = score_index.loc[(grid, record_id)]

            saved_primary = (
                None
                if pd.isna(saved["primary_failure_label"])
                else saved["primary_failure_label"]
            )

            saved_all = (
                ""
                if pd.isna(saved["all_failure_labels"])
                else saved["all_failure_labels"]
            )

            if primary != saved_primary:
                failure_mismatches.append({
                    "grid": grid,
                    "record": record_id,
                    "field": "primary_failure_label",
                    "reproduced": primary,
                    "saved": saved_primary
                })

            if all_labels != saved_all:
                failure_mismatches.append({
                    "grid": grid,
                    "record": record_id,
                    "field": "all_failure_labels",
                    "reproduced": all_labels,
                    "saved": saved_all
                })

            failure_checks.append({
                "grid": grid,
                "record": record_id,
                "condition": raw["condition"],
                "primary": primary,
                "all_labels": all_labels
            })

        print(f"{grid}: {len(raw_files)} checked")

    print("\n=== VERIFICATION SUMMARY ===")

    print("Records checked:", len(failure_checks))
    print("Total label comparisons:", len(failure_checks) * 2)
    print("Mismatches:", len(failure_mismatches))

    assert len(failure_checks) == 540

    print("\n=== REPRODUCED PRIMARY COUNTS ===")

    for label, count in Counter(
        row["primary"] for row in failure_checks
    ).most_common():
        print(label, ":", count)

    if failure_mismatches:
        display(pd.DataFrame(failure_mismatches))
        print("\nFailure label verification: REVIEW REQUIRED")
    else:
        print("\nFailure label verification: PASS")

    import json
    import pandas as pd

    print("=== M7 VERIFIED DATA EXPORT ===")

    assert len(checked) == 540
    assert len(mismatches) == 0

    assert len(failure_checks) == 540
    assert len(failure_mismatches) == 0

    m7_output = workspace / "M7_reproduction_outputs"
    m7_output.mkdir(parents=True, exist_ok=True)

    scores.to_csv(
        m7_output / "VERIFIED_ATTEMPT_SCORES.csv",
        index=False
    )

    resources.to_csv(
        m7_output / "VERIFIED_RESOURCES.csv",
        index=False
    )

    pd.DataFrame(failure_checks).to_csv(
        m7_output / "VERIFIED_FAILURE_LABELS.csv",
        index=False
    )

    verification_summary = {
        "formal_attempts": 540,
        "score_fields_per_attempt": 15,
        "score_comparisons": 8100,
        "failure_label_comparisons": 1080,
        "total_comparisons": 9180,
        "score_mismatches": len(mismatches),
        "failure_label_mismatches": len(failure_mismatches),
        "m5_commit_reference_not_verified_here": "7c2774eb33f9cfe2bbef9fd440df1517c2536ea1",
        "m6_commit": "8fa21e338f450cd3c55ed14d2bb3e6b65ff4a7f6",
        "experiment_commit_reference": "b1847286cadf7d64c4003619fae54841da2e2297",
        "new_api_calls": 0,
        "statistical_verification": "pending",
        "scope": "Saved score and failure label verification"
    }

    (m7_output / "VERIFICATION_SUMMARY.json").write_text(
        json.dumps(verification_summary, indent=2),
        encoding="utf-8"
    )

    for path in sorted(m7_output.iterdir()):
        print(f"PASS | {path.name}")

    print("\nOutput directory:", m7_output)
    print("M7 verified data export: PASS")

    print("=== TABLE VIII: MODEL AND ROLE COMPARISON ===")

    model_configurations = [
        ("Single-agent Model A", "main-v1", "baseline"),
        ("Single-agent Model B", "second-model-v1", "baseline"),
        ("Multi-agent Model A", "main-v1", "treatment"),
        ("Multi-agent Model B", "second-model-v1", "treatment"),
        ("Strong coordinator", "coordinator-v1",
         "strong_coordinator")
    ]

    model_results = {}

    for label, grid, condition in model_configurations:

        s = scores[
            (scores["grid"] == grid)
            & (scores["condition"] == condition)
            & scores["case_id"].str.startswith("H")
        ].copy()

        r = resources[
            (resources["grid"] == grid)
            & (resources["condition"] == condition)
            & resources["case_id"].str.startswith("H")
        ].copy()

        assert len(s) == 60
        assert len(r) == 60
        assert s["case_id"].nunique() == 20
        assert s.groupby("repetition").size().eq(20).all()

        print("\n" + "=" * 60)
        print("CONFIGURATION:", label)
        print("=" * 60)

        print("Model:", s["model"].unique().tolist())
        print("Coordinator:",
              s["coordinator_model"].unique().tolist())

        success = (
            s.groupby("repetition")["constraint_pass"]
            .mean()
            .sort_index()
        )

        cost = (
            r.groupby("repetition")[
                "conservative_usage_cost_usd"
            ].mean().sort_index()
        )

        latency = (
            r.groupby("repetition")["wall_seconds"]
            .mean()
            .sort_index()
        )

        model_results[label] = {
            "success": success.mean(),
            "success_sd": success.std(ddof=1),
            "cost": cost.mean(),
            "latency": latency.mean()
        }

        print(
            f"Constraint pass rate: "
            f"{success.mean():.4f} ± "
            f"{success.std(ddof=1):.4f}"
        )

        print("Repetition means:",
              success.round(4).tolist())

        print(
            f"Cost (USD): "
            f"{cost.mean():.6f} ± "
            f"{cost.std(ddof=1):.6f}"
        )

        print(
            f"Latency (seconds): "
            f"{latency.mean():.4f} ± "
            f"{latency.std(ddof=1):.4f}"
        )

    print("\n=== COORDINATOR COST INCREASE ===")

    full = model_results["Multi-agent Model A"]
    strong = model_results["Strong coordinator"]

    cost_increase = (
        strong["cost"] / full["cost"] - 1
    ) * 100

    print(f"Cost increase: {cost_increase:.2f}%")

    print(
        f"Success difference: "
        f"{strong['success'] - full['success']:+.2f} pp"
    )

    print("\nModel comparison calculation: COMPLETE")

    print("=== TABLE IX: ERROR ANALYSIS ===")

    error_configurations = [
        ("SA-A", "main-v1", "baseline"),
        ("MA-A", "main-v1", "treatment"),
        ("Without feasibility", "ablation-v1",
         "without_feasibility"),
        ("Without repair", "ablation-v1",
         "without_repair"),
        ("SA-B", "second-model-v1", "baseline"),
        ("MA-B", "second-model-v1", "treatment"),
        ("Strong coordinator", "coordinator-v1",
         "strong_coordinator")
    ]

    error_results = {}

    for label, grid, condition in error_configurations:

        subset = scores[
            (scores["grid"] == grid)
            & (scores["condition"] == condition)
        ].copy()

        expected_attempts = 120 if grid == "main-v1" else 60

        assert len(subset) == expected_attempts

        failed = subset[
            subset["constraint_pass"] != 100
        ]

        counts = failed["primary_failure_label"].value_counts(
            dropna=False
        )

        assert counts.sum() == len(failed)

        error_results[label] = counts

        print("\nCONFIGURATION:", label)
        print("Total attempts:", len(subset))
        print("Failed attempts:", len(failed))
        print("Primary failure labels:")
        print(counts.to_string())

    error_table = pd.DataFrame(error_results).fillna(0).astype(int)

    print("\n=== COMPLETE ERROR TABLE ===")
    print(error_table.to_string())

    print("\nTotal classified failures:",
          error_table.to_numpy().sum())

    print("\nError analysis calculation: COMPLETE")

    main = scores[scores["grid"] == "main-v1"].copy()
    print("=== FIGURE 2: SUCCESS BY DIFFICULTY ===")

    figure2_rows = []

    for condition in ["baseline", "treatment"]:

        for tier, prefix in [
            ("Original", "G"),
            ("Hard", "H")
        ]:

            subset = main[
                (main["condition"] == condition)
                & main["case_id"].str.startswith(prefix)
            ]

            assert len(subset) == 60
            assert subset["case_id"].nunique() == 20
            assert subset.groupby("repetition").size().eq(20).all()

            rep_means = (
                subset.groupby("repetition")["constraint_pass"]
                .mean()
                .sort_index()
            )

            mean = rep_means.mean()
            sd = rep_means.std(ddof=1)

            figure2_rows.append({
                "condition": condition,
                "difficulty": tier,
                "mean": mean,
                "sd": sd
            })

            print("\nSYSTEM:", condition)
            print("Difficulty:", tier)
            print("Cases:", subset["case_id"].nunique())
            print("Attempts:", len(subset))
            print(f"Success: {mean:.4f} ± {sd:.4f}%")
            print("Repetition means:",
                  rep_means.round(4).tolist())

    figure2_data = pd.DataFrame(figure2_rows)

    print("\n=== FIGURE 2 DATA ===")
    print(figure2_data.to_string(index=False))

    print("\nFigure 2 calculation: COMPLETE")

    tokens = pd.DataFrame([{
        'condition': rec['condition'], 'repetition': rec['seed'],
        'observed_tokens': rec['usage']['total_tokens']['observed'],
        'observed_responses': rec['usage']['total_tokens']['responses_with_observation']
    } for rec in (json.loads(p.read_text(encoding='utf-8')) for p in sorted((records / 'main-v1').rglob('record.json')))])
    print("=== FIGURE 3: SUCCESS VS. TOKENS ===")

    figure3_rows = []

    for condition in ["baseline", "treatment"]:

        for repetition in [11, 22, 33]:

            s = main[
                (main["condition"] == condition)
                & (main["repetition"] == repetition)
            ]

            t = tokens[
                (tokens["condition"] == condition)
                & (tokens["repetition"] == repetition)
            ]

            assert len(s) == 40
            assert len(t) == 40

            available = t[t["observed_responses"] > 0]

            success = s["constraint_pass"].mean()
            mean_tokens = available["observed_tokens"].mean()

            figure3_rows.append({
                "condition": condition,
                "repetition": repetition,
                "success_pct": success,
                "mean_tokens": mean_tokens,
                "tokens_k": mean_tokens / 1000,
                "available_usage": len(available)
            })

    figure3_data = pd.DataFrame(figure3_rows)

    print(figure3_data.round(4).to_string(index=False))

    print("\nFigure 3 calculation: COMPLETE")

    print("=== FIGURE 4: REPAIR TRAJECTORY ===")

    trajectory_rows = []

    for path in (records / "main-v1").rglob("record.json"):

        with open(path, encoding="utf-8") as f:
            rec = json.load(f)

        for round_data in rec["result"]["rounds"]:

            trajectory_rows.append({
                "record": path.parent.name,
                "condition": rec["condition"],
                "case_id": rec["case_id"],
                "repetition": rec["seed"],
                "round": round_data["round"],
                "violation_count": (
                    round_data["evaluation"]
                    ["constraints"]["violation_count"]
                )
            })

    trajectory = pd.DataFrame(trajectory_rows)

    assert not trajectory.duplicated(
        ["record", "round"]
    ).any()

    figure4_data = (
        trajectory
        .groupby(["condition", "round"])
        .agg(
            mean_violations=("violation_count", "mean"),
            sd_violations=("violation_count", "std"),
            observations=("violation_count", "size")
        )
        .reset_index()
    )

    print(figure4_data.round(4).to_string(index=False))

    print("\n=== ROUND COVERAGE ===")

    print(
        trajectory.groupby("condition")["record"]
        .nunique()
    )

    print("\nRepair trajectory calculation: COMPLETE")

    print("=== FIGURE 5: SUCCESS VS. COST ===")

    figure5_rows = []

    for label, grid, condition in model_configurations:

        s = scores[
            (scores["grid"] == grid)
            & (scores["condition"] == condition)
            & scores["case_id"].str.startswith("H")
        ].copy()

        r = resources[
            (resources["grid"] == grid)
            & (resources["condition"] == condition)
            & resources["case_id"].str.startswith("H")
        ].copy()

        assert len(s) == 60
        assert len(r) == 60
        assert s["case_id"].nunique() == 20

        assert set(s["record"]) == set(r["record"])

        success = (
            s.groupby("repetition")["constraint_pass"]
            .mean()
        )

        cost = (
            r.groupby("repetition")
            ["conservative_usage_cost_usd"]
            .mean()
        )

        figure5_rows.append({
            "configuration": label,
            "mean_cost_usd": cost.mean(),
            "mean_success_pct": success.mean(),
            "success_sd": success.std(ddof=1),
            "attempts": len(s)
        })

    figure5_data = pd.DataFrame(figure5_rows)

    assert len(figure5_data) == 5

    print(figure5_data.round(6).to_string(index=False))

    print("\nFigure 5 calculation: COMPLETE")

    import pandas as pd

    print("=== M7 TABLE AND FIGURE DATA EXPORT ===")

    outputs = {
        "TABLE_VIII_MODEL_COMPARISON": model_results,
        "TABLE_IX_ERROR_ANALYSIS": error_table,
        "FIGURE_2_DIFFICULTY": figure2_data,
        "FIGURE_3_TOKENS": figure3_data,
        "FIGURE_4_REPAIR_TRAJECTORY": figure4_data,
        "FIGURE_5_COST": figure5_data
    }

    for name, data in outputs.items():

        if isinstance(data, pd.DataFrame):
            df = data.copy()

        elif isinstance(data, dict):
            df = pd.DataFrame.from_dict(
                data, orient="index"
            )

        else:
            df = pd.DataFrame(data)

        destination = m7_output / f"{name}.csv"

        df.to_csv(destination, index=True)

        assert destination.is_file()

        print(
            f"PASS | {destination.name}"
            f" | {len(df)} rows"
        )

    print("\nM7 table and figure data export: PASS")

    import pandas as pd

    print("=== COMPLETE FIGURE 2 AND TABLE IX ===")

    # Figure 2: Add overall results

    fig2 = pd.read_csv(
        m7_output / "FIGURE_2_DIFFICULTY.csv"
    )

    fig2 = fig2.loc[
        :, ~fig2.columns.str.startswith("Unnamed")
    ]

    fig2 = fig2[fig2["difficulty"] != "All"].copy()

    overall_rows = []

    for condition in ["baseline", "treatment"]:

        subset = scores[
            (scores["grid"] == "main-v1") &
            (scores["condition"] == condition)
        ]

        assert len(subset) == 120

        repetition_means = subset.groupby(
            "repetition"
        )["constraint_pass"].mean()

        assert len(repetition_means) == 3

        overall_rows.append({
            "condition": condition,
            "difficulty": "All",
            "mean": repetition_means.mean(),
            "sd": repetition_means.std(ddof=1)
        })

    fig2 = pd.concat(
        [fig2, pd.DataFrame(overall_rows)],
        ignore_index=True
    )

    assert len(fig2) == 6

    fig2.to_csv(
        m7_output / "FIGURE_2_DIFFICULTY.csv",
        index=False
    )

    print("\n=== COMPLETED FIGURE 2 ===")
    display(fig2.round(4))


    # Table IX: Add zero-count categories and totals

    errors = pd.read_csv(
        m7_output / "TABLE_IX_ERROR_ANALYSIS.csv"
    ).set_index("primary_failure_label")

    categories = [
        "no_output",
        "invented_place",
        "repeated_place",
        "budget",
        "distance",
        "preference"
    ]

    errors = errors.reindex(
        categories,
        fill_value=0
    ).astype(int)

    assert errors.to_numpy().sum() == 195

    errors.loc["Total failed runs"] = errors.sum(axis=0)

    errors.to_csv(
        m7_output / "TABLE_IX_ERROR_ANALYSIS.csv"
    )

    print("\n=== COMPLETED TABLE IX ===")
    display(errors)

    print("\nFigure 2 rows:", len(fig2))
    print("Table IX rows:", len(errors))
    print("Total failed runs:", errors.iloc[-1].sum())

    print("\nExport completion: PASS")

    import pandas as pd
    import numpy as np
    import json

    print("=== TABLE VII DESCRIPTIVE RESULTS ===")

    merged = scores.merge(
        resources[
            [
                "grid",
                "record",
                "conservative_usage_cost_usd"
            ]
        ],
        on=["grid", "record"],
        validate="one_to_one"
    )

    configurations = [
        ("Full multi-agent", "main-v1", "treatment"),
        ("Without feasibility", "ablation-v1", "without_feasibility"),
        ("Without repair", "ablation-v1", "without_repair")
    ]

    table7_rows = []

    for name, grid, condition in configurations:

        subset = merged[
            (merged["grid"] == grid) &
            (merged["condition"] == condition) &
            (merged["case_id"].str.startswith("H"))
        ].copy()

        assert len(subset) == 60

        token_rows = []

        for path in sorted(
            (records / grid).rglob("record.json")
        ):

            raw = json.loads(
                path.read_text(encoding="utf-8")
            )

            if (
                raw["condition"] == condition
                and raw["case_id"].startswith("H")
            ):

                usage = raw["usage"]["total_tokens"]

                token_rows.append({
                    "record": path.parent.name,
                    "observed_tokens": (
                        usage["observed"]
                        if usage["responses_with_observation"] > 0
                        else np.nan
                    )
                })

        subset = subset.merge(
            pd.DataFrame(token_rows),
            on="record",
            validate="one_to_one"
        )

        assert len(subset) == 60
        assert subset["observed_tokens"].notna().sum() == 60
        assert (subset.groupby("repetition").size() == 20).all()

        rep_means = subset.groupby("repetition")[
            [
                "constraint_pass",
                "observed_tokens",
                "conservative_usage_cost_usd",
                "system_wall_seconds"
            ]
        ].mean()

        assert len(rep_means) == 3

        table7_rows.append({
            "configuration": name,
            "attempts": len(subset),
            "success_mean": rep_means["constraint_pass"].mean(),
            "success_sd": rep_means["constraint_pass"].std(ddof=1),
            "tokens_mean": rep_means["observed_tokens"].mean(),
            "tokens_sd": rep_means["observed_tokens"].std(ddof=1),
            "cost_mean": rep_means["conservative_usage_cost_usd"].mean(),
            "cost_sd": rep_means["conservative_usage_cost_usd"].std(ddof=1),
            "latency_mean": rep_means["system_wall_seconds"].mean(),
            "latency_sd": rep_means["system_wall_seconds"].std(ddof=1)
        })

    table7 = pd.DataFrame(table7_rows)

    full_success = table7.loc[0, "success_mean"]
    full_tokens = table7.loc[0, "tokens_mean"]

    table7["success_difference_pp"] = (
        table7["success_mean"] - full_success
    )

    table7["token_saving_pct"] = (
        100 * (1 - table7["tokens_mean"] / full_tokens)
    )

    assert len(table7) == 3
    assert table7["attempts"].sum() == 180

    table7.to_csv(
        m7_output / "TABLE_VII_ABLATION.csv",
        index=False
    )

    display(table7.round(6))

    print("\nConfigurations:", len(table7))
    print("Attempts:", table7["attempts"].sum())
    print("Table VII descriptive export: PASS")

    import pandas as pd
    import numpy as np
    import json

    print("=== TABLE V MAIN RESULTS ===")

    main_data = scores[
        scores["grid"] == "main-v1"
    ].copy()

    resource_columns = [
        "grid",
        "record",
        "conservative_usage_cost_usd",
        "wall_minus_pacing_seconds"
    ]

    main_data = main_data.merge(
        resources[resource_columns],
        on=["grid", "record"],
        validate="one_to_one"
    )

    token_rows = []

    for path in sorted(
        (records / "main-v1").rglob("record.json")
    ):

        raw = json.loads(
            path.read_text(encoding="utf-8")
        )

        result = raw["result"]
        usage = raw["usage"]["total_tokens"]

        expected_success = (
            result["evaluation"]["constraints"]["passed"]
            and not result["grounding_errors"]
        )

        token_rows.append({
            "record": path.parent.name,
            "observed_tokens": (
                usage["observed"]
                if usage["responses_with_observation"] > 0
                else np.nan
            ),
            "false_termination": 100 * int(
                result["success"] and not expected_success
            )
        })

    main_data = main_data.merge(
        pd.DataFrame(token_rows),
        on="record",
        validate="one_to_one"
    )

    assert len(main_data) == 240

    metrics = {
        "Constraint pass (%)": "constraint_pass",
        "APM (%)": "APM",
        "RBM (%)": "RBM",
        "HBM (%)": "HBM",
        "IFR (%)": "IFR",
        "RTC (%)": "RTC",
        "Violations": "violation_count",
        "Repair rounds": "repair_rounds",
        "Tool calls": "tool_calls",
        "Wall latency (s)": "system_wall_seconds",
        "Adjusted latency (s)": "wall_minus_pacing_seconds",
        "Observed tokens": "observed_tokens",
        "Cost (USD)": "conservative_usage_cost_usd",
        "False termination (%)": "false_termination"
    }

    table5_rows = []

    for condition in ["baseline", "treatment"]:

        subset = main_data[
            main_data["condition"] == condition
        ].copy()

        assert len(subset) == 120
        assert (
            subset.groupby("repetition").size() == 40
        ).all()

        for metric, column in metrics.items():

            rep = subset.groupby(
                "repetition"
            )[column].mean()

            table5_rows.append({
                "condition": condition,
                "metric": metric,
                "mean": rep.mean(),
                "sd": rep.std(ddof=1),
                "rep_11": rep.loc[11],
                "rep_22": rep.loc[22],
                "rep_33": rep.loc[33],
                "available_attempts": subset[column].notna().sum()
            })

        case_success = subset.groupby(
            "case_id"
        )["constraint_pass"]

        assert len(case_success) == 40
        assert (case_success.size() == 3).all()

        for metric, value in [
            ("pass@3 (%)", 100 * (case_success.max() == 100).mean()),
            ("pass^3 (%)", 100 * (case_success.min() == 100).mean())
        ]:

            table5_rows.append({
                "condition": condition,
                "metric": metric,
                "mean": value,
                "sd": np.nan,
                "rep_11": np.nan,
                "rep_22": np.nan,
                "rep_33": np.nan,
                "available_attempts": 120
            })

    table5 = pd.DataFrame(table5_rows)

    assert len(table5) == 32
    assert table5["metric"].nunique() == 16

    table5.to_csv(
        m7_output / "TABLE_V_MAIN_RESULTS.csv",
        index=False
    )

    display(table5.round(6))

    print("\nMain attempts:", len(main_data))
    print("Metrics:", table5["metric"].nunique())
    print("Exported rows:", len(table5))
    print("Table V export: PASS")

    import pandas as pd
    import hashlib
    import json


    # === M7 PAIRED STATISTICAL ANALYSIS ===

    from scipy.stats import wilcoxon
    from statsmodels.stats.contingency_tables import mcnemar
    from statsmodels.stats.multitest import multipletests

    stat_main = scores[
        scores["grid"] == "main-v1"
    ].copy()

    assert len(stat_main) == 240
    assert stat_main["case_id"].nunique() == 40

    keys = ["case_id", "condition", "repetition"]

    assert not stat_main.duplicated(keys).any()
    assert set(stat_main["condition"]) == {
        "baseline", "treatment"
    }
    assert set(stat_main["repetition"]) == {11, 22, 33}

    # Recover token observations and termination outcomes
    extra_rows = []

    for path in records.rglob("record.json"):

        if "main-v1" not in path.parts:
            continue

        rec = json.loads(
            path.read_text(encoding="utf-8")
        )

        result = rec["result"]
        usage = rec["usage"]["total_tokens"]

        expected_success = (
            result["evaluation"]["constraints"]["passed"]
            and not result["grounding_errors"]
        )

        extra_rows.append({
            "case_id": rec["case_id"],
            "condition": rec["condition"],
            "repetition": rec["seed"],
            "Tokens": (
                float(usage["observed"])
                if usage["responses_with_observation"] > 0
                else np.nan
            ),
            "False term.": 100 * int(
                bool(result["success"])
                and not expected_success
            )
        })

    stat_extra = pd.DataFrame(extra_rows)

    assert len(stat_extra) == 240
    assert not stat_extra.duplicated(keys).any()

    assert set(map(tuple, stat_extra[keys].to_numpy())) == set(
        map(tuple, stat_main[keys].to_numpy())
    )

    assert (
        stat_extra.groupby("condition")["Tokens"].count()
        == 119
    ).all()

    missing = stat_extra.loc[
        stat_extra["Tokens"].isna(), keys
    ]

    assert set(map(tuple, missing.to_numpy())) == {
        ("G16", "baseline", 22),
        ("G16", "treatment", 22)
    }

    stat_data = stat_main.merge(
        stat_extra,
        on=keys,
        validate="one_to_one"
    )

    assert len(stat_data) == 240

    metric_columns = {
        "Constraint pass": "constraint_pass",
        "APM": "APM",
        "RBM": "RBM",
        "HBM": "HBM",
        "IFR": "IFR",
        "RTC": "RTC",
        "Violations": "violation_count",
        "False term.": "False term.",
        "Tokens": "Tokens",
        "Latency": "system_wall_seconds"
    }

    binary_metrics = {
        "Constraint pass", "IFR", "False term."
    }

    def bootstrap_ci(d):
        rng = np.random.default_rng(683)
        idx = rng.integers(
            0, len(d), (20000, len(d))
        )
        return np.percentile(
            d[idx].mean(axis=1), [2.5, 97.5]
        )

    stat_rows = []

    for metric, column in metric_columns.items():

        paired = stat_data.pivot(
            index="case_id",
            columns=["condition", "repetition"],
            values=column
        ).sort_index()

        sa = paired["baseline"][
            [11, 22, 33]
        ].to_numpy(dtype=float)

        ma = paired["treatment"][
            [11, 22, 33]
        ].to_numpy(dtype=float)

        assert sa.shape == ma.shape == (40, 3)

        if metric != "Tokens":
            assert np.isfinite(sa).all()
            assert np.isfinite(ma).all()

        assert np.isfinite(sa).any(axis=1).all()
        assert np.isfinite(ma).any(axis=1).all()

        x = np.nanmean(sa, axis=1)
        y = np.nanmean(ma, axis=1)
        d = y - x

        assert np.isfinite(d).all()

        ci_low, ci_high = bootstrap_ci(d)

        b = None
        c = None

        if metric in binary_metrics:

            assert np.isin(sa, [0, 100]).all()
            assert np.isin(ma, [0, 100]).all()

            b = int(((x >= 50) & (y < 50)).sum())
            c = int(((x < 50) & (y >= 50)).sum())

            p = (
                mcnemar(
                    [[0, b], [c, 0]],
                    exact=True
                ).pvalue
                if b + c else 1.0
            )

            effect = (
                c / b if b
                else np.inf if c
                else np.nan
            )

            test_name = "McNemar"
            effect_type = "Matched OR"

        else:

            rounded_d = np.round(d, 10)

            p = (
                wilcoxon(rounded_d).pvalue
                if np.any(rounded_d)
                else 1.0
            )

            sd = d.std(ddof=1)
            effect = d.mean() / sd if sd else np.nan

            test_name = "Wilcoxon"
            effect_type = "Cohen dz"

        stat_rows.append({
            "Metric": metric,
            "Cases": len(d),
            "Difference": d.mean(),
            "CI_lower": ci_low,
            "CI_upper": ci_high,
            "Test": test_name,
            "p_value": float(p),
            "Effect_type": effect_type,
            "Effect": effect,
            "SA_only": b,
            "MA_only": c
        })

    table6 = pd.DataFrame(stat_rows)

    assert len(table6) == 10

    reject, adjusted_p, _, _ = multipletests(
        table6["p_value"],
        alpha=0.05,
        method="holm"
    )

    table6["Holm_p"] = adjusted_p
    table6["Significant"] = reject

    table6.to_csv(
        m7_output / "TABLE_VI_PAIRED_STATISTICS.csv",
        index=False
    )

    # === ABLATION CONFIDENCE INTERVALS ===

    full_hard = scores[
        (scores["grid"] == "main-v1")
        & (scores["condition"] == "treatment")
        & scores["case_id"].str.startswith("H")
    ]

    assert len(full_hard) == 60

    full_paired = full_hard.pivot(
        index="case_id",
        columns="repetition",
        values="constraint_pass"
    ).sort_index()[[11, 22, 33]]

    assert full_paired.shape == (20, 3)
    assert full_paired.isin([0, 100]).all().all()

    ablation_rows = []

    for name, condition in [
        ("Without feasibility", "without_feasibility"),
        ("Without repair", "without_repair")
    ]:

        variant = scores[
            (scores["grid"] == "ablation-v1")
            & (scores["condition"] == condition)
        ]

        assert len(variant) == 60

        variant_paired = variant.pivot(
            index="case_id",
            columns="repetition",
            values="constraint_pass"
        ).sort_index()[[11, 22, 33]]

        assert variant_paired.shape == (20, 3)

        assert variant_paired.index.equals(
            full_paired.index
        )

        assert variant_paired.isin([0, 100]).all().all()

        full_mean = full_paired.to_numpy(
            dtype=float
        ).mean(axis=1)

        variant_mean = variant_paired.to_numpy(
            dtype=float
        ).mean(axis=1)

        d = variant_mean - full_mean

        ci_low, ci_high = bootstrap_ci(d)

        ablation_rows.append({
            "Variant": name,
            "Cases": len(d),
            "Full_success": full_mean.mean(),
            "Variant_success": variant_mean.mean(),
            "Difference_pp": d.mean(),
            "CI_lower": ci_low,
            "CI_upper": ci_high,
            "CI_includes_zero": ci_low <= 0 <= ci_high
        })

    ablation_ci = pd.DataFrame(ablation_rows)

    assert len(ablation_ci) == 2

    ablation_ci.to_csv(
        m7_output / "ABLATION_CONFIDENCE_INTERVALS.csv",
        index=False
    )

    print("Table VI statistical calculation: COMPLETE")
    print("Ablation confidence intervals: COMPLETE")
    print("New API calls: 0")


    print("=== FINAL OUTPUT AUDIT ===")

    expected_files = {
        "VERIFIED_ATTEMPT_SCORES.csv": 540,
        "VERIFIED_RESOURCES.csv": 540,
        "VERIFIED_FAILURE_LABELS.csv": 540,
        "TABLE_V_MAIN_RESULTS.csv": 32,
        "TABLE_VII_ABLATION.csv": 3,
        "TABLE_VI_PAIRED_STATISTICS.csv": 10,
        "ABLATION_CONFIDENCE_INTERVALS.csv": 2,
        "TABLE_VIII_MODEL_COMPARISON.csv": 5,
        "TABLE_IX_ERROR_ANALYSIS.csv": 7,
        "FIGURE_2_DIFFICULTY.csv": 6,
        "FIGURE_3_TOKENS.csv": 6,
        "FIGURE_4_REPAIR_TRAJECTORY.csv": 8,
        "FIGURE_5_COST.csv": 5
    }

    manifest = []

    for filename, expected_rows in expected_files.items():

        path = m7_output / filename

        assert path.is_file(), f"Missing: {filename}"

        df = pd.read_csv(path)

        assert len(df) == expected_rows, (
            f"Row mismatch: {filename}"
        )

        manifest.append({
            "file": filename,
            "rows": len(df),
            "size_bytes": path.stat().st_size,
            "sha256": hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
        })

        print(f"PASS | {filename} | {len(df)} rows")

    assert len(manifest) == 13

    summary_path = m7_output / "VERIFICATION_SUMMARY.json"

    summary = json.loads(
        summary_path.read_text(encoding="utf-8")
    )

    summary["descriptive_exports"] = "PASS"
    summary["descriptive_files_verified"] = 11
    summary["statistical_files_generated"] = 2
    summary["total_csv_files_verified"] = len(manifest)
    summary["paired_metrics_calculated"] = len(table6)
    summary["ablation_comparisons_calculated"] = len(ablation_ci)
    summary["statistical_verification"] = "calculated; external numerical comparison required"
    summary["standalone_reproduction"] = "pending"

    summary_path.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    pd.DataFrame(manifest).to_csv(
        m7_output / "OUTPUT_MANIFEST.csv",
        index=False
    )

    print("\n=== FINAL SUMMARY ===")
    print("CSV files verified:", len(manifest))
    print("Missing files: 0")
    print("Row count mismatches: 0")
    print("SHA-256 manifest: CREATED")
    print("Statistical calculations: COMPLETE")
    print("Figure generation: NEXT")
    print("CSV output audit: PASS")


    # Render numerical figures from the reproduced data, not original image files.
    labels = {'baseline': 'Single-agent', 'treatment': 'Multi-agent'}
    def save_plot(fig, name):
        fig.tight_layout()
        for ext in ('png', 'pdf'):
            path = m7_output / (name + '.' + ext)
            fig.savefig(path, dpi=300)
            assert path.stat().st_size > 0
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    x = np.arange(3)
    for i, condition in enumerate(labels):
        d = fig2[fig2.condition == condition].set_index('difficulty').loc[['Original','Hard','All']]
        ax.bar(x + (i-.5)*.35, d['mean'], .35, yerr=d.sd, capsize=3, label=labels[condition])
    ax.set_xticks(x, ['Original','Hard','All']); ax.set_ylim(0,105)
    ax.set_ylabel('Constraint pass (%)'); ax.legend()
    save_plot(fig, 'FIGURE_2_DIFFICULTY')
    fig, ax = plt.subplots(figsize=(6, 3.5))
    for condition in labels:
        d = figure3_data[figure3_data.condition == condition]
        ax.scatter(d.tokens_k, d.success_pct, label=labels[condition])
        for r in d.itertuples(): ax.annotate(str(r.repetition), (r.tokens_k,r.success_pct), xytext=(4,4), textcoords='offset points')
    ax.set_xlabel('Mean observed tokens (thousands)'); ax.set_ylabel('Constraint pass (%)'); ax.legend()
    save_plot(fig, 'FIGURE_3_TOKENS')
    fig, ax = plt.subplots(figsize=(6, 3.5))
    for condition in labels:
        d = figure4_data[figure4_data.condition == condition]
        ax.errorbar(d['round'], d.mean_violations, yerr=d.sd_violations, marker='o', capsize=3, label=labels[condition])
    ax.set_xticks(range(4)); ax.set_xlabel('Repair round'); ax.set_ylabel('Mean violations (observed rounds)'); ax.legend()
    save_plot(fig, 'FIGURE_4_REPAIR_TRAJECTORY')
    fig, ax = plt.subplots(figsize=(7, 4))
    for r in figure5_data.itertuples():
        ax.errorbar(r.mean_cost_usd, r.mean_success_pct, yerr=r.success_sd, marker='o', capsize=3, label=r.configuration)
    ax.set_xlabel('Mean estimated cost (USD)'); ax.set_ylabel('Constraint pass (%)'); ax.legend(fontsize=8)
    save_plot(fig, 'FIGURE_5_COST')
    summary['standalone_reproduction'] = 'descriptive and statistical execution completed'
    summary['statistical_verification'] = 'calculated; external numerical comparison required'
    summary['figure_rendering'] = 'four figures, PNG and PDF; not pixel-identical to report'
    summary_path.write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('M7 standalone reproduction: EXECUTION COMPLETE')


if __name__ == "__main__":
    main()
