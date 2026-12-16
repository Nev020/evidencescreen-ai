import sys
from pathlib import Path
import pandas as pd
import time

sys.path.insert(
    0, str(Path(__file__).resolve().parent)
)

from engine import clean
from benchmark import evaluate

all_results = []

for folder in [Path("data"), Path("data_multi")]:

    metadata = pd.read_csv(
        folder / "metadata/review_metadata.csv"
    )

    for _, review in metadata.iterrows():

        name = review["key"]
        path = folder / f"{name}.csv"

        if not path.exists():
            continue

        raw = pd.read_csv(path)
        protocol = review["eligibility_criteria"]

        if pd.isna(protocol) or not str(protocol).strip():
            print("Skipping missing criteria:", name)
            continue

        experiments = [
            ("final_inclusion", "label_included")
        ]

        if str(review["has_ti_ab_labels"]) in (
            "1", "1.0", "True"
        ):
            experiments.append(
                ("abstract_screening",
                 "label_abstract_included")
            )

        for experiment, label in experiments:

            df = raw.copy()

            if (
                not df[label].isin([0, 1]).all()
                or df[label].nunique() != 2
            ):
                print("Skipping invalid labels:", name, label)
                continue

            df["id"] = df["openalex_id"].fillna("")

            missing = df["id"].astype(str).str.strip().eq("")
            df.loc[missing, "id"] = [
                f"local-{i}" for i in df.index[missing]
            ]

            df["included"] = df[label]
            df = clean(df)

            if len(df) != len(raw):
                print("Skipping preprocessing mismatch:", name)
                continue

            print("\n" + "=" * 50, flush=True)
            print("Dataset:", name, flush=True)
            print("Experiment:", experiment, flush=True)
            print("Records:", len(df), flush=True)
            print("Relevant:", int(df.included.sum()), flush=True)

            start = time.time()

            results, curves = evaluate(
                df,
                str(protocol),
                seeds=20,
                batch=10
            )

            results["dataset"] = name
            results["experiment"] = experiment
            results["split"] = review["split"]
            results["n_records"] = len(df)
            results["n_relevant"] = int(df.included.sum())

            results["savings_95"] = (
                1 - results["screened_95"] / len(df)
            )

            out = Path("results_multi") / experiment / name
            out.mkdir(parents=True, exist_ok=True)

            results.to_csv(out / "runs.csv", index=False)
            curves.to_csv(
                out / "curves.csv", index_label="screened"
            )

            all_results.append(results)

            print(results.groupby("model")[
                ["savings", "savings_95", "recall_20"]
            ].mean().round(4))

            print(
                "Completed in",
                round(time.time() - start, 1),
                "seconds",
                flush=True
            )

            pd.concat(all_results, ignore_index=True).to_csv(
                "results_multi/all_runs.csv", index=False
            )

if all_results:
    combined = pd.concat(all_results, ignore_index=True)

    summary = combined.groupby(
        ["experiment", "dataset", "model"]
    )[["savings", "savings_95", "recall_20",
       "recall_50"]].agg(["mean", "std"])

    summary.to_csv("results_multi/summary.csv")

    print("\nALL BENCHMARKS COMPLETE")
    print(summary.round(4).to_string())
else:
    print("No eligible experiments completed.")
