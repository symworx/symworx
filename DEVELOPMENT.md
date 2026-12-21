# Development

This document describes how to build, test, and contribute to the
SymWorx workspace.

For guidelines when working with AI/agentic development tools, see
[AGENTS.md](AGENTS.md). All contributors are expected to take full
ownership of submitted code.

## Prerequisites

- Rust (stable + nightly toolchain recommended for formatting; MSRV
  `1.85`, same as edition 2024)
- Cargo
- For full native linear algebra features: OpenBLAS development
  headers (optional for most development)
- Python 3.12+ and maturin (for Python bindings development)
- (Optional) `cargo install cargo-release` or similar for local
  release management

## Common Commands

From the workspace root:

```bash
# Check / build
cargo check --workspace
cargo check -p symworx-tui
cargo build -p symworx-tui

# Run the TUI (symview)
cargo run -p symworx-tui --bin symview

# Container image (containers/symview.Containerfile).
# release.yml pushes ghcr.io/symworx/symview:<version> on a v* tag. Until that tag exists, build locally.
# Podman (:z is the SELinux mount relabel). Docker: drop :z unless SELinux blocks the mount.
podman build -f containers/symview.Containerfile -t ghcr.io/symworx/symview:0.5.0 .
podman run --rm -it -v "$PWD:/data:z" ghcr.io/symworx/symview:0.5.0
docker build -f containers/symview.Containerfile -t ghcr.io/symworx/symview:0.5.0 .
docker run --rm -it -v "$PWD:/data" ghcr.io/symworx/symview:0.5.0

# Personal LoadSym archive (empty dirs + catalog under ~/velofit)
./scripts/init-velofit.sh

# Test
cargo test --workspace

# Format (stable)
cargo fmt

# Format check with full unstable features (recommended in CI)
cargo +nightly fmt -- --check

# Clippy
cargo clippy --workspace --all-features -- -D warnings

# Generate docs
cargo doc --workspace --no-deps
```

Specific crates often have their own examples:

```bash
cargo run -p symworx-biosym --example gait_demo
cargo run -p symworx-loadsym --example nutrition_demo
cargo run -p symworx-spatialsym --example synthetic_decisions

# Recent data-driven / predictive stack
cargo run -p symworx-stats --example predictive_metrics_demo --features linalg
cargo run -p symworx-dynamics --example data_driven_dynamics_demo
cargo run -p symworx-signal --example sparse_sensing_demo
cargo run -p symworx-signal --example state_estimation_demo
cargo run -p symworx-signal --example windowed_rr_features
```

## Python Bindings Development

The Python bindings live in `bindings/python/`.

```bash
cd bindings/python
maturin develop --manifest-path ../crates/symworx-biosym/Cargo.toml -m pyproject-biosym.toml
# similarly for other pyproject-*.toml files
```

Run Python tests:

```bash
python -m pytest
```

See the individual `pyproject-*.toml` files for the higher-level
packages (`symworx-biosym`, `symworx-loadsym`, `symworx-core`, etc.).

## Code Style

- Run `cargo fmt` before committing.
- In CI we run `cargo +nightly fmt -- --check` to catch formatting
  that depends on unstable options.
- Follow the lint rules defined in the root `Cargo.toml`
  (`[workspace.lints]`).
- Keep changes focused. One logical change per PR is preferred.

## Workspace Structure

This is a Cargo workspace. Low-level crates (e.g. `symworx-math`,
`symworx-io`, `symworx-stats`) can be depended on
individually. Grouping crates (`symworx-core`, `symworx-biosym`,
`symworx-loadsym`, `symworx-spatialsym`, `symworx-tui`) provide
higher-level APIs and re-exports.

All crates currently share a single version defined in the root
`[workspace.package]`.

## Branching

**SymWorx org standard** (GitHub Flow). The default branch is
**`worx`**.

```text
feature/*  ──PR──►  worx  ──tag──►  vX.Y.Z
                 day-to-day CI         publish on tag
```

