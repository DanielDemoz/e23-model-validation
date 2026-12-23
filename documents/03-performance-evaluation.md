# 03. Performance Evaluation

**Simulated validation exercise. Numbers come from `results.json` (produced by `validation.py`) and `derived.json` (produced by `derived_checks.py`). Test set: 7,500 clients, default rate 0.2212.**

E-23 theme: independent review of performance and outcomes (principle 3.4, theme-level mapping, see README). Charts: `roc_curve.png`, `calibration.png`.

## Headline metrics at threshold 0.5

| Measure | Value | Reading |
|---|---|---|
| AUC | 0.7155 | Moderate ranking. The model orders risk better than chance, far from strong. |
| Accuracy | 0.8096 | Looks respectable. It is not, see below. |
| Majority-class baseline accuracy | 0.7788 | Predicting "no default" for everyone already scores 0.7788. |
| Precision | 0.7030 | Of clients flagged as defaulters, 70.30 percent actually defaulted. |
| Recall | 0.2411 | Of clients who actually defaulted, only 24.11 percent were flagged. |
| Specificity | 0.9711 | Of clients who did not default, 97.11 percent were passed as safe. |
| Brier score | 0.1456 | Probability accuracy overall, lower is better. |
| Expected calibration error | 0.0509 | Predicted probabilities are off by about 5.09 percentage points on average. |
| Predicted default rate | 0.0759 | The model flags 7.59 percent of clients while 22.12 percent actually default. |
| Approval rate | 0.9241 | 92.41 percent of test clients are passed as safe at this threshold. |

## Confusion matrix, test set, threshold 0.5

|  | Actually defaulted | Actually did not default |
|---|---|---|
| Flagged as defaulter | 400 (true positives) | 169 (false positives) |
| Passed as safe | 1,259 (false negatives) | 5,672 (true negatives) |

For every defaulter the model catches, it misses about three. In the simulated account-management use, that means most future defaulters receive no early attention, which is the opposite of the stated business purpose.

## Ranking power for the proposed use

The proposed use is ranking, so the main question is how many defaulters sit among the highest scores.

| Clients reviewed, highest scores first | Share of all defaulters found |
|---|---|
| Top 10 percent (750) | 30.32 percent |
| Top 20 percent (1,500) | 48.52 percent |
| Top 30 percent (2,250) | 57.99 percent |

The top decile defaults at 0.6707, which is 3.03 times the average rate. The score is useful at the top.

It is weak below that. In deciles 1 to 7, observed default stays between 0.1200 and 0.1533 while the mean score rises from 0.0443 to 0.2296. The model barely separates risk across 70 percent of clients.

## Comparison with a simple benchmark

`PAY_0`, the most recent repayment status, reaches an AUC of 0.6897 on its own across the full file. The 23-feature model reaches 0.7155 on the test set, a difference of 0.0258. The standard error of the model AUC is about 0.0077.

The two figures use different samples, so this is an indication and not a like-for-like test. It is enough to question whether the other 22 inputs, including sex, age, education, and marital status, earn their place. A like-for-like test on the same clients is required. Finding M-6.

## Why accuracy alone is not validation

Accuracy of 0.8096 looks good in a project update. It says little here, for three reasons.

First, the base rate does most of the work. With a default rate of 0.2212, a rule that flags nobody scores 0.7788 accuracy. The model adds only about 3 percentage points over doing nothing, while missing 75.89 percent of defaulters. Accuracy cannot see that trade because true negatives dominate the count.

Second, accuracy hides the threshold choice. The 0.5 threshold is a software default with no business rationale. Moving it changes who gets flagged, who gets missed, and who bears the cost, while accuracy moves comparatively little. The sensitivity table below shows the real decision the committee owns.

Third, accuracy says nothing about whether the probabilities mean what they claim. A model can rank clients reasonably (AUC 0.7155) and still state probabilities that are systematically wrong, which matters the moment a score feeds pricing, provisioning, limits, or a customer explanation. Calibration, below, is where that shows up.

Validation therefore reports ranking (AUC), error trade-offs at stated thresholds (precision, recall, confusion matrix), and probability quality (Brier score, calibration) together. Any one of them alone can be gamed or misread.

## Threshold sensitivity

| Threshold | Approval rate | Recall | Precision |
|---|---|---|---|
| 0.3 | 0.8168 | 0.4653 | 0.5619 |
| 0.4 | 0.8668 | 0.3803 | 0.6316 |
| 0.5 | 0.9241 | 0.2411 | 0.7030 |
| 0.6 | 0.9621 | 0.1290 | 0.7535 |

Even at a 0.3 threshold, recall is 0.4653, so more than half of defaulters are still missed, and precision falls to 0.5619. None of the four thresholds tested is both sensitive and precise. A lower threshold would catch more defaulters and flag more sound clients. The model's ranking power limits how good that trade can be. Threshold selection must be made on cost grounds (loss from a missed defaulter against cost and customer harm from a false flag) and recorded as a policy decision with an owner. Finding M-1.

## Calibration

Deciles of predicted probability, test set, 750 clients per decile:

| Decile | Mean predicted | Observed default rate | Gap |
|---|---|---|---|
| 1 (safest) | 0.0443 | 0.1213 | -0.0770 |
| 2 | 0.0853 | 0.1200 | -0.0347 |
| 3 | 0.1179 | 0.1347 | -0.0168 |
| 4 | 0.1485 | 0.1480 | +0.0005 |
| 5 | 0.1806 | 0.1240 | +0.0566 |
| 6 | 0.2056 | 0.1280 | +0.0776 |
| 7 | 0.2296 | 0.1533 | +0.0763 |
| 8 | 0.2608 | 0.2093 | +0.0515 |
| 9 | 0.3646 | 0.4027 | -0.0381 |
| 10 (riskiest) | 0.5911 | 0.6707 | -0.0796 |

Expected calibration error is 0.0509. The safest decile has a mean prediction of 0.0443 and an observed default rate of 0.1213, nearly three times higher. The riskiest decile has 0.5911 predicted and 0.6707 observed. Deciles 5 to 8 are overestimated. The largest gaps are similar in size: 0.0796 in decile 10, 0.0776 in decile 6, and 0.0770 in decile 1. The model understates risk at both ends and overstates it in the middle. Probabilities from this model must not be used as probabilities, for pricing, provisioning, expected loss, or customer explanations, until recalibrated and revalidated. Finding M-2. See `calibration.png`.

## Validator conclusion on performance

Ranking is useful in the top three deciles and weak below them. Performance at the default threshold is poor for the stated purpose. The probabilities are not fit for quantitative use. The gain over one repayment field is small. The model may proceed in the simulation as a ranking aid for human review, subject to the conditions in document 07. It may not proceed as an automated decision rule or a probability source.
