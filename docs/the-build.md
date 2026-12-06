# The opinionated build

One frontend (uv), one backend (hatchling), the version from the git tag
(hatch-vcs), src layout, all config in `pyproject.toml`, `uv.lock` committed.
Each piece implements a standard: `uv build` is a
[PEP 517](https://peps.python.org/pep-0517/) frontend (like `python -m build`),
hatchling the backend named in the [PEP 518](https://peps.python.org/pep-0518/)
`[build-system]` table, metadata the
[PEP 621](https://peps.python.org/pep-0621/) `[project]` table. Any tool
implementing the same standard can swap in.

## Why hatchling and not `uv_build`

`uv_build` is the `uv init` default and fine for a static version, but it
supports static metadata only
([uv#11718](https://github.com/astral-sh/uv/issues/11718)) and has no plugin
hook, so it can't take the version from git. Hatchling has plugins; hatch-vcs is
one. See [`contrast/uv-build-static`](layouts.md#contrastuv-build-static).

## Build it from zero

Steps 1–6 build a bare scaffold in a scratch directory. It has no `LICENSE`,
extras, or data; step 5 shows this repo's wheel. To follow with the full code,
`git clone` this repo and run steps 5–6 there (after `git switch --detach v0.1.0`).

**1. Scaffold.** `--build-backend` implies `--package` (src layout, a console script).

```console
$ uv init --package --build-backend hatch tkc-packdemo
Initialized project `tkc-packdemo` at `/tmp/pkgtut-init/tkc-packdemo`
$ cat tkc-packdemo/pyproject.toml
[project]
name = "tkc-packdemo"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
authors = [
    { name = "...", email = "..." }
]
requires-python = ">=3.13"
dependencies = []

[project.scripts]
tkc-packdemo = "tkc_packdemo:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Fix three values. `requires-python` comes from the interpreter uv finds on your
machine (`>=3.13` here, `>=3.12` elsewhere); set the oldest Python CI tests
(`>=3.11`). `authors` comes from `git config` and becomes public. Rename the
script: `packdemo = "tkc_packdemo:main"`.

**2. Make the version dynamic.**

```toml
[build-system]
requires = ["hatchling>=1.27", "hatch-vcs"]
build-backend = "hatchling.build"

[project]
dynamic = ["version"]          # delete `version = "0.1.0"`

[tool.hatch.version]
source = "vcs"

[tool.hatch.build.hooks.vcs]
version-file = "src/tkc_packdemo/_version.py"

[tool.uv]
cache-keys = [{ file = "pyproject.toml" }, { git = { commit = true, tags = true } }]
```

Gitignore `_version.py`; every build rewrites it.
[`cache-keys`](#_versionpy-vs-importlibmetadataversion) keeps the installed version in step with git.

**3. Dev tools** go in [PEP 735](https://peps.python.org/pep-0735/) dependency groups.

```console
$ uv add --dev pytest pytest-cov ruff mypy
$ uv add --group docs zensical
```

**4. Commit, tag, build.** A tag needs a commit; `uv init` made none.
hatch-vcs reads the nearest tag and strips the `v`.

```console
$ git add -A && git commit -m init
$ git tag -a v0.1.0 -m v0.1.0
$ rm -rf dist && uv build
Building source distribution...
Building wheel from source distribution...
Successfully built dist/tkc_packdemo-0.1.0.tar.gz
Successfully built dist/tkc_packdemo-0.1.0-py3-none-any.whl
```

The wheel is built *from the sdist*, so a file missing from the sdist fails here,
not on a user's machine.

**5. Inspect** (this repo's wheel; the scaffold's has six files).

```console
$ unzip -l dist/*.whl
...
       73  02-02-2020 00:00   tkc_packdemo/__init__.py
      520  02-02-2020 00:00   tkc_packdemo/_version.py
...
       41  02-02-2020 00:00   tkc_packdemo/data/units.json
     2203  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/METADATA
       87  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/WHEEL
      152  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/entry_points.txt
    11358  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/licenses/LICENSE
      977  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/RECORD
...
$ unzip -p dist/*.whl '*/METADATA' | grep -E '^(Requires|Provides|License-)'
License-Expression: Apache-2.0
License-File: LICENSE
Requires-Python: >=3.11
Provides-Extra: color
Requires-Dist: rich>=15.0.0; extra == 'color'
$ uvx twine check --strict dist/*
Checking dist/tkc_packdemo-0.1.0-py3-none-any.whl: PASSED
Checking dist/tkc_packdemo-0.1.0.tar.gz: PASSED
```

Fixed timestamps make the wheel reproducible. `METADATA` has the `color` extra, not the `dev` group.

**6. Commit, rebuild; dirty the tree, rebuild.**

```console
$ git commit --allow-empty -m "one more commit"
$ git describe
v0.1.0-1-gb99b866
$ rm -rf dist && uv build
...
Successfully built dist/tkc_packdemo-0.1.1.dev1+gb99b86639-py3-none-any.whl
$ echo '# scratch' >> README.md && rm -rf dist && uv build
...
Successfully built dist/tkc_packdemo-0.1.1.dev1+gb99b86639.d20261205-py3-none-any.whl
```

| Piece | Meaning ([PEP 440](https://peps.python.org/pep-0440/)) |
|---|---|
| `0.1.1` | the next patch after the last tag: this build is newer than `0.1.0` |
| `.dev1` | dev release, 1 commit past the tag; sorts *before* `0.1.1` |
| `+gb99b86639` | local version label: `g` + commit hash |
| `.d20261205` | uncommitted changes, dated |

Anything not built from a clean tag carries a local label, which public indexes
reject. Only tags publish.

**7. Publish.** See [Publishing](#publishing).

## `pyproject.toml`, table by table

| Table | What it does |
|---|---|
| `[build-system]` | PEP 518. What a frontend installs into an isolated env to build, and which PEP 517 backend to call. `hatchling>=1.27` writes PEP 639 license fields (core metadata 2.4+; see [hatchling history](https://hatch.pypa.io/latest/history/hatchling/)). |
| `[project]` | PEP 621 core metadata. `name` can never be dynamic; `version` is, via `dynamic = ["version"]`. |
| `description`, `readme`, `authors`, `keywords`, `classifiers` | Index-page metadata. `readme` becomes the long description. Classifiers are searchable labels; installers ignore them. |
| `license`, `license-files` | PEP 639: an SPDX expression plus the files to ship. Shows up as `License-Expression` and `dist-info/licenses/LICENSE`. No `License ::` classifiers. |
| `requires-python` | Installers refuse the package on older Pythons. Set it to the oldest version CI tests. |
| `dependencies = []` | Runtime deps, ranges not pins. Zero on purpose. |
| `[project.optional-dependencies]` | Extras. Ship in metadata; users opt in with `tkc-packdemo[color]`. |
| `[project.scripts]` | Console scripts: installers generate a `packdemo` executable. |
| `[project.entry-points."tkc_packdemo.formatters"]` | Plugin registry other distributions can add to; read back with `importlib.metadata.entry_points()`. |
| `[project.urls]` | Links on the index page. |
| `[dependency-groups]` | PEP 735. Dev-only; never in the wheel. uv syncs `dev` by default; `docs` needs `--group docs`. |
| `[tool.hatch.version]` | `source = "vcs"`: hatch-vcs computes the version from git. |
| `[tool.hatch.build.hooks.vcs]` | Writes `_version.py` at build/install time. |
| `[tool.hatch.build.targets.wheel]` | `packages = ["src/tkc_packdemo"]`: explicit, so nothing ships by accident. The `src/` prefix is stripped in the wheel. |
| `[tool.ruff]` | `force-exclude` keeps ruff off the generated `_version.py` even when a file is passed explicitly. |
| `[tool.ruff.lint]`, `[tool.ruff.lint.per-file-ignores]` | Rule selection; tests may use magic numbers (`PLR2004`). |
| `[tool.mypy]`, `[tool.pytest.ini_options]` | `strict` type checking. `--import-mode=importlib` stops pytest from putting `tests/` on `sys.path`. |
| `[tool.uv]` | `cache-keys`: see below. |

## Publishing

An index has two URLs: an **upload** endpoint (`/legacy/` on PyPI) and the
[PEP 503](https://peps.python.org/pep-0503/) **simple index** (`/simple/`) that
installers read.

| Index | Upload | Simple index |
|---|---|---|
| PyPI | `https://upload.pypi.org/legacy/` | `https://pypi.org/simple/` |
| TestPyPI | `https://test.pypi.org/legacy/` | `https://test.pypi.org/simple/` |
| Gitea | `<server>/api/packages/<owner>/pypi` | `<server>/api/packages/<owner>/pypi/simple` |

Producer:

```console
$ export UV_PUBLISH_URL=https://test.pypi.org/legacy/
$ export UV_PUBLISH_USERNAME=__token__ UV_PUBLISH_PASSWORD=pypi-...
$ uv publish                    # uploads dist/*; or: uv publish --token pypi-...
$ TWINE_USERNAME=__token__ TWINE_PASSWORD=pypi-... \
    uvx twine upload --repository-url https://test.pypi.org/legacy/ dist/*
```

Consumer:

```console
$ uv add --index https://pkgs.example.com/simple/ tkc-packdemo
$ PIP_INDEX_URL=https://pkgs.example.com/simple/ pip install tkc-packdemo
```

`PIP_INDEX_URL` replaces PyPI, so that index must serve your dependencies too.
`PIP_EXTRA_INDEX_URL` adds one, but pip [gives no index priority](https://pip.pypa.io/en/stable/cli/pip_install/): dependency confusion. uv's `explicit = true` avoids it.

A named index keeps credentials out of `pyproject.toml`; uv reads
`UV_INDEX_<NAME>_USERNAME` / `_PASSWORD`:

```toml
[[tool.uv.index]]
name = "internal"
url = "https://pkgs.example.com/simple/"
explicit = true                 # only packages pinned below come from here

[tool.uv.sources]
tkc-packdemo = { index = "internal" }
```

```console
$ export UV_INDEX_INTERNAL_USERNAME=... UV_INDEX_INTERNAL_PASSWORD=...
```

Gotchas:

- **Versions are immutable.** Re-uploading a version is rejected (`409 Conflict ...
  File already exists`); PyPI never reuses a filename, even after deletion. Tag a new version.
- **Only PyPI-style indexes reject local versions.** PEP 440: public indexes "MUST
  NOT allow" them. The private test index in
  [exercise 12](exercises.md#12-publish-and-consume) accepted both
  `0.1.1.dev1+g<sha>` and a dirty `.d<date>` build. Tags-only publishing is your
  policy: the release template's `v*` trigger.
- **Dev uploads don't reach users by default.** `uv add` from that index still
  picked `0.1.0`: installers skip pre-releases (`.devN`) unless asked (PEP 440).

### Trusted publishing

On github.com publishing to PyPI or TestPyPI, use
[trusted publishing](https://docs.pypi.org/trusted-publishers/): a short-lived
OIDC token instead of a stored secret. PyPI trusts GitHub Actions (github.com),
GitLab CI (gitlab.com), Google Cloud, and ActiveState, but not GitHub Enterprise
Server ([pypi/warehouse#18970](https://github.com/pypi/warehouse/issues/18970)),
so this repo uses secrets. The job changes:

```yaml
publish:
  environment: pypi
  permissions:
    id-token: write
  steps:
    # ... download dist/ ...
    - run: uv publish --trusted-publishing always
```

`always` fails loudly without OIDC. The release template has the job, commented out.

## Details that bite

### `_version.py` vs `importlib.metadata.version()`

| | `_version.py` hook | `importlib.metadata.version()` |
|---|---|---|
| Cost | generated file to gitignore and lint-exclude | metadata lookup at import |
| Uninstalled code | works | raises `PackageNotFoundError` |

We use the hook: a plain string, no lookup at import, works uninstalled. A test
asserts the two agree. They can drift: editable metadata is written at install,
`_version.py` at every build, and uv reinstalls only when cache keys change (by
default `pyproject.toml`, not git). Remove `cache-keys`, commit, sync, commit
again, `uv build`:

```console
$ uv run python -c 'import importlib.metadata as m, tkc_packdemo as t; print(m.version("tkc-packdemo"), t.__version__)'
0.1.1.dev2+g7e8d309ee 0.1.1.dev3+gb5431e02a
```

The fix ([uv: dynamic metadata](https://docs.astral.sh/uv/concepts/cache/#dynamic-metadata)):

```toml
[tool.uv]
cache-keys = [{ file = "pyproject.toml" }, { git = { commit = true, tags = true } }]
```

### `uv.lock`

Pins every package for every platform. Never published: a library's users
resolve its `dependencies` ranges. For a deployed app, the lock is the deployment. Commit it either way. The standard format is
[PEP 751](https://peps.python.org/pep-0751/) `pylock.toml` (`uv export -o pylock.toml`).

### `uv sync --locked` and `uv run`

`uv sync --locked` fails instead of re-locking when `uv.lock` is stale; use it in
CI. `uv run <cmd>` syncs `.venv` (project installed editable,
[PEP 660](https://peps.python.org/pep-0660/)) and runs inside it: no activation.

### `fetch-depth: 0` in CI

`actions/checkout` fetches one commit, no tags, by default:

```console
$ git clone --depth 1 file:///tmp/pkgtut-walk /tmp/pkgtut-shallow
$ cd /tmp/pkgtut-shallow && uv build
...
Successfully built dist/tkc_packdemo-0.1.dev1+gb99b86639-py3-none-any.whl
```

Wrong version, no error. Every job that builds sets `fetch-depth: 0`.

### Testing the built wheel

CI's `test-wheel` job tests the wheel, not `src/`:

```console
$ rm -rf dist && uv build
$ uv run --isolated --no-project --with dist/*.whl --with pytest pytest
...
...
============================== 21 passed in 0.13s ==============================
```

`--no-project` skips the editable install and src layout keeps the source off
`sys.path`, so only the wheel is importable. `dist/*.whl` must match one file.

### CI layout

`.github/workflows/ci.yml`: lint, tests on Python 3.11–3.15, build plus
`twine check`, `test-wheel`. Actions are SHA-pinned. `docs.yml` deploys this site.

This repo publishes nothing: its tags only version the tutorial. Release
workflows for *your* project are templates in `examples/`, outside the
directories CI reads, so they never run here. `examples/workflows/release.yml`
builds on `v*` tags and publishes to `vars.PUBLISH_URL` with stored secrets.

**Gitea** reads `.gitea/workflows/` and then ignores `.github/workflows/`
([`WORKFLOW_DIRS`](https://docs.gitea.com/administration/config-cheat-sheet));
GitHub ignores `.gitea/`. Gitea has no OIDC, so the Gitea template
(`examples/gitea-workflows/release.yml`) publishes to the Gitea registry with a
PAT. One-time setup in your project:

1. Create a PAT with the `write:package` scope.
2. Store it as the repo secret `GITEA_PACKAGES_TOKEN`.
3. Store the PAT owner's username as the repo variable `GITEA_PACKAGES_USER`.

!!! warning "Gotcha: Gitea behind a private CA"
    Job containers trust only public CAs, so checkout fails with
    `SSL certificate verification failed: certificate signer not trusted`.
    Fix the runner, not the workflow: mount the host's CA bundle into every job
    container with act_runner's `container.volumes`, and set `SSL_CERT_FILE`
    (uv ships its own roots) and `NODE_EXTRA_CA_CERTS` in `runner.envs`. See the
    [act_runner example config](https://gitea.com/gitea/act_runner/src/branch/main/internal/pkg/config/config.example.yaml).

### pre-commit

Optional, not used here. [pre-commit](https://pre-commit.com/) runs ruff and
friends before each commit; CI stays the gate.

## Reuse: start the next project

1. `uv init --package --build-backend hatch <name>`; fix `requires-python` and `authors`.
2. Copy `[build-system]`, the `[tool.hatch.*]` tables, `[tool.uv]`, and the tool
   config from this repo's `pyproject.toml`; set `dynamic = ["version"]`, the
   `version-file` path, the wheel `packages`, and gitignore `_version.py`.
3. `uv add --dev pytest pytest-cov ruff mypy`.
4. Copy `.github/workflows/ci.yml` (or `.gitea/workflows/ci.yml`). To publish on
   tags, add the matching release template from `examples/` and set its
   variables and secrets.
5. `git tag -a v0.1.0 -m v0.1.0 && rm -rf dist && uv build`, and check the
   version in the file names.