| Branch | Role |
|:-------|:-----|
| `worx` | Default. Open feature PRs here. Keep it releasable. |
| `feature/*` | Short-lived work |
| `release/vX.Y.Z` | Optional freeze when a release needs soak or last-minute fixes |

Do not force-push `worx`. Until GitHub finishes renaming `develop` →
`worx`, the default is still named `develop` (same history); open PRs
against the GitHub default.

## Releasing

Single shared version across the workspace. Feature work lands on
`worx`. A release is a version bump on `worx`, then a tag:

1. **Feature development** → merge to `worx` (day-to-day CI: fmt,
   clippy, lib tests, Python bindings).
2. **Version bump** (on `worx`, or on an optional `release/vX.Y.Z`
   freeze branch):
   - Bump the shared version in the root `Cargo.toml`:
     `[workspace.package] version` **and** every internal crate
     `version = "…"` under `[workspace.dependencies]` (must stay in
     lockstep). `./scripts/bump-version.sh` also updates
     `CITATION.cff` `version`. README citation blocks stay unversioned
     on purpose.
   - Set `date-released` in `CITATION.cff` to the release date.
   - Update `CHANGELOG.md` (require a `## [X.Y.Z]` section for the tag
     / `release/*` branch).
   - Open a PR into `worx` if the bump is not already on the default
     branch.
3. **Release**:
   - Merge when checks are green.
   - **Manually** create and push the annotated tag `vX.Y.Z` on that
     commit (tags are not auto-created in CI).
   - Tag push runs
     [`.github/workflows/release.yml`](.github/workflows/release.yml):
     full validation, then **publish** to crates.io, push
     `ghcr.io/symworx/symview:<version>` (`:latest` on a final
     release), publish the `symworx` wheel to PyPI, and create a
     **GitHub Release** page (only on `v*` tags after validation
     succeeds). The image job waits until `symworx-tui` is on
     crates.io. PyPI starts at **0.8.0**. Tags before `v0.8.0` did
     not upload a wheel.

Pre-releases (`0.2.0-rc.1`) are tags on `worx` (GitHub
pre-release). There is no `stage` soak branch.

### Publishing Order

Low-level crates must be published before crates that depend on them:

1. `symworx-error`
2. `symworx-math`
3. `symworx-io` (depends on `symworx-error`), `symworx-stats` (depends
   on `symworx-math`)
4. `symworx-gpu`, `symworx-npu` (no workspace dependencies)
5. `symworx-dynamics` (depends on `symworx-math`, `symworx-stats`, and
   optional `symworx-gpu`), then `symworx-signal` (depends on
   `symworx-dynamics` and `symworx-stats`)
6. `symworx-backend`, `symworx-embed`, `symworx-loadsym-db`,
   `symworx-dbsym`, `symworx-dbsym-tui`
7. Grouping crates: `symworx-core`, `symworx-biosym`,
   `symworx-loadsym`, `symworx-spatialsym`, `symworx-tui`
8. Python package `symworx` (one wheel from
   `bindings/python/pyproject.toml`, built with
   `bindings/python/Cargo.toml`). `publish-python` uses trusted
   publishing on the same `v*` tag. It does not publish the optional
   `pyproject-*.toml` split files. The first PyPI release is
   **0.8.0**. Anything older than 0.8.0 is not on PyPI.

