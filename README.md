# EvidenceScreen AI
Human-in-the-loop machine learning for systematic-review screening. A research prototype inspired by manual evidence synthesis in hand surgery.

## External validation — SYNERGY+

**[Launch live demo](https://evidencescreen-ai.streamlit.app/)** · [Research report](docs/EXTERNAL_VALIDATION.md) · [Run-level results](results/external/all_runs.csv) · [Summary](results/external/summary.csv)

640 retrospective runs across five reviews (2,979 records summed across reviews), four ranking methods and 20 seeds per task/review/method. Logistic regression achieved mean potential workload savings of **44.9% at 100% recall** across three abstract-screening reviews and 44.35% across five final-inclusion reviews. These are unweighted review means, not prospective stopping guarantees.

![External validation comparison](figures/external_validation.svg)

Reproduce using `validate_multi.py` from the local data workspace; keep restricted abstracts out of GitHub. See the report for limitations.


## Research question
Can active learning prioritize abstracts and reduce the screening workload needed to recover known relevant studies, compared with random ordering?

## Run on macOS
Install Python 3.11 or 3.12 from python.org if needed. Open Terminal in this folder:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open http://localhost:8501. The synthetic demo works without an API key. To try manual screening, upload a CSV with blank labels.

## Data and workflow
Import CSV (`id,title,abstract,included`) or PubMed MEDLINE text (Save > PubMed). Optional labels CSV uses exact `id` or `title` and `included` (1/0). Blank means unknown, not excluded. Duplicate IDs or normalized titles without IDs are removed; check duplicates and label matches manually. Eligibility text provides initial keyword similarity, not a validated eligibility classifier. Human labels update TF-IDF logistic regression or multinomial naive Bayes ranking. Positive term contributions explain the ranking, not clinical reasoning. Export decisions and a session-local SQLite audit log before closing the app.

## Evaluation
Replay starts with a seeded random ordering, learns only from revealed labels in batches, and compares random ordering, logistic regression and naive Bayes across seeds. TF-IDF is fitted on the entire unlabeled corpus (transductive setting). Report recall curves, workload to recover all known positives, savings relative to screening every record, recall at 20% workload, and mean average precision on remaining pools (not a held-out test metric). Mean and SD across seeds are descriptive, not confidence intervals. The workload endpoint is retrospective and cannot be used as a prospective stopping rule. No automatic exclusions.

## Real review validation
The motivating HAND review is not bundled. Obtain the original deduplicated search export and verified record-level screening decisions; final included studies alone do not establish abstract-level exclusion labels. Reconcile full-text and abstract decisions, report missing matches, run the benchmark and repeat on an independent review. Do not present synthetic results as real-world performance. The app does not perform full-text screening or produce a complete PRISMA diagram.

## Deployment
Push this folder to a GitHub repository, then use Streamlit Community Cloud with `app.py` as entrypoint. GitHub Pages alone cannot execute Python. Do not upload confidential reviewer data to public repositories or public deployments. No authentication or durable multi-user storage is implemented.

## Tests
`python -m pytest -q`

## Version 2: reproducible benchmark

| Method | Mean records to recover all 24 positives | Potential savings vs exhaustive screening |
|---|---:|---:|
| Random | 233.6 | 2.67% |
| Protocol similarity (fixed TF-IDF query) | 24.0 | 90.00% |
| Logistic regression | 35.6 | 85.17% |
| Naive Bayes | 37.6 | 84.33% |

Five seeds, batch size 10, 240 synthetic records. The simple query baseline wins: synthetic positives contain explicit protocol terms. This is a useful warning against claiming active learning superiority from an easy synthetic dataset. Results are in `results/synthetic/`.

```bash
python benchmark.py --protocol 'proximal row carpectomy soft tissue interposition clinical outcomes' --out results/synthetic
```
For a real labelled CSV, add `--csv path/to/records.csv` and choose a new output directory. Fix the protocol before examining results. The benchmark compares random initialization for learning methods with a query-based ranking available from the start; the interactive workspace also uses query similarity before both classes are available. These are distinct policies.

The sidebar now offers an unlabeled synthetic practice mode. Decision rationales and timestamps are exported in the session audit CSV. Additional metrics include workload to 95% recall and recall at 10%, 20%, and 50% workload. See `docs/validation.md` for the proposed real-data study. AI-assisted development should be disclosed where applicable; verify and understand the implementation before representing it as your own work.

## Version 3.0 — Interface refresh

A macOS-inspired light interface with system typography, neutral surfaces, blue actions, rounded metric cards and responsive spacing. The v2 screening and evaluation engine is unchanged. The stylesheet is in `ui.css`; Streamlit theme settings are in `.streamlit/config.toml`. Browser appearance may vary by Streamlit version and user theme preferences.

## Version 5: multi-database library
Use the Library tab to import multiple RIS, BibTeX, CSV or MEDLINE exports. Assign each file its database name and map CSV columns. Building a library replaces the current review; export decisions first. DOI, PMID and normalized titles identify duplicates; similar titles are retained for manual inspection. Source provenance and identification counts are exportable. RIS export is a basic reference exchange format, not a lossless round trip. Direct discovery remains PubMed only. Imported database exports and live browser behavior require further validation. The duplicate search is quadratic and intended for modest review libraries.

## Interface design
See [design system](docs/DESIGN.md) for Apple HIG-inspired web styling and outstanding usability work.
