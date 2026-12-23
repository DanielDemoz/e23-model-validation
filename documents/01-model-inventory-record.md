# 01. Model Inventory Record

**Simulated validation exercise. Simulated institution, simulated owner, public data.**

E-23 theme: model inventory and risk rating (principles 2.1 and 2.2, theme-level mapping, see README).

## Inventory fields

| Field | Entry |
|---|---|
| Model ID (simulated) | SIM-CR-2026-001 |
| Model name | Credit Card Default Probability Model, baseline v0.1 |
| Model type | Logistic regression with standard scaling, 23 input features |
| Origin | Internally developed in this exercise. No third-party or vendor model, no vendor data. Training data is a public research dataset, which creates the representativeness finding in document 06. |
| Simulated owner | Head, Retail Credit Risk Analytics (simulated role, no real person) |
| Simulated developer | Retail Credit Modelling team (simulated) |
| Simulated independent reviewer | Model Risk Management, second line (simulated, this package) |
| Simulated approver | Retail Credit Risk Committee (simulated) |
| Risk rating | Medium-High, see rationale below |
| Lifecycle stage | Development complete, in independent validation, not deployed |
| Version | 0.1, baseline. No production version exists, so there is no production deployment date. |
| Dependencies | Python, scikit-learn, pandas. No upstream or feeder models. No external data feeds in the simulated design. |
| Data sources | UCI Default of Credit Card Clients (Yeh and Lien, 2009), 30,000 records, Taiwan, April to September 2005. See document 02. |
| Most recent review | December 22, 2026, initial validation in this package |
| Monitoring status | Not started. Plan proposed in document 05. One control is already in breach on the baseline data. |
| Next review date | On any remediation resubmission, or 12 months from approval, whichever is sooner. |

## Intended use statement

The model estimates the probability that an existing credit card client defaults on payment in the following month, given credit limit, demographics as recorded in the dataset, and six months of repayment status, bill amounts, and payment amounts.

Proposed simulated use, once the committee approves document 07: a decision-support score that ranks existing cardholders for account management review, for example to prioritize outreach. A human makes every decision and records any override. The conditions in document 07 must close before any production request.

Explicitly not approved uses:

- Credit granting, limit changes, or account closure, with or without human review.
- Any automated decision.
- Pricing, provisioning, or capital calculations. Calibration error of 0.0509 makes probability outputs unfit for loss estimation without recalibration.
- Any use on a real Canadian portfolio. The training population is Taiwan in 2005.
- Any use where sex, age, education, or marital status influence an individual decision without a documented legal and fairness review. Those fields are predictors in the baseline, which is Finding H-2.

## Business decision affected

In the simulation, the score would rank existing cardholders for account management attention. A false negative (a defaulter scored as safe) means missed early intervention. A false positive (a sound client flagged) means unnecessary outreach, with customer harm and complaint risk. At the tested threshold of 0.5, the model produced 1,259 false negatives and 169 false positives on 7,500 test clients, so the current configuration is heavily weighted toward missing defaulters. The risk committee must set that balance. It should not come from a software default. See document 03.

## Materiality

Simulated materiality is assessed as moderate. The decision affects individual customers and, at portfolio scale, credit losses and collections cost. It does not directly set capital or provisions in the approved use. If the use ever expanded to granting, pricing, or provisioning, materiality would be high and the risk tier and approval authority would rise with it.

## Risk tier and rationale

**Risk tier: Medium-High (simulated scale: Low, Medium, Medium-High, High).**

Rationale, by inherent risk driver:

- Customer impact: direct. Scores would influence treatment of identifiable individuals, with fairness exposure by age band already visible in testing (approval rate gap 0.0516, equal opportunity gap 0.0994). Raises the tier.
- Data reliability: weak. Public 2005 Taiwan data, undocumented codes in 345 education records and 54 marriage records, 1,930 records with negative bill amounts, no lineage to any real source system. Raises the tier.
- Model complexity: low. Logistic regression is transparent, coefficients are inspectable, no autonomy, no self-updating. Lowers the tier.
- Performance uncertainty: material. AUC 0.7155 is moderate and only 0.0258 above the single field `PAY_0` (document 03), recall at the default threshold is 0.2411, calibration error is 0.0509, and there is no out-of-time test. Raises the tier.
- Third-party risk: none in the simulated design. No vendor model or vendor data. Neutral.
- Autonomy: none approved. Human decision-maker required. Lowers the tier, provided the control is real and overrides are logged.

Net: data and customer impact drive the tier. Under E-23's risk-based approach, that tier sets the depth of review, the approval authority, and the monitoring intensity in documents 05 to 07. A Medium-High tier is why this package requires independent validation and committee approval rather than owner sign-off, and why the approval in document 07 is conditional.

## Known limitations recorded at inventory

1. Training population does not represent any real current portfolio.
2. Protected and proxy attributes (sex, age, education, marital status) are model inputs.
3. No out-of-time or out-of-sample-population validation exists. The test set is a random split of the same 2005 population.
4. Probability outputs are miscalibrated. Risk is understated in the safest and riskiest deciles and overstated in the middle.
5. Threshold policy is unsettled. The 0.5 default has no business rationale attached.
6. The model adds little ranking power over one repayment field.