The `symview` binary (from `symworx-tui`) can be installed with `cargo
install symworx-tui --bin symview` or distributed separately. The same
binary is packaged by
[`containers/symview.Containerfile`](containers/symview.Containerfile)
as `ghcr.io/symworx/symview:0.5.0` (build and run commands are under
[Common Commands](#common-commands)). `symdb-view` (from
`symworx-dbsym-tui`) is the read-only dbSym catalog browser: `cargo
run -p symworx-dbsym-tui --bin symdb-view`.

### Versioning

- We use a single version for the entire workspace.
- Semantic Versioning (SemVer) is followed.
- Pre-releases (e.g. `0.2.0-beta.1`, `0.2.0-rc.1`) may be tagged from
  `worx` (or an optional release branch); mark them as prerelease in
  GitHub (`-` in the version).
- Final releases are tagged on `worx`.

### CI / Release Automation Notes

- Day-to-day [`.github/workflows/ci.yml`](.github/workflows/ci.yml)
  runs on push/PR to **`worx`** and **`develop`** (cutover), plus
  **`workflow_dispatch`** (manual re-run of this gate; no publish). It
  formats library crates, clippy + unit-tests the **full science
  package set**, and builds Python bindings (`maturin develop` +
  pytest). The TUI smoke build is **disabled**; run `cargo build -p
  symworx-tui --bin symview` locally when touching the TUI.
- The release path is gated by
  [`.github/workflows/release.yml`](.github/workflows/release.yml):
  - **Validation** on PRs into `main` (legacy freeze PRs), pushes to
    `release/**`, tags `v*`, and `workflow_dispatch` (not on push to
    `worx`; day-to-day CI already ran):
    - Release metadata (workspace version matches `release/vX.Y.Z` /
      tag; `CHANGELOG.md` has a `## [X.Y.Z]` section).
    - Same science fmt/clippy/test set as day-to-day CI, plus Python
      **wheel smoke**
    - **Tags are created manually** after a green merge to `worx` (for
      now, we do not have an auto-tag job).
  - **Publish** runs only on tag `v*` after validation succeeds:
    - crates.io
    - GHCR `ghcr.io/symworx/symview:<version>` after `symworx-tui` is
      on crates.io (`:latest` for a final release).
    - GitHub Release
    - PyPI project `symworx`, from **0.8.0** (see
      [Python Package Publishing](#python-package-publishing))

### Native / Heavy Dependencies

Several optional features pull in native libraries (notably OpenBLAS
via `ndarray-linalg` for the `linalg` feature in `symworx-stats` and
`symworx-core`).

- Default builds do **not** require these libraries.
- Full feature builds require the appropriate system development
  packages (see the crate READMEs for instructions).
- When publishing, we rely on feature flags so users only pull heavy
  dependencies when they explicitly opt in.

### Python Package Publishing

`publish-python` in
[`.github/workflows/release.yml`](.github/workflows/release.yml)
uploads the unified `symworx` wheel on a `v*` tag after validation.
The first version on PyPI is **0.8.0**. Releases below 0.8.0
(through `v0.7.1`) are crates.io, GHCR, and GitHub Releases only.

Trusted publisher on the PyPI project `symworx` (OIDC; the job does
not use a PyPI token):

| Field | Value |
|:------|:------|
| Owner | `symworx` |
| Repository name | `symworx` |
| Workflow name | `release.yml` |
| Environment name | `pypi` |

The workflow filename is `release.yml`. PyPI matches that file, not
the workflow's display name (`name: Release`) and not a generic
`workflow.yml`. The GitHub Environment name must be `pypi`, the same
`environment:` on the job.

Validation still builds a wheel smoke artifact and does not upload it.
`workflow_dispatch` does not publish to PyPI.

## Other Notes

- The `docs/` directory contains higher-level
  guides. [docs/projects.md](docs/projects.md) lists slated vs
  considered work. The LoadSym personal catalog starter **redirects**
  to the canonical copy under `crates/symworx-loadsym-db/docs/`
  (schema v4, multi-source ingest). These are not part of the
  generated `cargo doc` output.
- Internal agent guidelines live in `AGENTS.md`.
- Feel free to open issues or discussions for anything unclear in this
  document.

---

**Quick links**
- [AGENTS.md](AGENTS.md) – guidelines for agentic development
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Projects](docs/projects.md) – slated vs considered development
  items
- [LoadSym personal
  catalog](crates/symworx-loadsym-db/docs/loadsym-personal-starter.md)
  – `$VELOFIT_HOME`, ingest, Polar, sync
- [symworx-loadsym-db README](crates/symworx-loadsym-db/README.md) –
  schema versions / API
- Root `Cargo.toml` for the full list of workspace members and shared
  dependencies
