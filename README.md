# SymWorx

**SymWorx** is an open-source computational stack for **biosignal
analysis**, **training load**, **nonlinear dynamics**, and **classical
ML** — with a **Rust kernel**, **Python bindings**, and a
keyboard-driven TUI (`symview`).

It is aimed at research, education, and portable inference
(workstation today; embedded/mobile recipes for exported models).
    
**License:** [Apache License 2.0](LICENSE) **Changelog:**
[CHANGELOG.md](CHANGELOG.md) **Cite:** [Citation](#citation) ·
[`CITATION.cff`](CITATION.cff)

---

## Quick start (by role)

### Desktop / biosignals (TUI)

```bash
# Optional: demo files already under ./data
cargo run -p symworx-tui --bin symview
```

In **Import**: browse `./data`, or `Ctrl+G` to generate demo
signals. **Explore** for stats/sparkline; **Dynamics** for RQA.

Container image
([`containers/symview.Containerfile`](containers/symview.Containerfile)):
`symview` starts with its working directory at `/data`. Mount the
folder that holds your signal files there. `Ctrl+Q` quits. The release
workflow pushes `ghcr.io/symworx/symview:<version>` on a `v*`
tag. Until that tag exists, build before run.

```bash
# Podman (:z relabels the mount for SELinux)
podman build -f containers/symview.Containerfile -t ghcr.io/symworx/symview:0.5.0 .
podman run --rm -it -v "$PWD:/data:z" ghcr.io/symworx/symview:0.5.0

# Docker (on SELinux, use -v "$PWD:/data:z")
docker build -f containers/symview.Containerfile -t ghcr.io/symworx/symview:0.5.0 .
docker run --rm -it -v "$PWD:/data" ghcr.io/symworx/symview:0.5.0
```

### Classical ML / stats (Rust, no OpenBLAS required for many APIs)

```bash
cargo run -p symworx-stats --example logistic_regression_demo
cargo run -p symworx-stats --example multiclass_logistic_demo
cargo run -p symworx-stats --example rule_list_demo
cargo run -p symworx-stats --example train_test_split_demo
# OLS / LDA / polyreg need the linalg feature:
cargo run -p symworx-stats --example linear_regression_demo --features linalg
```

Model export (C / iOS / Android / web):
[crates/symworx-stats/docs/model_export.md](crates/symworx-stats/docs/model_export.md)

### Training load (CLI)

```bash
# One-time: empty archive + catalog under ~/velofit (or $VELOFIT_HOME)
./scripts/init-velofit.sh

cargo run -p symworx-loadsym --features "fit,sqlite" -- stats ride.fit --ftp 280
```

TUI: `symview` → Home → **LoadSym** (`3`). Personal catalog (schema
v4, multi-source ingest):
[crates/symworx-loadsym-db/docs/loadsym-personal-starter.md](crates/symworx-loadsym-db/docs/loadsym-personal-starter.md)
· [crate README](crates/symworx-loadsym-db/README.md)

### Python (education / data science)

From **0.8.0**, `pip install symworx`. Versions before 0.8.0 are not
on PyPI. To build this checkout:

```bash
python -m venv .venv && source .venv/bin/activate
pip install "maturin>=1.5,<2.0" pytest
maturin develop --manifest-path bindings/python/Cargo.toml
pytest bindings/python/tests/ -q
```

```python
from symworx import biosym, loadsym, core
```

If PyO3 cannot find Python:

```bash
export PYO3_PYTHON=python3.12
export PYTHON_SYS_EXECUTABLE=python3.12
```


---

## Who is this for?

| Audience | Start here |
|----------|------------|
| Educator / student | Stats examples + Python install |
| Biosignal researcher | `symview` + `symworx-signal` / dynamics |
| Coach / sport scientist | LoadSym TUI + `symload` |
| Spatial / team analyst | SpatialSym TUI workflow |
| Embedded / mobile / web | [model_export.md](crates/symworx-stats/docs/model_export.md) (train in Rust, infer elsewhere) |
| Contributor | [DEVELOPMENT.md](DEVELOPMENT.md), [AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md) |

---

## Philosophy

1. **Security** — minimize unsafe code and reduce unintended execution paths  
2. **Robustness** — strong typing, explicit errors where the API is mature  
3. **Scalability** — one kernel for analysis, simulation, and portable inference  

Much of the original work lived in Python; the long-term engine is
**Rust**, with Python for teaching and rapid prototyping.

---

## Supported vs experimental

| Surface | Status |
|---------|--------|
| I/O via `symworx-io` (CSV, Parquet, IBI, activity/FIT) | **Supported** |
| Signal filters, peaks, Welch PSD, cubic spline resample | **Supported** |
| RQA, embedding, entropy, DMD/SINDy (dynamics) | **Supported** |
| Stats: basic, splits, logistic (binary + OVR), NB, k-NN, rules, metrics, ROC/AUC, `bandpower` | **Supported** (pure Rust paths) |
| Stats OLS/Ridge/PCA/SVD/LDA/polyreg (`linalg` + OpenBLAS) | **Supported** with native build deps |
| TUI Import / Explore / Dynamics (RQA) / LoadSym / Spatial | **Supported** (early UX) |
| Host embed streaming (`symworx-embed`) | **Supported** (simulate default) |
| `symworx-dbsym` study / edge catalog | **Partial** (schema v1 + `init` + agent work log; ingest later) |
| CRQA full API | **Planned** |
| `symworx-backend` server | **Experimental** (stubs) |
| R bindings | **Stub** |
| Python modern ML API (logistic, splits, …) | **Partial** — expand for release |

---

## Repository structure (crates)

| Crate | Role |
|-------|------|
| [symworx-core](crates/symworx-core/README.md) | Re-exports + convenience |
| [symworx-math](crates/symworx-math/README.md) | Series, integrate, optimize, erf / CDF, distributions |
| [symworx-stats](crates/symworx-stats/README.md) | Statistics + classical ML (`bandpower` on a PSD) |
| [symworx-signal](crates/symworx-signal/README.md) | Filters, peaks, Welch PSD, cubic spline, sparse sensing, Kalman |
| [symworx-dynamics](crates/symworx-dynamics/README.md) | RQA, embedding, DMD, SINDy, control |
| [symworx-io](crates/symworx-io/README.md) | **Canonical** signal file I/O |
| [symworx-biosym](crates/symworx-biosym/README.md) | PPG, respiration, gait, CPG |
| [symworx-loadsym](crates/symworx-loadsym/README.md) | ACWR, monotony, FIT, nutrition, `symload` (email/polar/sync) |
| [symworx-loadsym-db](crates/symworx-loadsym-db/README.md) | SQL schema only (v4 multi-source; no personal data) |
| [symworx-dbsym](crates/symworx-dbsym/README.md) | Per-study / edge catalog (schema v1 + init) and agent work log |
| [symworx-dbsym-tui](crates/symworx-dbsym-tui/README.md) | **`symdb-view`** read-only catalog browser (SQLite file or Postgres URL) |
| [symworx-spatialsym](crates/symworx-spatialsym/README.md) | Trajectories, space metrics, decisions |
| [symworx-embed](crates/symworx-embed/README.md) | Host PPG streaming / simulator |
| [symworx-tui](crates/symworx-tui/README.md) | **`symview`** terminal UI |
| [symworx-backend](crates/symworx-backend/README.md) | Process/server utilities (early) |
| [symworx-error](crates/symworx-error/README.md) | Shared errors |
| [bindings/python](bindings/python/README.md) | PyO3 package `symworx` |

Gait and run-performance modeling live inside **biosym**, not as a
separate crate.

---

## Dependencies & heavy features

- **`ndarray-linalg` / OpenBLAS** — heavy. Opt-in on `symworx-stats`
  via `features = ["linalg"]`. **Unconditional** on `symworx-signal`
  (deconvolution, etc.).
- **`polars`** — optional in TUI for in-memory frames only; **never**
  for signal file I/O.
- **I/O rule:** all on-disk signal formats go through **`symworx-io`**
  only.

Details: [AGENTS.md](AGENTS.md), [DEVELOPMENT.md](DEVELOPMENT.md).

### System deps (when using `linalg` or signal LA)

Linux (Fedora/Debian-style): install OpenBLAS development packages (CI uses system OpenBLAS).  
Without OpenBLAS, prefer pure-Rust stats examples (logistic, rules,
splits, k-NN, NB).

---

## Development

```bash
cargo check --workspace
cargo test -p symworx-stats
cargo +nightly fmt -- --check
```

See [DEVELOPMENT.md](DEVELOPMENT.md) and
[CONTRIBUTING.md](CONTRIBUTING.md).

Agent / AI contributors: read [AGENTS.md](AGENTS.md) and own all
submitted code.

---

## Citation

If you use this software in published work, please cite it:

Berry, N. T. (2026). *SymWorx* [Computer
software]. https://github.com/symworx/symworx

```bibtex
@software{Berry_SymWorx_2026,
  author  = {Berry, Nathaniel T.},
  license = {Apache-2.0},
  title   = {{SymWorx}},
  url     = {https://github.com/symworx/symworx},
  year    = {2026}
}
```

Add the version you actually used (git tag or the `version` in
`CITATION.cff`).  GitHub **Cite this repository** (from
[`CITATION.cff`](CITATION.cff) on the default branch) is the versioned
form. There is no software DOI yet; the GitHub URL is the locator.

---

## Documentation map

| Doc | Content |
|-----|---------|
| [CITATION.cff](CITATION.cff) | Software citation metadata (GitHub “Cite this repository”) |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Build, test, format |
| [AGENTS.md](AGENTS.md) | Crate boundaries, TUI keys, dependency hygiene |
| [docs/projects.md](docs/projects.md) | Slated vs considered development items |
| [crates/symworx-stats/docs/model_export.md](crates/symworx-stats/docs/model_export.md) | Export models to C / iOS / Android / web |
| [publications/joss/2026/](publications/joss/2026/) | JOSS paper draft + tracking notes |
