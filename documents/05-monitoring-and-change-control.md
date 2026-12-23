# 05. Monitoring and Change Control Plan

**Simulated validation exercise. Drift numbers come from `results.json` (produced by `validation.py`). Other baseline figures come from `derived.json` (produced by `derived_checks.py`). Thresholds below are proposed policy for the simulated Medium-High tier model, to be approved by the simulated risk committee, not measured facts.**

E-23 theme: deployment with quality and change control, monitoring against defined thresholds including drift, and formal decommission (principles 3.5 and 3.6, theme-level mapping, see README).

## What monitoring must catch

Three distinct failure modes, monitored separately because they need different responses:

1. Population drift: the clients being scored stop resembling the clients the model was built on.
2. Performance decay: the score stops ranking or calibrating as validated, which can only be measured once outcomes mature, one month after scoring in this design.
3. Operational failure: feeds break, fields go missing, overrides spike, complaints rise. No statistic in this package tests this, which is why it is monitored explicitly rather than assumed.

## Drift evidence from this exercise

Population Stability Index (PSI) compares distributions. Working convention: below 0.10 stable, 0.10 to 0.25 watch, above 0.25 material shift. These bands are industry convention, not an E-23 requirement, and the committee should set its own.

| Comparison | PSI | Reading |
|---|---|---|
| Score distribution, train vs test | 0.0011 | Stable, as expected for a random split of one population. It shows only that the split worked. |
| LIMIT_BAL, train vs test | 0.0013 | Stable. |
| AGE, train vs test | 0.0018 | Stable. |
| PAY_0, train vs test | 0.0003 | Stable. |
| BILL_AMT1, train vs test | 0.0014 | Stable. |
| Simulated downturn, score PSI vs test | 1.0283 | Severe shift, by construction. See below. |

The simulated downturn added 1 to every test client's repayment status code on all six PAY fields and rescored. Mean predicted default probability rose from 0.2228 to 0.3645, approval rate fell from 0.9241 to 0.8227, and score PSI hit 1.0283, roughly four times the material-shift band.

This is a sensitivity test, not a forecast. Adding 1 to every code also changes clients who are not late: -2 (generally read as no consumption) becomes -1 (paid duly), and -1 becomes 0 (generally read as revolving credit). Neither is an extra month of delay. Bills and payments were held fixed. A real downturn would look different.

The test still shows two things. The PSI metric reacts to a large shift in repayment status. The flag rate is also sensitive: about ten percentage points of the portfolio crosses the flag line at once, which could exceed account management capacity. A downturn playbook, including whether thresholds adjust or human review expands, must be decided before deployment, not during the event. Finding M-5.

## Monitoring schedule and thresholds (proposed)

Owner: Model Owner (simulated Head, Retail Credit Risk Analytics) runs monitoring. Model Risk Management (second line) reviews results and owns breach escalation. Breaches go to the risk committee.

| Check | Frequency | Watch threshold | Breach threshold | Response on breach |
|---|---|---|---|---|
| Score PSI vs validation baseline | Monthly | 0.10 | 0.25 | Owner explains shift within 10 business days. An unexplained breach suspends flagging pending review. |
| Key feature PSI (PAY_0, LIMIT_BAL, BILL_AMT1, AGE) | Monthly | 0.10 | 0.25 | Data owner confirms feed integrity first, then population review. |
| Approval and flag rates | Monthly | Move of 3 percentage points from baseline 0.9241 approval | Move of 5 percentage points | Committee notification, capacity and customer impact assessment. |
| Missing or undocumented code rates | Monthly | Any undocumented code above 0.5 percent of records | Above 1 percent, or any feed field fully missing | Scoring pauses for affected records. **Starts in breach.** Undocumented education codes are 345 of 30,000 records, or 1.15 percent. Affected records are not scored until the data rules close (Finding M-3). |
| AUC on matured outcomes, reported beside the AUC of `PAY_0` alone | Monthly, one month lag | Below 0.70 | Below 0.69, or no better than `PAY_0` alone | Re-validation triggered. Validated AUC is 0.7155 and `PAY_0` alone reaches 0.6897, so below 0.69 the model adds nothing over one field. The AUC standard error is about 0.0077 on 7,500 clients, so one watch signal needs confirmation the next month. |
| Calibration error on matured outcomes | Quarterly | Above 0.06 | Above 0.08 | Recalibration required before any probability use. Baseline is 0.0509, just under the watch limit. Probability use stays prohibited until Finding M-2 closes. |
| Recall and precision at approved threshold | Quarterly | Recall below 0.22 or precision below 0.65 | Recall below 0.20 | Threshold policy review by committee. |
| Fairness: approval gaps and false positive rates by sex and age band | Quarterly | Age approval gap above 0.06, or any group false positive rate double another | Age approval gap above 0.08 | Fairness review with legal and privacy. Baseline age gap is 0.0516 and the 50 plus false positive rate is 1.89 times the 30 to 39 rate. Both are just under the watch limits. Group sizes must be reported, small groups pooled. |
| Human override rate and reasons | Monthly | Overrides above 10 percent of flagged cases | Above 20 percent, or overrides concentrated in one group | Review whether staff trust the score, and whether overrides help or harm outcomes. |
| Complaints referencing the score | Monthly | Any upheld complaint | Pattern of complaints | Customer impact review, possible suspension. |

## Change control: re-validation versus notification

Re-validation by Model Risk Management, with committee approval where the tier requires it, is triggered by:

- Any change to features, including removing sex, age, education, or marital status under Finding H-2. Removing inputs is a model change, not a tweak, and performance and fairness must be remeasured.
- Retraining on new data, a new population, or a new time period. This includes the move from 2005 Taiwan data to any real portfolio, which is effectively a new model.
- Algorithm change, hyperparameter change beyond a pre-approved range, or recalibration.
- Threshold change. The threshold is policy, and moving it changes customer treatment.
- Change of use, for example from account management ranking to granting, pricing, or limit decisions. Change of use also re-rates the risk tier.
- Performance, calibration, drift, or fairness breach as defined above.
- Vendor or third-party involvement introduced where none existed, including vendor data. E-23 treats third-party models as in scope for inventory, rating, and review, and this model currently has none.
- Twelve months elapsed since last validation, regardless of performance, for a Medium-High tier model.

Notification to Model Risk Management, with documentation updated in the inventory, is sufficient for:

- Infrastructure changes with no effect on scores, verified by parallel-run comparison on a fixed sample.
- Bug fixes that restore documented behaviour, with evidence the fix does what the documentation says.
- Monitoring report format changes.
- Owner or developer personnel changes, with handover recorded.

Anything not clearly in the notification list is treated as re-validation. When in doubt, ask second line before the change, not after.

## Decommissioning

The model is formally decommissioned when a replacement is approved, the use ends, or a breach cannot be remediated. Decommissioning means: scoring stops, downstream users are notified, the inventory record is retained with status decommissioned and the reason recorded, documentation and validation evidence are archived, and any customer decisions still in flight under the old score are identified. A model that is no longer used must not stay in the inventory as live.

## Validator conclusion on monitoring

The drift checks run and react to a large shift. One control starts in breach on day one: undocumented education codes. Three measures start just under their watch limits: calibration error, the age approval gap, and the age false positive ratio. Monitoring does not fix a weak baseline. It shows when the baseline gets worse. That is why approval in document 07 is conditional and simulated-use only.
