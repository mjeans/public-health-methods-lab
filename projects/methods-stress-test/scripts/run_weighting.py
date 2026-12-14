"""Rerun or check the response-model extension without touching the core study."""
import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from methods import summarize
from weighting import one_sample


def run(design):
    rows = []
    reps = design["replicates"]
    for scenario in design["scenarios"]:
        samples = [one_sample(design, scenario, i) for i in range(reps)]
        known = np.asarray([sample["Known"] for sample in samples])
        for method in samples[0]:
            a = np.asarray([sample[method] for sample in samples])
            if not np.isfinite(a).all():
                raise ValueError(f"Nonfinite fit: {scenario['name']} / {method}")
            stats = summarize(a[:, :4], truth=0., attempted=reps)
            diff = a[:, 0] - known[:, 0]
            rows.append(dict(
                scenario=scenario["name"], method=method, n=design["n"],
                attempted=reps, successful=stats["successful"], failed=stats["failed"],
                mean_respondents=a[:, 6].mean(), bias=stats["bias"],
                bias_mcse=stats["bias_mcse"], empirical_sd=stats["empirical_sd"],
                mean_se=stats["mean_se"], rmse=stats["rmse"],
                coverage=stats["coverage"], coverage_mcse=stats["coverage_mcse"],
                coverage_lower=stats["coverage_lower"], coverage_upper=stats["coverage_upper"],
                median_max_weight=np.median(a[:, 4]), p95_max_weight=np.quantile(a[:, 4], .95),
                median_ess=np.median(a[:, 5]), p05_ess=np.quantile(a[:, 5], .05),
                paired_vs_known=diff.mean(), paired_mcse=diff.std(ddof=1) / np.sqrt(reps)))
    return rows


def report(design, rows):
    lines = [
        "# What changes when response probabilities must be estimated?",
        "",
        f"Each row summarizes {design['replicates']:,} synthetic samples of {design['n']} people. "
        "Methods within a scenario see identical samples. The population mean is zero. "
        "A positive or negative bias is in outcome units, not percentage points.",
        "",
        "## Accuracy and interval coverage",
        "",
        "| Selection | Response model | Bias (MCSE) | 95% coverage | Monte Carlo 95% interval |",
        "|---|---|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(f"| {r['scenario']} | {r['method']} | {r['bias']:+.3f} ({r['bias_mcse']:.3f}) "
                     f"| {r['coverage']:.1%} | {r['coverage_lower']:.1%} to {r['coverage_upper']:.1%} |")
    lines += [
        "",
        "Known uses the generating probabilities. Fit both estimates the correctly specified "
        "logistic model. Omit X2 fits a model without the second predictor of both response and outcome. "
        "The fitted models' standard errors account for estimating the weights. "
        "The last column quantifies simulation uncertainty about coverage, not uncertainty about an individual's outcome.",
        "",
        "## How much information remains?",
        "",
        "| Selection | Response model | Mean respondents | Median ESS | 5th percentile ESS | Median maximum weight | 95th percentile maximum weight |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(f"| {r['scenario']} | {r['method']} | {r['mean_respondents']:.1f} | {r['median_ess']:.1f} "
                     f"| {r['p05_ess']:.1f} | {r['median_max_weight']:.1f} | {r['p95_max_weight']:.1f} |")
    lines += [
        "",
        "ESS is the effective sample size from unequal weights. Each maximum is computed "
        "within a sample before taking percentiles across samples. No weights were trimmed.",
        "",
        "## Interpretation",
        "",
        "The model omitting X2 produces less extreme weights and larger effective samples, "
        "yet it misses the population mean more often. Weight stability alone does not establish that the right predictors were included.",
        "",
        "Stronger selection leaves fewer effective observations even with known probabilities. "
        "Compare the nominal 95% target with the observed coverage before relying on a large-sample interval. "
        "These mechanisms are synthetic, not a ranking of methods for other surveys.",
        "",
        "[Design and derivation](../docs/weighting.md) · [Full results and paired comparisons](weighting.csv) · [Core study](report.md)",
        "",
    ]
    return "\n".join(lines)


def check_csv(path, rows):
    with path.open(encoding="utf-8", newline="") as f:
        reference = list(csv.DictReader(f))
    for expected, actual in zip(reference, rows, strict=True):
        if expected.keys() != actual.keys():
            raise AssertionError("Unexpected columns in weighting.csv")
        for key, value in actual.items():
            if isinstance(value, str):
                same = expected[key] == value
            else:
                same = np.isclose(float(expected[key]), value, rtol=1e-8, atol=1e-8)
            if not same:
                raise AssertionError(f"{actual['scenario']} / {actual['method']} / {key} changed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Recompute without overwriting files")
    args = parser.parse_args()
    design = json.loads((ROOT / "config/weighting.json").read_text(encoding="utf-8"))
    rows = run(design)
    narrative = report(design, rows)
    csv_file, md_file = ROOT / "outputs/weighting.csv", ROOT / "outputs/weighting.md"
    if args.check:
        check_csv(csv_file, rows)
        if md_file.read_text(encoding="utf-8") != narrative:
            raise AssertionError("The weighting report differs from the rerun")
        print("Weighting extension: all aggregates and report reproduced.")
    else:
        csv_file.parent.mkdir(exist_ok=True)
        with csv_file.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(float(v), 10) if isinstance(v, (float, np.floating)) else v
                                 for k, v in row.items()})
        md_file.write_text(narrative, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
