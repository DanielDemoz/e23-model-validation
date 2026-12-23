# E-23 Model Validation Proof of Concept

Independent Model Validation under OSFI E-23, as a simulated exercise on public data.

**Summary page:** https://danieldemoz.github.io/e23-model-validation/
**Status:** proof of concept. No real institution, client, or portfolio is involved.

## What it does

I take a plain credit default model and review it the way a bank's second-line validation team would. The review follows the themes of OSFI Guideline E-23, Model Risk Management (2027), which takes effect on May 1, 2027. It covers the model inventory, data, performance, fairness, explainability, monitoring, graded findings, and an approval memo with conditions.

The model is a logistic regression on purpose. The project is about the evidence and the decision, not the algorithm.

## Decision

**Approve with conditions, for simulated use only. Production use is not approved.**

The review raised 11 findings: 2 high, 6 medium, and 3 low.

| Finding | Evidence |
|---|---|
| The training data does not represent a current Canadian portfolio (H-1) | Taiwan, 2005, no out-of-time test |
| Protected attributes are model inputs with no legal or fairness review (H-2) | Sex, age, education, marital status |
| The default threshold misses most defaulters (M-1) | Recall 0.2411 at threshold 0.5 |
| The probabilities are not reliable (M-2) | Calibration error 0.0509, up to 0.0796 in one decile |
| Undocumented codes affect scores (M-3) | 345 education records, 1.15 percent, above the proposed 1 percent limit |
| Sound clients aged 50 plus are falsely flagged more often (M-4) | 0.0471 against 0.0249 for ages 30 to 39 |
| No plan for a downturn (M-5) | Approval rate falls from 0.9241 to 0.8227 in a sensitivity test |
| The model adds little over one repayment field (M-6) | AUC 0.7155 against 0.6897 for `PAY_0` alone |

## Results

Test set of 7,500 clients, threshold 0.5.

| Measure | Value |
|---|---|
| AUC | 0.7155 |
| Accuracy | 0.8096 |
| Accuracy of predicting "no default" for everyone | 0.7788 |
| Precision | 0.7030 |
| Recall | 0.2411 |
| Brier score | 0.1456 |
| Defaulters found in the top 10 percent of scores | 30.32 percent |
| Defaulters found in the top 20 percent of scores | 48.52 percent |

The score is useful for ranking the riskiest clients. It barely separates the other 70 percent.

## Documents and E-23 principles

| Document | E-23 principle |
|---|---|
| [01 Model inventory record](documents/01-model-inventory-record.md) | 2.1 identification, 2.2 risk rating |
| [02 Data quality and leakage](documents/02-data-quality-and-leakage.md) | 3.2 model data |
| [03 Performance evaluation](documents/03-performance-evaluation.md) | 3.4 model review |
| [04 Fairness and explainability](documents/04-fairness-and-explainability.md) | 3.2 model data, 3.3 development |
| [05 Monitoring and change control](documents/05-monitoring-and-change-control.md) | 3.5 deployment, 3.6 monitoring and decommissioning |
| [06 Independent validation report](documents/06-independent-validation-report.md) | 3.4 model review |
| [07 Model approval memo](documents/07-model-approval-memo.md) | 2.3 risk management intensity |

Start with document 06 for the findings, or document 07 for the decision.

The mapping is at principle level, checked against the [guideline on OSFI's website](https://www.osfi-bsif.gc.ca/en/guidance/guidance-library/guideline-e-23-model-risk-management-2027) in December 2026. It is not a compliance assessment. OSFI has not reviewed or endorsed this project.

## How to run

```bash
pip install -r requirements.txt
python3 validation.py       # downloads the data, trains the model, writes results.json and the charts
python3 derived_checks.py   # reconciles results.json and writes derived.json
```

Every model metric in the documents comes from `results.json` or `derived.json`. Monitoring limits are proposed policy, not measured results.

## Limits

- The independence is simulated. The model and its review were prepared in the same project. A real validation needs a reviewer who had no part in development.
- The data is from Taiwan in 2005. None of the results apply to a real portfolio.
- The test set is a random split of the same data. There is no later period to test on.
- The comparison with `PAY_0` uses the full file for one figure and the test set for the other. A like-for-like test is a condition in document 07.
- This is not legal advice or a compliance assessment.

## Data

Yeh, I. (2009). *Default of Credit Card Clients* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H. Licensed under CC BY 4.0. The script downloads the file from UCI. The data is not stored in this repository.

## Author

Daniel S. Demoz, Toronto. [danieldemoz.com](https://danieldemoz.com) | [LinkedIn](https://www.linkedin.com/in/daniel-s-demoz)
