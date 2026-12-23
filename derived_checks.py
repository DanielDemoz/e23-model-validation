#!/usr/bin/env python3
"""Second-pass checks for the E-23 Model Validation Proof of Concept.

Reads results.json (written by validation.py), confirms that the headline
metrics agree with the confusion matrix, and works out the figures that the
documents quote but results.json does not store. Writes derived.json.
Uses the standard library only.

Counts by group are recovered from rounded rates in results.json.

Run:  python3 derived_checks.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def wilson(k, n, z=1.96):
    """95 percent Wilson interval for a proportion."""
    p, d = k / n, 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(mid - half, 4), round(mid + half, 4)]


def two_prop_z(k1, n1, k2, n2):
    q = (k1 + k2) / (n1 + n2)
    return (k1 / n1 - k2 / n2) / math.sqrt(q * (1 - q) * (1 / n1 + 1 / n2))


def group_counts(g):
    d = round(g["n"] * g["actual_default_rate"])
    s = g["n"] - d
    return {"defaulters": d, "caught": round(d * g["true_positive_rate"]),
            "non_defaulters": s,
            "false_flags": round(s * g["false_positive_rate"])}


def main():
    r = json.loads((HERE / "results.json").read_text())
    perf, fair, rows = r["performance"], r["fairness"], r["data_quality"]["rows"]
    n_test = r["split"]["test_rows"]
    cm = perf["confusion_matrix"]
    tp, fp, fn, tn = (cm[k] for k in ("tp", "fp", "fn", "tn"))
    pos, neg = tp + fn, fp + tn

    # 1. Headline metrics must agree with the confusion matrix
    for name, value in {"precision": tp / (tp + fp), "recall": tp / pos,
                        "specificity": tn / neg,
                        "accuracy": (tp + tn) / n_test}.items():
        assert abs(value - perf[name]) < 1e-4, f"{name} does not reconcile"

    # 2. Ranking: how many defaulters sit in the top-scored clients
    dec = perf["calibration_deciles"]
    hits = [round(d["n"] * d["observed_rate"]) for d in dec]
    assert sum(hits) == pos, "decile counts do not add up to all defaulters"
    ranking = {f"top_{10 * k}_percent_capture": round(sum(hits[-k:]) / pos, 4)
               for k in (1, 2, 3)}
    ranking["top_decile_lift"] = round(
        dec[-1]["observed_rate"] / (pos / n_test), 2)
    low = [d["observed_rate"] for d in dec[:7]]
    ranking["observed_rate_range_deciles_1_to_7"] = [min(low), max(low)]

    # 3. Calibration gap by decile
    gaps = {str(d["decile"]): round(d["mean_predicted"] - d["observed_rate"], 4)
            for d in dec}

    # 4. Benchmark and AUC sampling error (Hanley and McNeil, 1982)
    a = perf["auc"]
    q1, q2 = a / (2 - a), 2 * a * a / (1 + a)
    se = math.sqrt((a * (1 - a) + (pos - 1) * (q1 - a * a)
                    + (neg - 1) * (q2 - a * a)) / (pos * neg))
    single = r["leakage"]["strongest_single_feature_auc"]["auc"]
    benchmark = {"model_auc_test": a, "pay_0_auc_full_file": single,
                 "difference": round(a - single, 4),
                 "model_auc_standard_error": round(se, 4)}

    # 5. Fairness: counts, intervals, clients left out of the group tables
    fairness = {}
    for attr, block in fair.items():
        groups = {}
        for label, g in block["groups"].items():
            c = group_counts(g)
            c["false_positive_rate_ci95"] = wilson(c["false_flags"],
                                                   c["non_defaulters"])
            groups[label] = c
        fairness[attr] = {
            "groups": groups,
            "test_clients_not_in_table":
                n_test - sum(g["n"] for g in block["groups"].values())}
    age = fairness["age_band"]["groups"]
    o, m = age["50 plus"], age["30 to 39"]
    f = fair["age_band"]["groups"]
    fairness["age_false_positive_ratio"] = round(
        f["50 plus"]["false_positive_rate"]
        / f["30 to 39"]["false_positive_rate"], 2)
    fairness["age_false_positive_z"] = round(two_prop_z(
        o["false_flags"], o["non_defaulters"],
        m["false_flags"], m["non_defaulters"]), 2)
    s = fair["sex"]["groups"]
    fairness["sex_false_positive_ratio"] = round(
        s["male"]["false_positive_rate"]
        / s["female"]["false_positive_rate"], 2)
    w = fair["marriage"]["groups"]
    fairness["married_vs_single_true_positive_gap"] = round(
        w["married"]["true_positive_rate"]
        - w["single"]["true_positive_rate"], 4)

    # 6. Undocumented codes as a share of the file
    dq = r["data_quality"]
    edu = sum(dq["education_undocumented_codes"].values())
    mar = sum(dq["marriage_undocumented_codes"].values())
    codes = {"education_records": edu, "education_percent": round(100 * edu / rows, 2),
             "marriage_records": mar, "marriage_percent": round(100 * mar / rows, 2)}

    out = {"ranking": ranking, "calibration_gap_by_decile": gaps,
           "benchmark": benchmark, "fairness": fairness,
           "undocumented_codes": codes}
    (HERE / "derived.json").write_text(json.dumps(out, indent=2) + "\n")
    print("All reconciliation checks passed. Wrote derived.json")


if __name__ == "__main__":
    main()
