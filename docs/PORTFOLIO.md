# Release candidate: portfolio and pilot

## Technical report
Streamlit provides the interface; references.py normalizes RIS, BibTeX, CSV and MEDLINE records; discovery.py queries PubMed; engine.py uses TF-IDF and logistic regression or multinomial naive Bayes to prioritize abstracts; benchmark.py replays screening; workspace.py serializes projects. Human decisions remain authoritative. Project JSON is manually downloaded and restored, not cloud autosave. No authentication, full-text review or calibrated eligibility probabilities.

Existing synthetic benchmark (240 records, 24 positives, five seeds, batch 10): mean records to recover all positives: logistic 35.6, naive Bayes 37.6, protocol similarity 24, random 233.6. Potential savings relative to exhaustive screening: 85.2%, 84.3%, 90%, 2.7%, respectively. Synthetic data favor lexical matching; the simple baseline wins. These are retrospective endpoints, not prospective stopping rules or real-world results.

## Scientific validation protocol
Obtain permission to use an original search export and complete independently adjudicated title/abstract decisions. Freeze protocol and dataset, reconcile IDs, report missing labels and duplicates; do not label unknown records as excluded. Compare random, protocol similarity and both ML models with identical seeds and batch sizes. Report recall at fixed workload, workload at 95% recall, uncertainty across runs, and missed relevant studies. Repeat on independent reviews. No real-world results yet.

## 90-second demo storyboard (record after browser testing)
0–12s: Explain manual screening bottleneck and human oversight. 12–27s: Import RIS and CSV, show provenance and duplicate candidates. 27–40s: Set eligibility criteria and query. 40–60s: Screen abstracts, defer, undo, reveal ranking if desired. 60–75s: Run synthetic benchmark and explain baseline wins. 75–90s: Export decisions and project; invite pilot feedback. Label synthetic data visibly.

## Researcher pilot
Invite 3–5 researchers to use nonconfidential references. Ask them to import, resolve duplicates, screen ten records and export decisions. Record task completion, time, errors, perceived usefulness (1–5), trust concerns and requested improvements. Obtain consent before recording or quoting; anonymize results. No feedback collected yet.

## Deployment
After pushing the complete source, open https://share.streamlit.io and select Nev020/evidencescreen-ai, main, app.py. Use Python 3.11 or 3.12. Verify public URL and test imports, search, decisions, exports and session isolation. Do not upload confidential data. No live deployment verified yet.
