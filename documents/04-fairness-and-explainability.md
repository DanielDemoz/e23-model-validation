# 04. Fairness and Explainability

**Simulated validation exercise. Numbers come from `results.json` (produced by `validation.py`) and `derived.json` (produced by `derived_checks.py`). Test set: 7,500 clients, threshold 0.5. Approval means predicted no default.**

E-23 theme: model data bias understood, development documentation and explainability proportionate to customer impact (principles 3.2 and 3.3, theme-level mapping, see README). Chart: `fairness.png`.

A note on scope: sex, age, education, and marital status are input features in this baseline, because they are in the public dataset. In a Canadian production model, using protected or proxy attributes as predictors requires explicit legal, privacy, and fairness review, and several of these fields would likely be excluded or constrained. Their presence here is deliberate for the exercise: it lets validation measure what the model does with them. Finding H-2 requires that review before any real use, and the fairness numbers below are the evidence for it.

## Fairness by sex

| Group | n | Actual default rate | Approval rate | True positive rate | False positive rate |
|---|---|---|---|---|---|
| Male | 2,983 | 0.2353 | 0.9108 | 0.2564 | 0.0377 |
| Female | 4,517 | 0.2119 | 0.9329 | 0.2299 | 0.0233 |

Approval rate gap 0.0221, min-to-max ratio 0.9763, equal opportunity gap (true positive rate difference) 0.0265. Male clients are approved less often and flagged more, consistent with their higher actual default rate in this 2005 population (0.2353 against 0.2119). The approval gap is small and follows observed outcomes. The false positive rate for men is 1.62 times the rate for women. A small gap can still be unacceptable. Because sex is itself a model input (standardized coefficient -0.0545), part of the gap is the model using sex directly, not only through behaviour. Whether that is acceptable is a policy and legal question.

## Fairness by age band

| Group | n | Actual default rate | Approval rate | True positive rate | False positive rate |
|---|---|---|---|---|---|
| Under 30 | 2,380 | 0.2265 | 0.9277 | 0.2263 | 0.0272 |
| 30 to 39 | 2,769 | 0.2012 | 0.9361 | 0.2190 | 0.0249 |
| 40 to 49 | 1,641 | 0.2340 | 0.9159 | 0.2578 | 0.0310 |
| 50 plus | 710 | 0.2521 | 0.8845 | 0.3184 | 0.0471 |

Approval rate gap 0.0516, min-to-max ratio 0.9449, equal opportunity gap 0.0994. Clients aged 50 plus are approved least (0.8845), caught most often when they do default (true positive rate 0.3184), and falsely flagged most often (false positive rate 0.0471, which is 1.89 times the 30 to 39 band at 0.0249). Their actual default rate is also highest at 0.2521, so part of the difference tracks outcomes. The false positive gap needs an answer: sound older clients bear more of the model's errors. The group is small, with about 25 false flags among 531 non-defaulters. The 95 percent interval is 0.0321 to 0.0686, against 0.0192 to 0.0322 for the 30 to 39 band. The difference is unlikely to be chance (z = 2.73). Age is a direct model input (coefficient 0.0709). Finding M-4.

## Fairness by education

| Group | n | Actual default rate | Approval rate | True positive rate | False positive rate |
|---|---|---|---|---|---|
| Graduate school | 2,654 | 0.1884 | 0.9420 | 0.2220 | 0.0200 |
| University | 3,494 | 0.2390 | 0.9113 | 0.2623 | 0.0342 |
| High school | 1,256 | 0.2532 | 0.9164 | 0.2201 | 0.0373 |
| Others, documented code 4 | 29 | 0.0690 | 1.0000 | 0.0000 | 0.0000 |

Approval rate gap 0.0887 and equal opportunity gap 0.2623 are dominated by the tiny "others" group, 29 test clients, where rates are unstable and should not be quoted as findings. Excluding that group, approval rates run from 0.9113 to 0.9420. The table covers 7,433 of the 7,500 test clients. The other 67 have undocumented education codes (0, 5, or 6). The model scores them, but this fairness check leaves them out, so nobody has measured how they are treated. That is one more reason education needs a documented treatment or removal. Small-group instability is itself a monitoring requirement: fairness reporting must show group sizes and suppress or pool groups too small to measure.

## Fairness by marital status

| Group | n | Actual default rate | Approval rate | True positive rate | False positive rate |
|---|---|---|---|---|---|
| Married | 3,437 | 0.2406 | 0.9110 | 0.2733 | 0.0307 |
| Single | 3,967 | 0.2052 | 0.9352 | 0.2101 | 0.0273 |
| Others, documented code 3 | 88 | 0.2045 | 0.9318 | 0.1667 | 0.0429 |

