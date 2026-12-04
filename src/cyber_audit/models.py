import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import (average_precision_score, roc_auc_score,
                             precision_recall_curve, auc, confusion_matrix)


def signed_log(x):
    return np.sign(x) * np.log1p(np.abs(x))


def make_model(kind, parameter, seed, threads=4, trees=200):
    if kind == "lr":
        return Pipeline([
            ("log", FunctionTransformer(signed_log)),
            ("scale", StandardScaler()),
            ("model", LogisticRegression(C=float(parameter), solver="lbfgs",
                                         max_iter=1500, tol=1e-5, random_state=seed)),
        ])
    if kind == "rf":
        return RandomForestClassifier(n_estimators=trees, min_samples_leaf=5,
                                      max_depth=int(parameter), n_jobs=threads, random_state=seed)
    if kind == "if":
        return Pipeline([
            ("log", FunctionTransformer(signed_log)),
            ("model", IsolationForest(n_estimators=trees, max_samples=256,
                                      contamination="auto", n_jobs=threads, random_state=seed)),
        ])
    raise ValueError(kind)


def scores(model, kind, x):
    return -model.score_samples(x) if kind == "if" else model.predict_proba(x)[:, 1]


def threshold(scores_benign, quantile=0.99):
    if len(scores_benign) == 0 or not np.isfinite(scores_benign).all():
        raise ValueError("Calibration requires nonempty finite benign scores")
    return float(np.quantile(scores_benign, quantile, method="higher"))


def metrics(y, score, cutoff):
    if not np.isfinite(score).all():
        raise ValueError("Nonfinite scores")
    y = np.asarray(y)
    pred = score > cutoff
    tn, fp, fn, tp = map(int, confusion_matrix(y, pred, labels=[0, 1]).ravel())
    ratio = lambda a, b: float(a / b) if b else None
    both = bool(np.any(y == 0) and np.any(y == 1))
    if both:
        precision, recall, _ = precision_recall_curve(y, score)
        ap, roc, pr_auc = float(average_precision_score(y, score)), float(roc_auc_score(y, score)), float(auc(recall, precision))
    else:
        ap = roc = pr_auc = None
    return dict(n=len(y), benign=tn + fp, attack=tp + fn, tn=tn, fp=fp, fn=fn, tp=tp,
                ap=ap, roc_auc=roc, pr_auc=pr_auc, recall=ratio(tp, tp + fn),
                precision=ratio(tp, tp + fp), f1=ratio(2 * tp, 2 * tp + fp + fn),
                fpr=ratio(fp, fp + tn), fp_per_10000=ratio(10000 * fp, fp + tn),
                attack_prevalence=float(np.mean(y)), threshold=cutoff,
                undefined_reason=None if both else "single_class_test")
