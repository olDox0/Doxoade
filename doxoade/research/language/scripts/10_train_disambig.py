# -*- coding: utf-8 -*-
# research/language/scripts/10_train_disambig.py
"""
Benchmark com features gerais (reduzem esparsidade):
  - one-hot de word/prev/next (top N)
  - booleanas: prev_is_to, prev_is_article, prev_is_prep,
               w_ends_ing, w_ends_ed, w_ends_s, next_empty
Amostra 5k (LR, DT, RF cabem na RAM).
"""
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "data" / "tatoeba_en_pt" / "disambig_pairs.jsonl"
OUT = ROOT / "build" / "disambig_benchmark.json"
LR_MODEL_PATH = ROOT / "build" / "disambig_lr_model.json"

sys.path.insert(0, str(ROOT / "scripts"))
from importlib import import_module
repo = import_module("06_language_repository")

import numpy as np
sys.path.insert(0, str(ROOT.parents[1]))
from doxoade.research.machine_learning.ml_core.from_scratch.logistic_regression import LogisticRegression
from doxoade.research.machine_learning.ml_core.from_scratch.decision_tree import DecisionTreeClassifier
from doxoade.research.machine_learning.ml_core.from_scratch.random_forest import RandomForestClassifier

ARTICLES = {"the", "a", "an"}
PREPS = {"in", "on", "at", "of", "for", "with", "by", "from", "to"}


def safe_print(msg: str) -> None:
    enc = sys.stdout.encoding or "utf-8"
    try:
        print(msg.encode(enc, errors="replace").decode(enc, errors="replace"))
    except Exception:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


def progress(done, total, elapsed, label=""):
    pct = done / max(total, 1) * 100
    width = 30
    filled = int(width * done / max(total, 1))
    bar = "█" * filled + "░" * (width - filled)
    rate = done / elapsed if elapsed > 0 else 0
    eta = (total - done) / rate if rate > 0 else 0
    safe_print(f"[{label} {bar}] {pct:5.1f}% ({done}/{total}) {rate:.0f}/s ETA {eta:.0f}s")


def run_baseline(pairs):
    t0 = time.time()
    correct = 0
    total = len(pairs)
    for i, p in enumerate(pairs):
        tr = repo.translate(p["word"], "en", "pt")
        if tr and tr[0]["text"].lower() == p["translation"]:
            correct += 1
        if (i + 1) % 5000 == 0 or i + 1 == total:
            progress(i + 1, total, time.time() - t0, "baseline")
    safe_print("")
    return correct / max(total, 1)


