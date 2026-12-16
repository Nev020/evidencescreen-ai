# External retrospective validation

## Design
SYNERGY+ v4.0 filtered records from five biomedical reviews (2,979 records summed across reviews, not necessarily unique). Two tasks were evaluated separately: title/abstract screening (three reviews, 1,709 records, 145 positives) and final inclusion (five reviews, 85 positives). Four methods, 20 seeds (0–19), batches of 10, 640 replay runs. TF-IDF unigrams/bigrams were fitted to the candidate pool; balanced logistic regression and multinomial naive Bayes were retrained on revealed labels after both classes were observed. Baselines were random order and cosine similarity to metadata eligibility criteria. No prospective stopping rule was evaluated.

## Results
Unweighted review means, percentages:

| Task | Method | Savings at 100% recall | Savings at 95% recall | Recall at 20% screened |
|---|---|---:|---:|---:|
| Abstract | Logistic regression | 44.91 | 57.57 | 69.49 |
| Abstract | Naive Bayes | 3.90 | 8.01 | 24.13 |
| Abstract | Protocol similarity | 8.89 | 22.69 | 37.28 |
| Abstract | Random | 2.06 | 5.81 | 19.11 |
| Final | Logistic regression | 44.35 | 49.61 | 63.93 |
| Final | Naive Bayes | 4.08 | 7.12 | 18.08 |
| Final | Protocol similarity | 29.55 | 30.01 | 48.33 |
| Final | Random | 6.56 | 8.44 | 20.03 |

| Review | Abstract savings at 100% | Final savings at 100% |
|---|---:|---:|
| Appenzeller-Herzog 2019 | 58.26% | 66.54% |
| Aouad 2024 | unavailable | 32.74% |
| Bakker-Jacobs 2022 | 36.17% | 50.92% |
| Bech 2019 | unavailable | 9.65% |
| Boersma-van Dam 2024 (test split) | 40.29% | 61.90% |

Logistic regression led seven of eight task/review comparisons at full recall; protocol similarity slightly led on Bech. Test-split results are within-review adaptive simulations, not zero-shot external prediction.

## Limitations
Small convenience sample, filtered corpus, no prospective stopping rule, no independent reviewer agreement assessment. Seeds are repeated simulations rather than independent reviews. Final inclusion and abstract eligibility are different endpoints. Eligibility criteria were checked for presence, not independently audited for fidelity. Chou 2003 was absent from the downloaded metadata; reason unconfirmed. Full recall is known retrospectively only. No plaintext abstracts are redistributed.

## Reproduction
Obtain SYNERGY+ v4.0 locally using the synergy package. Download Appenzeller-Herzog_2019 into data and Aouad_2024, Bakker-Jacobs_2022, Bech_2019, Boersma-van_Dam_2024 into data_multi. Keep reconstructed abstracts outside version control. Run the validation script from the directory containing these folders with the repository engine and benchmark modules on PYTHONPATH. Original environment: Python 3.12.10, scikit-learn 1.10.0. Dataset attribution and license terms should be checked against the original metadata before formal publication.
