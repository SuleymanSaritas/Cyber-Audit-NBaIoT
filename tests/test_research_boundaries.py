import numpy as np
import pytest
from cyber_audit.models import signed_log, threshold, metrics, make_model, scores
from cyber_audit.prepare import vector_hashes
from cyber_audit.experiment import Dataset


def test_signed_log_keeps_negative_covariance_and_zero():
    np.testing.assert_allclose(signed_log(np.array([-3., 0., 3.])), [-np.log(4), 0, np.log(4)])


def test_conservative_ties_strict_greater():
    s = np.array([0.] * 99 + [1.])
    t = threshold(s)
    assert t == 1 and np.sum(s > t) == 0
    with pytest.raises(ValueError):
        threshold(np.array([]))


def test_metric_reconstruction_and_absent_class():
    m = metrics(np.array([0, 0, 1, 1]), np.array([0., 0.7, 0.6, 0.9]), 0.65)
    assert (m["tn"], m["fp"], m["fn"], m["tp"]) == (1, 1, 1, 1)
    assert m["fpr"] == m["recall"] == 0.5
    assert metrics([0, 0], np.array([0., 1.]), 0.5)["ap"] is None


def test_hash_normalisation_and_real_difference():
    a = np.array([[0., -1.], [-0., -1.], [0., -2.]])
    h = vector_hashes(a)
    assert h[0] == h[1] and h[0] != h[2]
    with pytest.raises(ValueError):
        vector_hashes(np.array([[np.nan]]))


def test_train_only_scaling_and_serialisation(tmp_path):
    import joblib
    rng = np.random.default_rng(7)
    x = rng.normal(size=(100, 3))
    y = (x[:, 0] > 0).astype(int)
    model = make_model("lr", 1., 17).fit(x, y)
    mean = model["scale"].mean_.copy()
    scores(model, "lr", x + 10000)
    np.testing.assert_equal(model["scale"].mean_, mean)
    path = tmp_path / "model.joblib"
    joblib.dump(model, path)
    np.testing.assert_allclose(scores(model, "lr", x), scores(joblib.load(path), "lr", x))


def test_membership_and_balanced_sample():
    data = Dataset.__new__(Dataset)
    data.arrays = {
        1: dict(X=np.arange(24).reshape(8, 3), y=np.array([0]*4+[1]*4),
                presence=np.array([1, 1, 3, 1, 1, 1, 1, 1], dtype=np.uint16)),
        2: dict(X=np.arange(24).reshape(8, 3), y=np.array([0]*4+[1]*4),
                presence=np.full(8, 2, dtype=np.uint16)),
    }
    sample = data.sample([1], [2], 6, 17)
    assert len(sample["y"]) == 6 and np.sum(sample["y"]) == 3
    assert 2 not in sample["index"]
    assert len(np.unique(sample["index"])) == 6
    benign = data.sample([1], [2], 100, 17, benign_only=True)
    assert len(benign["y"]) == 3 and np.all(benign["y"] == 0)
