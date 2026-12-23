#!/usr/bin/env python3
"""
E-23 Independent Model Validation proof of concept (SIMULATED exercise).

Downloads the public UCI "Default of Credit Card Clients" dataset
(Yeh and Lien, 2009; 30,000 credit card clients in Taiwan, April to
September 2005), trains a logistic regression baseline, and runs the
validation checks documented in documents/01 to 07:
data quality and leakage, performance, calibration, fairness,
explainability (coefficients), and drift (PSI).

Outputs, written next to this script:
  results.json, roc_curve.png, calibration.png, fairness.png

Run:  python3 validation.py
Requires: scikit-learn, pandas, numpy, matplotlib, xlrd (for the .xls).
"""
import io
import json
import urllib.request
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, brier_score_loss,
                             confusion_matrix, precision_score, recall_score,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
UCI_URL = ("https://archive.ics.uci.edu/static/public/350/"
           "default+of+credit+card+clients.zip")
TARGET = "default payment next month"
RANDOM_STATE = 42
THRESHOLD = 0.5


def load_data():
    """Download the UCI zip and read the .xls inside it."""
    req = urllib.request.Request(UCI_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        blob = resp.read()
    zf = zipfile.ZipFile(io.BytesIO(blob))
    xls_name = [n for n in zf.namelist() if n.lower().endswith(".xls")][0]
    with zf.open(xls_name) as fh:
        df = pd.read_excel(fh, header=1, engine="xlrd")
    return df


def psi(expected, actual, buckets=10):
    """Population Stability Index between two score/feature samples."""
    breakpoints = np.unique(np.quantile(expected, np.linspace(0, 1, buckets + 1)))
    breakpoints[0], breakpoints[-1] = -np.inf, np.inf
    e_counts = np.histogram(expected, breakpoints)[0] / len(expected)
    a_counts = np.histogram(actual, breakpoints)[0] / len(actual)
    e_counts = np.clip(e_counts, 1e-6, None)
    a_counts = np.clip(a_counts, 1e-6, None)
    return float(np.sum((a_counts - e_counts) * np.log(a_counts / e_counts)))


def group_fairness(frame, group_col, labels):
    """Approval rate and error rates by group. Approve = predicted no default."""
    out = {}
    for code, label in labels.items():
        sub = frame[frame[group_col] == code]
        if len(sub) == 0:
            continue
        approved = (sub["pred"] == 0)
        actual_default = (sub[TARGET] == 1)
        tp = int(((sub["pred"] == 1) & actual_default).sum())
        fn = int(((sub["pred"] == 0) & actual_default).sum())
        fp = int(((sub["pred"] == 1) & ~actual_default).sum())
        tn = int(((sub["pred"] == 0) & ~actual_default).sum())
        out[label] = {
            "n": int(len(sub)),
            "actual_default_rate": round(float(actual_default.mean()), 4),
            "approval_rate": round(float(approved.mean()), 4),
            "true_positive_rate": round(tp / (tp + fn), 4) if tp + fn else None,
            "false_positive_rate": round(fp / (fp + tn), 4) if fp + tn else None,
        }
    rates = [v["approval_rate"] for v in out.values()]
    tprs = [v["true_positive_rate"] for v in out.values()
            if v["true_positive_rate"] is not None]
    return {
        "groups": out,
        "approval_rate_max_gap": round(max(rates) - min(rates), 4),
        "approval_rate_min_max_ratio": round(min(rates) / max(rates), 4),
        "equal_opportunity_max_gap": round(max(tprs) - min(tprs), 4),
    }


def main():
    df = load_data()
    results = {"dataset": {
        "name": "UCI Default of Credit Card Clients (Yeh and Lien, 2009)",
        "source_url": UCI_URL,
        "description": ("30,000 credit card clients in Taiwan, billing and "
                        "payment history April to September 2005, target is "
                        "default payment in the following month."),
        "simulated_exercise": True,
    }}

    feature_cols = [c for c in df.columns if c not in ("ID", TARGET)]
    X, y = df[feature_cols], df[TARGET]

    # ---- Data quality checks -------------------------------------------
    dq = {}
    dq["rows"] = int(len(df))
    dq["columns"] = int(len(df.columns))
    dq["missing_cells_total"] = int(df.isna().sum().sum())
    dq["duplicate_ids"] = int(df["ID"].duplicated().sum())
    dq["duplicate_rows_excluding_id"] = int(
        df.drop(columns=["ID"]).duplicated().sum())
    dq["target_rate"] = round(float(y.mean()), 4)
    dq["target_counts"] = {str(k): int(v) for k, v in y.value_counts().items()}
    # Documented code ranges vs observed codes (data dictionary check)
    dq["education_codes_observed"] = sorted(int(v) for v in df["EDUCATION"].unique())
    dq["education_undocumented_codes"] = {
        str(int(k)): int(v) for k, v in df["EDUCATION"].value_counts().items()
        if k not in (1, 2, 3, 4)}
    dq["marriage_codes_observed"] = sorted(int(v) for v in df["MARRIAGE"].unique())
    dq["marriage_undocumented_codes"] = {
        str(int(k)): int(v) for k, v in df["MARRIAGE"].value_counts().items()
        if k not in (1, 2, 3)}
    dq["pay_status_codes_observed"] = sorted(
        int(v) for v in pd.unique(df[["PAY_0", "PAY_2", "PAY_3",
                                      "PAY_4", "PAY_5", "PAY_6"]].values.ravel()))
    dq["limit_bal_min"] = float(df["LIMIT_BAL"].min())
    dq["limit_bal_max"] = float(df["LIMIT_BAL"].max())
    dq["age_min"] = int(df["AGE"].min())
    dq["age_max"] = int(df["AGE"].max())
    bill_cols = [c for c in df.columns if c.startswith("BILL_AMT")]
    dq["negative_bill_amount_rows"] = int((df[bill_cols] < 0).any(axis=1).sum())
    results["data_quality"] = dq

    # ---- Split ----------------------------------------------------------
    X_train, X_test, y_train, y_test, idx_train, idx_test = train_test_split(
        X, y, df.index, test_size=0.25, random_state=RANDOM_STATE, stratify=y)
    results["split"] = {
        "train_rows": int(len(X_train)), "test_rows": int(len(X_test)),
        "train_default_rate": round(float(y_train.mean()), 4),
        "test_default_rate": round(float(y_test.mean()), 4),
        "random_state": RANDOM_STATE, "stratified": True,
    }

    # ---- Leakage checks -------------------------------------------------
    leak = {}
    corr = X.assign(_y=y).corr(numeric_only=True)["_y"].drop("_y").abs()
    leak["max_abs_correlation_with_target"] = {
        "feature": str(corr.idxmax()), "value": round(float(corr.max()), 4)}
    single_auc = {}
    for c in feature_cols:
        try:
            single_auc[c] = roc_auc_score(y, X[c])
        except ValueError:
            pass
    best = max(single_auc, key=lambda c: max(single_auc[c], 1 - single_auc[c]))
    leak["strongest_single_feature_auc"] = {
        "feature": best, "auc": round(float(single_auc[best]), 4)}
    train_keys = set(map(tuple, X_train.values.tolist()))
    overlap = sum(1 for row in X_test.values.tolist() if tuple(row) in train_keys)
    leak["exact_feature_row_overlap_test_in_train"] = int(overlap)
    leak["id_in_features"] = bool("ID" in feature_cols)
    results["leakage"] = leak

    # ---- Baseline model -------------------------------------------------
    model = make_pipeline(StandardScaler(),
                          LogisticRegression(max_iter=1000, C=1.0))
    model.fit(X_train, y_train)
    proba = model.predict_proba(X_test)[:, 1]
    pred = (proba >= THRESHOLD).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    perf = {
        "threshold": THRESHOLD,
        "auc": round(float(roc_auc_score(y_test, proba)), 4),
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "precision": round(float(precision_score(y_test, pred)), 4),
        "recall": round(float(recall_score(y_test, pred)), 4),
        "specificity": round(float(tn / (tn + fp)), 4),
        "brier_score": round(float(brier_score_loss(y_test, proba)), 4),
        "confusion_matrix": {"tp": int(tp), "fp": int(fp),
                             "fn": int(fn), "tn": int(tn)},
        "predicted_default_rate": round(float(pred.mean()), 4),
        "majority_class_baseline_accuracy": round(
            float(max(y_test.mean(), 1 - y_test.mean())), 4),
    }
    # Calibration in deciles of predicted probability
    cal = pd.DataFrame({"p": proba, "y": y_test.values})
    cal["bin"] = pd.qcut(cal["p"], 10, duplicates="drop")
    cal_table = cal.groupby("bin", observed=True).agg(
        n=("y", "size"), mean_predicted=("p", "mean"),
        observed_rate=("y", "mean")).reset_index(drop=True)
    perf["calibration_deciles"] = [
        {"decile": int(i + 1), "n": int(r.n),
         "mean_predicted": round(float(r.mean_predicted), 4),
         "observed_rate": round(float(r.observed_rate), 4)}
        for i, r in cal_table.iterrows()]
    perf["expected_calibration_error"] = round(float(
        (cal_table["n"] / cal_table["n"].sum()
         * (cal_table["mean_predicted"] - cal_table["observed_rate"]).abs()
         ).sum()), 4)
    # Threshold sensitivity: what a lower cut-off would trade
    sens = []
    for t in (0.3, 0.4, 0.5, 0.6):
        p_t = (proba >= t).astype(int)
        sens.append({"threshold": t,
                     "approval_rate": round(float((p_t == 0).mean()), 4),
                     "recall": round(float(recall_score(y_test, p_t)), 4),
                     "precision": round(float(precision_score(y_test, p_t)), 4)})
    perf["threshold_sensitivity"] = sens
    results["performance"] = perf

    # ---- Fairness -------------------------------------------------------
    test_frame = df.loc[idx_test].copy()
    test_frame["pred"] = pred
    test_frame["age_band"] = pd.cut(
        test_frame["AGE"], [0, 29, 39, 49, 200],
        labels=["under 30", "30 to 39", "40 to 49", "50 plus"]).astype(str)
    fairness = {
        "sex": group_fairness(test_frame, "SEX", {1: "male", 2: "female"}),
        "age_band": group_fairness(
            test_frame, "age_band",
            {b: b for b in ["under 30", "30 to 39", "40 to 49", "50 plus"]}),
        "education": group_fairness(
            test_frame, "EDUCATION",
            {1: "graduate school", 2: "university", 3: "high school",
             4: "others documented"}),
        "marriage": group_fairness(
            test_frame, "MARRIAGE",
            {1: "married", 2: "single", 3: "others documented"}),
    }
    results["fairness"] = fairness

    # ---- Explainability: standardized coefficients ----------------------
    lr = model.named_steps["logisticregression"]
    coefs = pd.Series(lr.coef_[0], index=feature_cols)
    results["coefficients_standardized"] = {
        str(k): round(float(v), 4)
        for k, v in coefs.reindex(coefs.abs().sort_values(ascending=False).index).items()}
    results["top_drivers"] = [
        {"feature": str(k), "coefficient": round(float(v), 4),
         "odds_ratio_per_sd": round(float(np.exp(v)), 4)}
        for k, v in coefs.reindex(coefs.abs().sort_values(ascending=False).index).head(8).items()]

    # ---- Drift: PSI train vs test, and a simulated population shift ----
    train_proba = model.predict_proba(X_train)[:, 1]
    drift = {
        "score_psi_train_vs_test": round(psi(train_proba, proba), 4),
        "feature_psi_train_vs_test": {
            c: round(psi(X_train[c].values, X_test[c].values), 4)
            for c in ("LIMIT_BAL", "AGE", "PAY_0", "BILL_AMT1")},
    }
    # Simulated downturn: repayment delays worsen by one month for everyone
    X_shift = X_test.copy()
    for c in ("PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"):
        X_shift[c] = X_shift[c] + 1
    shift_proba = model.predict_proba(X_shift)[:, 1]
    drift["simulated_downturn"] = {
        "description": ("Every test client's repayment delay worsened by one "
                        "month on all six PAY fields, then rescored."),
        "score_psi_vs_test": round(psi(proba, shift_proba), 4),
        "mean_score_before": round(float(proba.mean()), 4),
        "mean_score_after": round(float(shift_proba.mean()), 4),
        "approval_rate_before": round(float((pred == 0).mean()), 4),
        "approval_rate_after": round(
            float((shift_proba < THRESHOLD).mean()), 4),
    }
    results["drift"] = drift

    # ---- Charts ---------------------------------------------------------
    fpr, tpr, _ = roc_curve(y_test, proba)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(fpr, tpr, label=f"Logistic regression, AUC {perf['auc']}")
    ax.plot([0, 1], [0, 1], linestyle="--", color="grey", label="Chance")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate")
    ax.set_title("ROC curve, test set (simulated validation exercise)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / "roc_curve.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(cal_table["mean_predicted"], cal_table["observed_rate"],
            marker="o", label="Model, by predicted-probability decile")
    ax.plot([0, 0.7], [0, 0.7], linestyle="--", color="grey",
            label="Perfect calibration")
    ax.set_xlabel("Mean predicted default probability")
    ax.set_ylabel("Observed default rate")
    ax.set_title("Calibration, test set (simulated validation exercise)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(HERE / "calibration.png", dpi=150)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, key, title in zip(axes, ("sex", "age_band"),
                              ("Approval rate by sex",
                               "Approval rate by age band")):
        groups = fairness[key]["groups"]
        ax.bar(list(groups.keys()),
               [g["approval_rate"] for g in groups.values()])
        ax.set_title(title)
        ax.set_ylim(0, 1)
        ax.tick_params(axis="x", rotation=30)
    axes[0].set_ylabel("Approval rate (predicted no default)")
    fig.suptitle("Fairness check, test set (simulated validation exercise)")
    fig.tight_layout()
    fig.savefig(HERE / "fairness.png", dpi=150)
    plt.close(fig)

    with open(HERE / "results.json", "w") as fh:
        json.dump(results, fh, indent=2)
    print(json.dumps({"auc": perf["auc"], "accuracy": perf["accuracy"],
                      "recall": perf["recall"],
                      "precision": perf["precision"]}, indent=2))
    print("Wrote results.json, roc_curve.png, calibration.png, fairness.png")


if __name__ == "__main__":
    main()
