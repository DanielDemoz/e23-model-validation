# 06. Independent Validation Report

**Simulated validation exercise. Simulated institution, public data, independent reviewer role played for the exercise. Numbers come from `results.json` and `derived.json`.**

E-23 theme: model review independent from model development (principle 3.4, theme-level mapping, see README). Model: SIM-CR-2026-001, Credit Card Default Probability Model, baseline v0.1. Risk tier: Medium-High. Documents reviewed: 01 to 05 in this package, `validation.py`, `derived_checks.py`, their outputs, and the three charts.

## Overall opinion

**Fit for simulated decision-support use with conditions. Not fit for production use, automated decisions, or probability-based calculations.**

The baseline ranks risk moderately (AUC 0.7155), its strongest driver is credible, and no target leakage was found. Against that, the training population represents no real portfolio, protected and proxy attributes are model inputs without legal or fairness review, recall at the default threshold is 0.2411, probabilities are miscalibrated by 0.0509 on average, the gain over one repayment field is small, and there is no out-of-time evidence. This evidence does not support production use. It supports a limited simulation with named findings, owners, and conditions.

## Findings summary

| ID | Grade | Finding | Owner (simulated) |
|---|---|---|---|
| H-1 | High | Training population not representative of any real portfolio | Model Owner |
| H-2 | High | Protected and proxy attributes used as predictors without legal and fairness review | Model Owner with Legal and Privacy |
| M-1 | Medium | Threshold policy unsettled, default 0.5 misses 75.89 percent of defaulters | Risk Committee |
| M-2 | Medium | Probabilities miscalibrated, unsafe for quantitative use | Developer |
| M-3 | Medium | Undocumented codes and unexplained negative bills in training data | Data Owner |
| M-4 | Medium | Age-band fairness: false positive rate for 50 plus near double the 30 to 39 rate | Model Owner |
| M-5 | Medium | Downturn sensitivity: approval rate falls about 10 points under simulated stress, no playbook | Model Owner |
| M-6 | Medium | Small gain over a single-field benchmark, no like-for-like challenger test | Developer |
| L-1 | Low | Duplicate records and minor train-test overlap | Developer |
| L-2 | Low | Correlated feature blocks make individual coefficients unsafe as explanations | Developer |
| L-3 | Low | Small-group fairness rates unstable, reporting standard needed | Model Risk Management |

## High findings

### H-1. Training population not representative

Evidence: 30,000 Taiwan credit card clients, April to September 2005, one market, pre-financial-crisis behaviour, no Canadian data, no current data, no out-of-time test. Every performance and fairness number in this package describes that population only. E-23 expects model data to be representative and fit for use, and this data cannot meet that bar for any real decision.

Risk: scores, thresholds, and fairness patterns do not transfer. The data is two decades old and from another market.

Remediation: rebuild on representative, current, governed data from the actual portfolio, with documented lineage, then full re-validation including an out-of-time test. Until then, simulated use only. This condition cannot close inside this proof of concept, and the approval memo says so.

### H-2. Protected and proxy attributes as predictors

Evidence: sex (coefficient -0.0545), age (0.0709), education (-0.0978), and marital status (-0.0722) are direct model inputs. Measured approval gaps: sex 0.0221, age band 0.0516, marital status 0.0242. Part of each gap is the model using the attribute itself, not only behaviour correlated with it.

Risk: legal exposure under Canadian human rights and privacy law depending on use, customer harm, reputational damage, and decisions that cannot be explained to the customer or a regulator. Predictive value does not settle permissibility.

Remediation: legal, privacy, and fairness review of each attribute before any real use. Default expectation is removal or constraint of protected attributes, followed by remeasurement of performance and fairness, since removal is a model change requiring re-validation. Proxy testing required as well, because behaviour fields can reconstruct removed attributes.

## Medium findings

### M-1. Threshold policy unsettled

Evidence: at threshold 0.5, recall is 0.2411, precision 0.7030, approval rate 0.9241, and 1,259 of 1,659 test defaulters are missed. At 0.3, recall rises only to 0.4653 while precision falls to 0.5619. None of the four thresholds tested is both sensitive and precise, and the 0.5 default carries no business rationale.

Risk: the stated purpose, early identification for account management, is not achieved at the default setting, and whoever accepts the default is making a customer-treatment policy decision without authority or record.

Remediation: committee sets the threshold on documented cost grounds, loss from missed defaulters against cost and customer harm from false flags, with capacity limits stated. Threshold recorded in the inventory. Any later change is a controlled change under document 05.

### M-2. Probabilities miscalibrated

Evidence: expected calibration error 0.0509. Safest decile predicted 0.0443 against observed 0.1213. Riskiest decile predicted 0.5911 against observed 0.6707. Deciles 5 to 8 overestimated, by up to 0.0776. Brier score 0.1456.

Risk: any use of the output as a probability, pricing, provisioning, expected loss, limit setting, customer explanation, inherits errors of up to about 8 percentage points in single deciles.

