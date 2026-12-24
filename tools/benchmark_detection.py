"""Compare binary current-state detectors on explicitly grouped CSV splits.

Input columns: run_id, host_id, timestamp, split, label, psi_some_pct.
Labels must be independently established. This is detection, not forecasting.
Validation chooses nothing. Test rows are never scored by this entry point.
"""
import argparse
import csv
import json
import math
import pickle
import time


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    groups = {}
    output = {"train": [], "validation": []}
    last = {}
    for r in rows:
        split = r["split"]
        if split not in ("train", "validation", "test"):
            raise ValueError("Unknown split")
        run, host = r["run_id"], r["host_id"]
        if not run or not host:
            raise ValueError("Missing group identity")
        if run in groups and groups[run] != (host, split):
            raise ValueError("Run crosses hosts or splits")
        groups[run] = host, split
        timestamp = float(r["timestamp"])
        if not math.isfinite(timestamp) or timestamp <= last.get(run, -math.inf):
            raise ValueError("Timestamps must increase within a run")
        last[run] = timestamp
        x = float(r["psi_some_pct"])
        label = int(r["label"])
        if not math.isfinite(x) or not 0 <= x <= 100 or label not in (0, 1):
            raise ValueError("Invalid PSI or label")
        if split in output:
            output[split].append((x, label))
    for split, values in output.items():
        if {y for _, y in values} != {0, 1}:
            raise ValueError(f"{split} needs both classes")
    return output


def metrics(labels, scores, threshold):
    tp = sum(y == 1 and s >= threshold for y, s in zip(labels, scores))
    tn = sum(y == 0 and s < threshold for y, s in zip(labels, scores))
    fp = sum(y == 0 and s >= threshold for y, s in zip(labels, scores))
    fn = sum(y == 1 and s < threshold for y, s in zip(labels, scores))
    def div(a, b):
        return a / b if b else 0.0
    f1p = div(2 * tp, 2 * tp + fp + fn)
    f1n = div(2 * tn, 2 * tn + fp + fn)
    return {"confusion_matrix": [[tn, fp], [fn, tp]],
            "macro_f1": (f1p + f1n) / 2,
            "positive_precision": div(tp, tp + fp),
            "positive_recall": div(tp, tp + fn)}


def fit_threshold(xs, ys):
    # Sweep distinct scores in descending order in O(n log n).
    pairs = sorted(zip(xs, ys), reverse=True)
    positives = sum(ys)
    negatives = len(ys) - positives
    tp = fp = 0
    best_score, best_threshold = -1, None
    i = 0
    while i < len(pairs):
        threshold = pairs[i][0]
        while i < len(pairs) and pairs[i][0] == threshold:
            tp += pairs[i][1]
            fp += 1 - pairs[i][1]
            i += 1
        fn, tn = positives - tp, negatives - fp
        positive_f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0
        negative_f1 = 2 * tn / (2 * tn + fp + fn) if 2 * tn + fp + fn else 0
        score = (positive_f1 + negative_f1) / 2
        if score > best_score:
            best_score, best_threshold = score, threshold
    return best_threshold


def benchmark(path):
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import average_precision_score
    data = load_rows(path)
    train, val = data["train"], data["validation"]
    xs, ys = zip(*train)
    vx, vy = zip(*val)
    # Fit threshold on training only, maximizing macro F1.
    threshold = fit_threshold(xs, ys)
    model = LogisticRegression(random_state=0).fit([[x] for x in xs], ys)
    start = time.perf_counter()
    probs = model.predict_proba([[x] for x in vx])[:, 1].tolist()
    elapsed = time.perf_counter() - start
    baseline = metrics(vy, vx, threshold)
    baseline["pr_auc_average_precision"] = float(average_precision_score(vy, vx))
    candidate = metrics(vy, probs, 0.5)
    candidate["pr_auc_average_precision"] = float(average_precision_score(vy, probs))
    return {"task": "binary current-state detection", "split": "run-grouped validation",
            "train_rows": len(train), "validation_rows": len(val),
            "threshold": threshold, "baseline": baseline, "logistic": candidate,
            "logistic_batch_seconds": elapsed,
            "logistic_pickle_bytes": len(pickle.dumps(model)),
            "limitations": ["No test scoring", "No lead-time or causal benefit claim",
                            "False alerts/hour needs event duration and alert rules",
                            "CPU/RAM overhead requires separate measurement"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    print(json.dumps(benchmark(p.parse_args().csv), indent=2))