def build_lr_sample(pairs, sample_size=5000, seed=42):
    random.seed(seed)
    ambig = []
    word_first = {}
    for p in pairs:
        w = p["word"]
        if w not in word_first:
            tr = repo.translate(w, "en", "pt")
            if tr and len({t["text"].lower() for t in tr}) > 1:
                word_first[w] = tr[0]["text"].lower()
            else:
                word_first[w] = None
        if word_first[w] is not None:
            ambig.append(p)
    random.shuffle(ambig)
    pos, neg = [], []
    for p in ambig:
        label = 0 if p["translation"] == word_first[p["word"]] else 1
        (pos if label == 1 else neg).append((p, label))
        if len(pos) >= sample_size // 2 and len(neg) >= sample_size // 2:
            break
    sample = pos[:sample_size // 2] + neg[:sample_size // 2]
    random.shuffle(sample)
    return sample, word_first


def build_features(sample, top_word=1000, top_prev=200, top_next=200):
    """Constrói matriz de features gerais."""
    w_counter = Counter(p["word"] for p, _ in sample)
    p_counter = Counter(p["prev"] for p, _ in sample)
    n_counter = Counter(p["next"] for p, _ in sample)
    words = [w for w, _ in w_counter.most_common(top_word)]
    prevs = [x for x, _ in p_counter.most_common(top_prev)]
    nexts = [x for x, _ in n_counter.most_common(top_next)]
    w_idx = {w: i for i, w in enumerate(words)}
    p_idx = {x: i for i, x in enumerate(prevs)}
    n_idx = {x: i for i, x in enumerate(nexts)}
    n_feat = len(words) + len(prevs) + len(nexts) + 7
    X = np.zeros((len(sample), n_feat))
    for i, (p, _) in enumerate(sample):
        w = p["word"]
        if w in w_idx:
            X[i, w_idx[w]] = 1.0
        if p["prev"] in p_idx:
            X[i, len(words) + p_idx[p["prev"]]] = 1.0
        if p["next"] in n_idx:
            X[i, len(words) + len(prevs) + n_idx[p["next"]]] = 1.0
        base = len(words) + len(prevs) + len(nexts)
        X[i, base + 0] = 1.0 if p["prev"] == "to" else 0.0
        X[i, base + 1] = 1.0 if p["prev"] in ARTICLES else 0.0
        X[i, base + 2] = 1.0 if p["prev"] in PREPS else 0.0
        X[i, base + 3] = 1.0 if w.endswith("ing") else 0.0
        X[i, base + 4] = 1.0 if w.endswith("ed") else 0.0
        X[i, base + 5] = 1.0 if w.endswith("s") else 0.0
        X[i, base + 6] = 1.0 if p["next"] == "" else 0.0
    return X, n_feat, words, prevs, nexts


def run_lr(pairs, sample_size=5000, seed=42):
    sample, word_first = build_lr_sample(pairs, sample_size, seed)
    safe_print(f"[INFO] LR amostra: {len(sample)}")
    X, n_feat, words, prevs, nexts = build_features(sample)
    y = np.array([label for _, label in sample])
    split = int(len(sample) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    try:
        lr = LogisticRegression(learning_rate=0.1, n_iterations=500)
        lr.fit(X_train, y_train)
        train_acc = float(np.mean(lr.predict(X_train) == y_train))
        test_acc = float(np.mean(lr.predict(X_test) == y_test))
        model_data = {
            "weights": lr.weights.tolist(),
            "bias": float(lr.bias),
            "word_vocab": {w: i for i, w in enumerate(words)},
            "prev_vocab": {x: i for i, x in enumerate(prevs)},
            "next_vocab": {x: i for i, x in enumerate(nexts)},
            "n_features": n_feat,
            "word_first": word_first,
        }
        LR_MODEL_PATH.write_text(json.dumps(model_data, ensure_ascii=False), encoding="utf-8")
        return {"train": train_acc, "test": test_acc}
    except Exception as e:
        safe_print(f"[WARN] LR falhou: {e}")
        return None


def run_tree_models(pairs, sample_size=5000, seed=42):
    sample, _ = build_lr_sample(pairs, sample_size, seed)
    safe_print(f"[INFO] Tree amostra: {len(sample)}")
    X, n_feat, _, _, _ = build_features(sample)
    trans_idx = {}
    y = []
    for p, _ in sample:
        if p["translation"] not in trans_idx:
            trans_idx[p["translation"]] = len(trans_idx)
        y.append(trans_idx[p["translation"]])
    y = np.array(y)
    split = int(len(sample) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]
    out = {}
    for name, cls, kwargs in [
        ("decision_tree", DecisionTreeClassifier, {"max_depth": 10}),
        ("random_forest", RandomForestClassifier, {"n_estimators": 20, "max_depth": 10}),
    ]:
        try:
            model = cls(random_state=seed, **kwargs)
            model.fit(X_train, y_train)
            acc = float(np.mean(model.predict(X_test) == y_test))
            out[name] = acc
        except Exception as e:
            safe_print(f"[WARN] {name} falhou: {e}")
            out[name] = None
    return out


def main() -> int:
    if not PAIRS.exists():
        safe_print(f"[ER] pairs ausente: {PAIRS}")
        return 1
    t0 = time.time()
    safe_print(f"[INFO] Carregando {PAIRS} ...")
    pairs = [json.loads(l) for l in PAIRS.read_text(encoding="utf-8").splitlines() if l.strip()]
    safe_print(f"[INFO] {len(pairs)} pares em {time.time()-t0:.1f}s")
    base_acc = run_baseline(pairs)
    lr_result = run_lr(pairs)
    tree_result = run_tree_models(pairs)
    lr_train = lr_result["train"] if lr_result else None
    lr_test = lr_result["test"] if lr_result else None
    result = {
        "pairs_total": len(pairs),
        "baseline_accuracy": round(base_acc, 4),
        "logistic_regression_train_accuracy": round(lr_train, 4) if lr_train is not None else None,
        "logistic_regression_test_accuracy": round(lr_test, 4) if lr_test is not None else None,
        "decision_tree_test_accuracy": round(tree_result["decision_tree"], 4) if tree_result["decision_tree"] is not None else None,
        "random_forest_test_accuracy": round(tree_result["random_forest"], 4) if tree_result["random_forest"] is not None else None,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    safe_print(f"[RESULT] baseline={base_acc:.4f} | "
               f"LR-train={lr_train} | LR-test={lr_test} | "
               f"DT={result['decision_tree_test_accuracy']} | "
               f"RF={result['random_forest_test_accuracy']}")
    safe_print(f"[OK] {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