Remediation: recalibrate on representative data (Platt or isotonic, chosen and justified), revalidate calibration out of time, and prohibit probability use until calibration error meets a committee-set tolerance. Ranking use may continue in the simulation meanwhile.

### M-3. Undocumented codes and unexplained values

Evidence: education codes 0, 5, 6 in 345 records and marriage code 0 in 54 records, none in the data dictionary. Negative bill amounts in 1,930 records (6.43 percent) with no documented business rule. Repayment codes -2 and 0 not cleanly defined in the supplied dictionary, treated as ordinal delay by assumption. The education coefficient (-0.0978) runs against the observed default rates for codes 1 to 3, and undocumented codes may be part of the cause. The 67 test clients with undocumented education codes are missing from the fairness tables.

Risk: the model learned from values that have no documented meaning, and scores depend on them.

Remediation: data owner documents every code and the negative-bill rule, or the values are cleaned under a documented rule with counts reported. The undocumented-code control in document 05 starts in breach (1.15 percent against a 1 percent limit), and affected records are not scored until this closes.

### M-4. Age-band fairness

Evidence: approval rate for clients 50 plus is 0.8845 against 0.9361 for 30 to 39, gap 0.0516, ratio 0.9449. False positive rate for 50 plus is 0.0471 against 0.0249 for 30 to 39, a ratio of 1.89 that is unlikely to be chance (z = 2.73). Equal opportunity gap across age bands is 0.0994. Actual default rate is also highest for 50 plus at 0.2521, so the picture is mixed, not simple bias, and not clean either.

Risk: sound older clients bear a disproportionate share of false flags, with customer harm and age-discrimination exposure, compounded by age being a direct input (H-2).

Remediation: fairness review alongside H-2, including whether age stays in the model, whether thresholds or review paths differ by band, and quarterly fairness monitoring with group sizes shown, per document 05.

### M-5. Downturn sensitivity with no playbook

Evidence: adding 1 to every repayment status code moves score PSI to 1.0283, mean score from 0.2228 to 0.3645, approval rate from 0.9241 to 0.8227. This is a sensitivity test with limits, described in document 05.

Risk: in a real downturn, flag volumes could rise quickly and exceed review capacity, at a time when customers are most vulnerable.

Remediation: documented downturn playbook before deployment: capacity plan, human review expansion, threshold policy under stress, customer treatment principles, and committee triggers. Build a more realistic stress test and run the playbook against it.

### M-6. Small gain over a simple benchmark

Evidence: `PAY_0` alone reaches an AUC of 0.6897 on the full file. The 23-feature model reaches 0.7155 on the test set. In deciles 1 to 7 observed default stays between 0.1200 and 0.1533, so most of the ranking power is in the top three deciles.

Risk: the institution would carry the legal, fairness, and data risk of 23 inputs for a small gain. The current comparison uses different samples, so the true gain is not confirmed.

Remediation: test the model against `PAY_0` alone, and against a version without sex, age, education, and marital status, on the same test clients with confidence intervals. Keep an input only if its contribution justifies its risk.

## Low findings

### L-1. Duplicate records and split overlap

Evidence: 35 duplicate records excluding ID, 21 test rows exactly matching a training row. Performance impact negligible at this scale. Remediation: deduplicate on client key in any rebuild, and keep the overlap check in the validation suite permanently.

### L-2. Coefficients unsafe as standalone explanations

Evidence: bill amount coefficients flip sign across months (BILL_AMT1 -0.3141, BILL_AMT3 0.1059) due to correlated feature blocks. LIMIT_BAL partly encodes the original issuer's prior judgment. Remediation: no customer reason codes from raw coefficients. Build and test reason codes separately if adverse action is ever contemplated, and document the limit-as-proxy issue wherever the score is used.

### L-3. Small-group fairness instability

Evidence: education "others" group has 29 test clients, approval rate 1.0000, true positive rate 0.0000. Rates at that size are noise. Remediation: fairness reporting standard requiring group sizes, pooling or suppression below a minimum count, and confidence intervals where rates drive decisions.

## What validation did not find

No target leakage. Strongest single feature AUC is 0.6897 (PAY_0), largest target correlation 0.3248, ID excluded, preprocessing fit on training data only. No missing values. Train and test distributions match (score PSI 0.0011). The strongest driver, recent repayment delay with coefficient 0.6493 and odds ratio 1.9142 per standard deviation, is economically credible. These passes matter: the model's problems are representativeness, fairness governance, calibration, threshold policy, and small gain over a benchmark.

## Validation scope and limits

This review covers the documents, script, and outputs in this package. It does not cover production systems, data feeds, staff behaviour, customer outcomes, or legal advice, because none exist in the simulation. The independence is also simulated: the model and its review were prepared in the same project. A real validation needs a reviewer who had no part in development. The E-23 mapping is at principle level and is not a compliance assessment. Every figure above traces to `results.json` or `derived.json`.