Approval rate gap 0.0242, equal opportunity gap 0.1066. The equal opportunity gap is driven by the "others" group, which has about 18 defaulters. Between married and single clients it is 0.0632. The table leaves out 8 test clients with the undocumented marriage code 0. Married clients are approved less and their defaults are caught more often, again tracking a higher actual default rate (0.2406 against 0.2052 for single). Marital status is a direct input (coefficient -0.0722) and is a protected ground in Canadian human rights law in several contexts. Its use needs the same review as sex and age, regardless of predictive value.

## Explainability: top drivers

Standardized logistic regression coefficients. A coefficient is the change in log-odds of default for a one standard deviation increase in that feature, holding others fixed. Odds ratio per standard deviation is shown for intuition.

| Rank | Feature | Coefficient | Odds ratio per SD | Reading |
|---|---|---|---|---|
| 1 | PAY_0, most recent repayment delay | 0.6493 | 1.9142 | Dominant driver. Recent delay nearly doubles default odds per standard deviation. Expected, credible. |
| 2 | BILL_AMT1, most recent bill amount | -0.3141 | 0.7305 | Higher recent bill, lower predicted default, holding payment behaviour fixed. Counterintuitive on its face, see below. |
| 3 | PAY_AMT2, payment two months ago | -0.2178 | 0.8043 | Paying more reduces risk. Credible. |
| 4 | PAY_AMT1, most recent payment | -0.1815 | 0.8341 | Same direction. Credible. |
| 5 | LIMIT_BAL, credit limit | -0.1235 | 0.8838 | Higher limit, lower risk. Partly a proxy for the issuer's own prior assessment. |
| 6 | BILL_AMT3 | 0.1059 | 1.1117 | Older bill amount raises risk, opposite sign to BILL_AMT1. |
| 7 | PAY_2, repayment delay two months ago | 0.1017 | 1.1070 | Delay history beyond the latest month still matters. Credible. |
| 8 | EDUCATION | -0.0978 | 0.9069 | Not credible as an explanation. See the first warning below. |

Three explainability warnings.

First, the education coefficient points the wrong way. In this dataset 1 is graduate school, 2 is university, 3 is high school, and 4 is others. A higher code means less schooling up to code 3. The negative coefficient says that less schooling lowers risk, holding other inputs fixed. Observed default rates show the opposite: 0.1884, 0.2390, and 0.2532 for codes 1 to 3. Codes 4, 5, 6, and 0 may be part of the cause, because the model treats them as steps on the same scale. This was not tested. The field should not be used as a number in any rebuild.

Second, the bill amount coefficients flip sign across months (BILL_AMT1 -0.3141, BILL_AMT3 0.1059) because six highly correlated bill fields are splitting one signal among themselves. Individual coefficients in a correlated block must not be read as standalone business explanations, and no customer-facing reason code should cite them.

Third, LIMIT_BAL partly encodes the original issuer's judgment about the client, so the model is in part learning to agree with a prior human decision, including any bias in it. That is a known credit-modelling trap and must be documented wherever the score is used.

Coefficient-based explanation is adequate for a logistic regression at this tier. SHAP or similar would add little here and could create false precision. A production model would also need reason codes, tested for accuracy and stability, before any adverse customer action.

## Limitations, stated plainly

1. The training population is Taiwan cardholders in 2005. Behaviour, products, regulation, and macro conditions do not transfer to a current Canadian portfolio. Fairness patterns measured here describe that population, not any real one.
2. There is no out-of-time test. All performance and fairness numbers come from a random split of one six-month window.
3. Protected and proxy attributes are model inputs. Measured gaps partly reflect direct use of those fields.
4. The target is one month of payment default, a narrow outcome. It is not loss, not 90 days past due, not bankruptcy. Optimizing for it may not optimize for what the business actually loses money on.
5. The model sees six months of behaviour and nothing else: no income, no employment, no bureau data, no macroeconomic variables. Its ceiling is set by that window.
6. Small groups produce unstable fairness rates. The education "others" group has 29 test clients. Rates for such groups are reported for completeness and must not drive decisions.
7. Coefficients in correlated feature blocks (bills, payments, delays across months) are not individually interpretable as causal effects.
8. Calibration is off by 0.0509 on average, with gaps of up to 0.0796 in single deciles. Scores rank clients; they do not state trustworthy probabilities.
9. Nothing in this exercise tests operational reality: data feed failures, missing fields at scoring time, override behaviour by staff, customer complaints, or model decay over time. Document 05 designs the monitoring that would catch some of that, but a design is not evidence.
