# 02. Data Quality and Leakage Checks

**Simulated validation exercise. All numbers from `results.json`, produced by `validation.py`.**

E-23 theme: model data, accurate and fit for use, representative, traceable, with biases understood (principle 3.2, theme-level mapping, see README).

## Dataset

UCI Default of Credit Card Clients (Yeh and Lien, 2009). 30,000 rows, 25 columns including ID and target. Credit card clients in Taiwan, April to September 2005. Target: default payment in the following month. Default rate 0.2212 (6,636 defaulters, 23,364 non-defaulters). Features: credit limit, sex, education, marital status, age, six monthly repayment status fields (PAY_0, PAY_2 to PAY_6), six bill amounts, six payment amounts.

Split for validation: 22,500 train and 7,500 test, stratified random split, seed 42, default rate 0.2212 in both. A random split tests interpolation inside one population at one time. It does not test performance on a later period or a different portfolio, and no out-of-time sample exists in this dataset. That gap is recorded in Finding H-1.

## Data quality checks

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | Row and column count as documented | Pass | 30,000 rows, 25 columns, matching the published dataset description. |
| 2 | Missing values | Pass | 0 missing cells in the full file. Note: completeness here reflects a curated research file, not a production extract. A real feed would need missingness monitoring, see document 05. |
| 3 | Duplicate client IDs | Pass | 0 duplicate IDs. |
| 4 | Duplicate records excluding ID | Fail, minor | 35 rows are exact duplicates of another row on all fields except ID. Either genuine coincidence on coarse fields or duplicated clients under different IDs. Cannot be distinguished from the file alone. |
| 5 | Target balance | Pass with note | Default rate 0.2212. Workable for training, imbalanced enough that accuracy is a misleading headline, see document 03. |
| 6 | Education codes within documented range (1 to 4) | Fail | Codes 0, 5, and 6 appear but are not in the data dictionary: code 5 in 280 records, code 6 in 51, code 0 in 14. Total 345 records, 1.15 percent of the file, carry an undocumented education value. That is above the proposed 1 percent breach limit in document 05. |
| 7 | Marriage codes within documented range (1 to 3) | Fail | Code 0 appears in 54 records and is not documented. |
| 8 | Repayment status codes plausible | Pass with note | Observed codes run from -2 to 8 across the six PAY fields. The dictionary documents -1 as pay duly and 1 to 9 as months of delay. Codes -2 and 0 are common in this dataset and are generally read as no consumption and revolving credit, but the dictionary supplied with the file does not define them cleanly. Treated as ordinal delay in the model, which is an assumption, recorded here. |
| 9 | Credit limit range | Pass | LIMIT_BAL from 10,000 to 1,000,000 (New Taiwan dollars in the source). No zero or negative limits. |
| 10 | Age range | Pass | Age 21 to 79. No impossible ages. |
| 11 | Bill amounts non-negative | Fail, explainable | 1,930 records (6.43 percent) have at least one negative bill amount. Negative bills usually mean overpayment or a credit balance, which is legitimate in card data, but the file does not document it, and the model treats the values as ordinary numbers. Needs a documented business rule before real use. |
| 12 | Representativeness for intended use | Fail, major | Taiwan, 2005, one issuer's cardholders, pre-financial-crisis credit behaviour, no Canadian data, no current data. Fit for a methods demonstration. Not fit to score any real portfolio. This is Finding H-1. |
| 13 | Lineage and provenance | Fail for production, pass for exercise | Source is a public research file with a citation, which is traceable for a proof of concept. There is no source-system lineage, extraction logic, or data contract, because there is no real source system. |

## Leakage checks

Leakage means information in the features that would not be available at decision time, or that encodes the target, inflating test performance.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | ID used as a feature | Pass | ID excluded from the 23 model features. |
| 2 | Any single feature nearly determines the target | Pass | Strongest single-feature AUC is PAY_0 at 0.6897, well short of leakage territory. A leaked field typically scores above 0.95. |
| 3 | Feature correlation with target | Pass | Largest absolute correlation is PAY_0 at 0.3248. Most recent repayment delay being the strongest signal is expected credit behaviour, not leakage, provided PAY_0 is known before the prediction month. In this dataset PAY_0 is September 2005 status and the target is October 2005 default, so timing is clean. |
| 4 | Train and test contamination | Fail, minor | 21 test rows are exact feature duplicates of a training row, consistent with the 35 duplicate records found above. Effect on measured performance is negligible at this scale, but in production this check failing means the split logic or the client key is wrong. |
| 5 | Target-derived fields | Pass | No feature is computed from the target. Bill and payment amounts precede the target month. |
| 6 | Preprocessing leakage | Pass | Scaling is inside the scikit-learn pipeline, fit on training data only, applied to test. |

## Validator conclusion on data

The file is usable for research and not ready for production. Nothing found suggests target leakage. The material issues are representativeness (check 12), undocumented codes (checks 6 and 7), and unexplained negative bills (check 11). On a real assignment, checks 6, 7, and 11 go back to the data owner for documented rules, and check 12 stops the project until representative data exists. Findings H-1, M-3, and L-1 in document 06 carry these forward.
