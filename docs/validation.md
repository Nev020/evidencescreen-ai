# Real-world validation plan (not yet performed)

1. Obtain permission to use original screening exports, or use a publicly licensed labelled systematic review dataset. Preserve provenance, license, review question and screening stage. Do not equate final full-text inclusion with title/abstract eligibility without explicitly defining that endpoint.
2. Reconcile IDs and labels, inspect duplicates and conflicting decisions, report missing abstracts, class prevalence and unmatched labels. Never assign unknown labels to excluded.
3. Freeze eligibility concepts before evaluating. Run random, fixed protocol similarity, logistic regression and naive Bayes on the same corpus with ten seeds and batch sizes 5, 10 and 20. Retain all run-level results. Repeat on a second review to assess generalization.
4. Report recall versus workload, records to 95% and 100% known-positive recall, recall at fixed workload and mean/SD across seeds. Inspect false negatives and difficult abstracts. Seed variability is not population uncertainty.
5. Discuss transductive vocabulary fitting, label quality, prevalence, query baseline strength and retrospective stopping limitations. Do not claim clinical benefit or safe automatic exclusion. A prospective reviewer study would be needed to measure actual time savings.
