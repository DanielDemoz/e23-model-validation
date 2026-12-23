# 07. Model Approval Memo

**Simulated validation exercise. Simulated risk committee, simulated owners, public data.**

To: Retail Credit Risk Committee (simulated)
From: Model Risk Management, independent validation (simulated)
Subject: SIM-CR-2026-001, Credit Card Default Probability Model v0.1, approval decision
Risk tier: Medium-High. E-23 theme: risk-based approval authority (principle 2.3, theme-level mapping, see README).

## Recommendation

**Approve with conditions, for simulated decision-support use only. Production use is not approved.**

The model may be used in this proof of concept as a ranking aid for human review of simulated account management cases. It may not be used for automated decisions, credit granting, pricing, provisioning, limit actions, or any real customer. Conditions below must close, with re-validation, before any production approval is even requested.

## Why conditional approval, in one paragraph

Independent validation found a moderate ranking model (AUC 0.7155) with a credible main driver (recent repayment delay) and no target leakage. It also found that the training data represents no real portfolio (Taiwan, 2005), protected attributes are model inputs without legal review, the default threshold misses 75.89 percent of defaulters (recall 0.2411), probabilities are miscalibrated by 0.0509 on average, clients aged 50 plus carry 1.89 times the false positive rate of the 30 to 39 band (0.0471 against 0.0249), and the model adds little over one repayment field (AUC 0.7155 against 0.6897). Those findings bar production use. They do not bar a governed simulation whose purpose is to demonstrate validation, provided the limits are explicit and enforced.

## Conditions, owners, and dates

Dates are simulated planning dates from committee approval, stated so the conditions are trackable rather than aspirational.

| # | Condition (finding) | Owner | Due |
|---|---|---|---|
| 1 | Rebuild on representative, current, governed portfolio data with documented lineage, then full re-validation including out-of-time testing (H-1). Cannot close on the current dataset. | Model Owner | Before any production request |
| 2 | Legal, privacy, and fairness review of sex, age, education, and marital status as inputs. Remove or constrain as directed, test for proxies, remeasure performance and fairness (H-2, M-4). | Model Owner with Legal and Privacy | 60 days |
| 3 | Committee sets the decision threshold on documented cost grounds, with capacity limits. The 0.5 software default is not approved as policy (M-1). | Risk Committee | 30 days |
| 4 | Recalibrate probabilities and revalidate calibration out of time. Probability use prohibited until calibration meets committee tolerance (M-2). | Developer | 90 days after condition 1 delivers representative data |
| 5 | Document or clean undocumented education and marriage codes and negative bill amounts under written data rules with counts (M-3). Records with undocumented codes are not scored until this closes. | Data Owner | 45 days |
| 6 | Downturn playbook: capacity, human review expansion, threshold policy under stress, customer treatment principles (M-5). | Model Owner | 60 days |
| 7 | Monitoring per document 05 in place before any expanded use, including drift, calibration, fairness with group sizes, override, and complaint tracking. The undocumented-code control starts in breach. | Model Owner, reviewed by Model Risk Management | Before expanded use |
| 8 | No customer reason codes from raw coefficients. Reason codes, if ever needed, built and tested separately (L-2). | Developer | Before any adverse action use |
| 9 | Test the model against `PAY_0` alone and against a version without protected attributes, on the same test clients (M-6). | Developer | 45 days |

## Residual risks the committee is accepting in the simulation

- Representativeness risk remains total: nothing measured here transfers to a real portfolio, and anyone quoting these metrics outside the simulation misrepresents them.
- Fairness risk remains open until condition 2 closes. Approval gaps by sex (0.0221), age band (0.0516), and marital status (0.0242) are measured, explained in part by outcome differences, and not yet judged acceptable by anyone with authority to judge.
- Decision risk at any threshold: even at 0.3, recall is 0.4653. More than half of defaulters are still missed at that setting, and the business must plan for that.
- Calibration risk: scores rank, they do not state probabilities. They must not be used as probabilities.
- Conduct risk if limits leak: a simulation that drifts into real decisions without re-approval. The inventory record, this memo, and the change control in document 05 set those limits.

## Decision requested

Approve the model for simulated decision-support use under the conditions and limits above, with Model Risk Management tracking condition closure and reporting breaches to this committee. Production approval requires a new submission on representative data and a new validation opinion.
