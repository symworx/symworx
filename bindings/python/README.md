# SymWorx Python bindings

Unified package **`symworx`**: PyO3 wrappers over the Rust crates (`biosym`, `loadsym`, `core`).

## Layout

| Path | Role |
|------|------|
| `src/` | Rust extension (`symworx._lib`) — PyO3 classes and functions |
| `symworx/` | Pure-Python package that re-exports from `_lib` |
| `tests/` | `pytest` against the installed package |
| `examples/` | Small demos |
| `pyproject-*.toml` | Optional **split** packages (`symworx_biosym`, …); secondary to the unified build |

Users import the public surface:

```python
from symworx import biosym, loadsym, core
```

The private extension is `symworx._lib` (attribute access from package code only).

## Install

From **0.8.0**:

```bash
pip install symworx
```

Versions before 0.8.0 are not on PyPI. Build this checkout with the
steps below.

## Develop & test

From the **workspace root**:

```bash
python -m venv .venv && .venv/bin/pip install "maturin>=1.5,<2.0" pytest
VIRTUAL_ENV=$PWD/.venv .venv/bin/maturin develop --manifest-path bindings/python/Cargo.toml
.venv/bin/pytest bindings/python/tests/ -q --tb=line
```

Optional IMAP helpers need OpenSSL and:

```bash
maturin develop --manifest-path bindings/python/Cargo.toml --features email
```

## Dynamics (`symworx.core.dynamics`)

`dfa` is detrended fluctuation analysis of one measured series. The
default config is order 1, with α1 on boxes 4-16 and α2 on 16-64. α2
is omitted until the series has 256 samples, unless `always_alpha2`
is set and the long boxes fit. A bad series or window raises
`ValueError`.

```python
from symworx.core import dynamics as dyn

result = dyn.dfa(series)
alpha1 = result.alphas[0].alpha
```

Tests: `pytest bindings/python/tests/test_core_dfa.py -q`

## Statistics / classical ML (`symworx.core.statistics`)

Rust `symworx-stats` surface exposed for 0.1 (in addition to basic mean/corr/l1/l2/HRV).

Time-domain HRV on an interval series: `sdnn` is the population SDNN (NaN if fewer than two samples), next to `rmssd`. The same `sdnn`, plus `compute_hrv_metrics` → `HrvMetrics` (`sdnn_sec`, `rmssd_sec`; `None` when the series is too short), is on `symworx.biosym.physiology`. Intervals are in seconds.

| API | Role |
|-----|------|
| `train_test_split` | Index-only train/test (+ optional folds) |
| `standard_scaler_fit` / `StandardScaler` | Fit/transform (train-only fit) |
| `logistic_regression` / `LogisticModel` | Binary logistic |
| `logistic_regression_ovr` / `MulticlassLogisticModel` | One-vs-rest multiclass |
| `gaussian_nb` / `GaussianNb` | Gaussian Naive Bayes |
| `lmer` / `MixedModel` | Linear mixed model (random intercept or linear growth) |
| `simulate_random_intercept` | Balanced LMM sim for tests / demos |
| `accuracy`, `classification_report` | Classification metrics |
| `roc_auc`, `roc_auc_ovr` | ROC-AUC binary / macro OVR |
| `icc_11` | Shrout–Fleiss ICC(1,1) for pairs of replicates |
| `icc` | Six Shrout–Fleiss coefficients for a subjects-by-replicates table |
| `std_dev_sample` | Sample standard deviation (divisor `n - 1`); NaN when `n < 2` |

```python
from symworx.core import statistics as st

plan = st.train_test_split(len(X), test_ratio=0.3, seed=42)
scaler, Xs = st.standard_scaler_fit([X[i] for i in plan.train_idx])
model = st.logistic_regression_ovr(Xs, [y[i] for i in plan.train_idx], max_iter=5000)
print(model.predict(scaler.transform([X[i] for i in plan.test_idx])))
```

Example: `python bindings/python/examples/stats_logistic.py`  
Tests: `pytest bindings/python/tests/test_core_statistics.py -q`

**Not yet bound:** rule lists, k-NN, LDA, polyreg, full ridge/ols objects (use `l1`/`l2` packed coeffs). See Rust examples for those.

**Note:** `l2` / full `symworx-core` builds pull OpenBLAS via stats `linalg`.

## Citation

If you use this software, please cite it:

Berry, N. T. (2026). *SymWorx* [Computer software]. https://github.com/symworx/symworx

```bibtex
@software{Berry_SymWorx_2026,
  author  = {Berry, Nathaniel T.},
  license = {Apache-2.0},
  title   = {{SymWorx}},
  url     = {https://github.com/symworx/symworx},
  year    = {2026}
}
```

Add the version you used. [`CITATION.cff`](https://github.com/symworx/symworx/blob/main/CITATION.cff) and GitHub **Cite this repository** carry the current release.