# Layouts

Each variant is a permanent branch that makes one design change to `main`. Expect
its diff to touch several files, because moving a package or swapping a backend
also updates the config that points at it. The sections below explain why each
change matters.

```console
$ git diff main..origin/layout/flat    # origin/<branch> works in a fresh clone
```

!!! tip "Two dots or three"
    If your local `main` is ahead of a variant, `git diff main...origin/<branch>`
    (three dots) diffs from the merge base and hides `main`'s newer commits.

| Branch | Import path | Use it when |
|---|---|---|
| `main` | `tkc_packdemo` under `src/` | Default for anything you ship. |
| `layout/flat` | `tkc_packdemo` at the repo root | Reading existing projects; scripts you never package. |
| `layout/namespace` | `tkc.packdemo` | Several distributions share one import prefix. |
| `layout/workspace` | `tkc_packdemo_core`, `tkc_packdemo_cli` | Several packages, one repo, released together. |
| `contrast/uv-build-static` | `tkc_packdemo` under `src/` | Static version, no backend plugins. |

## src vs flat

### `layout/flat`

`git diff main..origin/layout/flat`

The package moves from `src/tkc_packdemo/` to `tkc_packdemo/`; four paths follow:

```diff
 [tool.hatch.build.hooks.vcs]
-version-file = "src/tkc_packdemo/_version.py"
+version-file = "tkc_packdemo/_version.py"

 [tool.hatch.build.targets.wheel]
-packages = ["src/tkc_packdemo"]
+packages = ["tkc_packdemo"]

 [tool.ruff]
-exclude = ["src/tkc_packdemo/_version.py"]  # generated
+exclude = ["tkc_packdemo/_version.py"]  # generated
...
 [tool.mypy]
-files = ["src", "tests"]
+files = ["tkc_packdemo", "tests"]
```

**Shadowing.** Python puts the current directory first on `sys.path`, so in a
flat layout anything started from the repo root (`python -c`, `python -m pytest`)
imports the source tree, not the installed package: tests pass even when the wheel
lacks a file. With `src/`, code must be installed to import. PyPA's
[src vs flat](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
discussion picks no side; pytest's
[good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html)
"strongly" suggest src. [Exercise](exercises.md) 7 breaks a flat wheel.

## Namespace packages

### `layout/namespace`

`git diff main..origin/layout/namespace`

The import path becomes `tkc.packdemo`: `src/tkc/packdemo/...` with **no**
`src/tkc/__init__.py`. The distribution name and the entry-point group
(`tkc_packdemo.formatters`) stay the same.

```diff
 [project.scripts]
-packdemo = "tkc_packdemo.cli:main"
+packdemo = "tkc.packdemo.cli:main"

 [project.entry-points."tkc_packdemo.formatters"]
-plain = "tkc_packdemo.formatters:plain"
-json = "tkc_packdemo.formatters:json"
+plain = "tkc.packdemo.formatters:plain"
+json = "tkc.packdemo.formatters:json"

 [tool.hatch.build.hooks.vcs]
-version-file = "src/tkc_packdemo/_version.py"
+version-file = "src/tkc/packdemo/_version.py"

 [tool.hatch.build.targets.wheel]
-packages = ["src/tkc_packdemo"]
+packages = ["src/tkc"]

 [tool.ruff]
-exclude = ["src/tkc_packdemo/_version.py"]  # generated
+exclude = ["src/tkc/packdemo/_version.py"]  # generated
...
 [tool.mypy]
 files = ["src", "tests"]
+mypy_path = "src"
+explicit_package_bases = true
```

mypy needs both keys: with no `src/tkc/__init__.py` it can't derive module names
from directories, so it names them relative to `src`.

A directory on `sys.path` with no `__init__.py` is a
[PEP 420](https://peps.python.org/pep-0420/) implicit namespace package: Python
merges every `tkc/` it finds into one `tkc` namespace. So `tkc-packdemo` ships `tkc/packdemo/`, another distribution ships
`tkc/otherdemo/`, and both import. The built wheel has no `tkc/__init__.py`. If any one of them ships `tkc/__init__.py`, `tkc` becomes a regular
package, the merge stops, and installers overwrite each other's copy. Nobody owns
the namespace directory. See PyPA's
[namespace packages guide](https://packaging.python.org/en/latest/guides/packaging-namespace-packages/).

In the wild: Salt extensions are separately versioned packages imported as
`saltext.<name>` (`saltext.vault` from the `saltext-vault` repo)
([Salt docs](https://docs.saltproject.io/en/master/topics/development/salt_extensions.html)).

Exercise 8 adds a second distribution into `tkc`.

## Workspaces

### `layout/workspace`

`git diff main..origin/layout/workspace`

Two packages, one lock:

```text
pyproject.toml          # virtual root: no [build-system], no [project]
uv.lock                 # one lock for both members
packages/core/          # tkc-packdemo-core: core, data, formatters + their entry points
packages/cli/           # tkc-packdemo-cli: CLI, `packdemo` script, `color` extra
```

The root holds the workspace, shared groups, and tool config:

```toml
# pyproject.toml (root), abridged
[tool.uv.workspace]
members = ["packages/*"]

[dependency-groups]
dev = ["mypy>=2.4.1", "pytest>=9.2.0", "pytest-cov>=7.1.0", "ruff>=0.17.6"]
```

Each member is a full hatchling + hatch-vcs project with its own `README.md` and
`LICENSE` copy: hatchling rejects a `readme` outside the member, and uv won't
unpack an sdist whose `LICENSE` symlinks out. The `cli` member, abridged:

```toml
# packages/cli/pyproject.toml
[project]
name = "tkc-packdemo-cli"
dynamic = ["version"]
dependencies = ["tkc-packdemo-core>=0.1.0"]

[tool.uv.sources]
tkc-packdemo-core = { workspace = true }

[tool.hatch.version]
source = "vcs"
raw-options = { root = "../.." }   # the git repo is two levels up

[tool.hatch.build.hooks.vcs]
version-file = "src/tkc_packdemo_cli/_version.py"

[tool.hatch.build.targets.wheel]
packages = ["src/tkc_packdemo_cli"]

[tool.uv]
cache-keys = [{ file = "pyproject.toml" }, { git = { commit = true, tags = true } }]
```

| Topic | Behavior |
|---|---|
| Shared lock | `uv lock` resolves all members together into one `uv.lock` ([uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/)). Members can't disagree on a dependency version. |
| `{ workspace = true }` | `cli` uses the local `core`, installed editable. Change `core`, and `cli` sees it with no reinstall. |
| Sources don't ship | `[tool.uv.sources]` is uv-only. The cli wheel says `Requires-Dist: tkc-packdemo-core>=0.1.0`, exactly the `dependencies` string. |
| hatch-vcs `root` | Resolved from the member's directory, so every member reads the repo's tags ([hatch-vcs](https://github.com/ofek/hatch-vcs)). |
| `cache-keys` | Per member: uv reads it from each member's `pyproject.toml`. |
| Build | `uv build --all-packages` builds both. Plain `uv build` at the virtual root does not build the members: with no `[build-system]` it falls back to legacy setuptools and writes `unknown-0.0.0`. |

!!! warning "Test both wheels with one glob each"
    `--with dist/*.whl` expands to `--with cli.whl core.whl`: only the first file
    is a `--with`, so uv looks for `tkc-packdemo-core` on the **index**. Today that
    fails; once someone publishes that name, it silently installs theirs.

```console
$ uv run --isolated --no-project --with dist/tkc_packdemo_core-*.whl \
    --with dist/tkc_packdemo_cli-*.whl --with pytest pytest
...
============================== 21 passed in 0.13s ==============================
```

**Pinning `cli` to `core`.** hatchling can't write the tag-derived version into
`dependencies`, so pick one:

| Specifier | Good | Bad |
|---|---|---|
| `>=0.1.0` (this branch) | Never unresolvable. | A user can pair new `cli` with old `core`; bump the bound when `cli` needs new `core` API. |
| `>=0.1.0,<0.2` | Blocks cross-minor mixing. | Breaks lockstep tags: tag `v0.2.0` without editing it and `cli` 0.2.0 rejects `core` 0.2.0. |
| `==` own version | True lockstep. | Needs a build plugin (e.g. `hatch-dependency-coversion`, alpha, untested here). |

**One tag or per-package tags.** One `v*` tag versions both members identically:
simple, but a core-only fix republishes `cli`. Per-package tags (`core-v0.3.0`)
need two settings in every member, or `core-v0.3.0` versions `cli` as 0.3.0 too:

```toml
raw-options = { root = "../..", tag_regex = "^core-v(?P<version>.+)$", git_describe_command = "git describe --dirty --tags --long --match core-v*" }
```

Dev versions stay repo-wide, and release workflows must map tag prefixes to
`uv build --package`. Start with one tag.

Exercise 9 walks the edit-without-reinstall loop.

## Static versions

### `contrast/uv-build-static`

`git diff main..origin/contrast/uv-build-static`

`uv_build`, a static version, no hatch tables or `_version.py`; `__version__`
comes from `importlib.metadata.version("tkc-packdemo")`.

```diff
 [build-system]
-requires = ["hatchling>=1.27", "hatch-vcs"]
-build-backend = "hatchling.build"
+requires = ["uv_build>=0.13.9,<0.14.0"]
+build-backend = "uv_build"

 [project]
 name = "tkc-packdemo"
-dynamic = ["version"]
+version = "0.1.0"
...
-[tool.hatch.version]
-source = "vcs"
-
-[tool.hatch.build.hooks.vcs]
-version-file = "src/tkc_packdemo/_version.py"
-
-[tool.hatch.build.targets.wheel]
-packages = ["src/tkc_packdemo"]
...
-[tool.uv]
-cache-keys = [{ file = "pyproject.toml" }, { git = { commit = true, tags = true } }]
```

The range is what `uv init` writes: the installed uv as the floor, the next minor
as the cap ([build backend](https://docs.astral.sh/uv/concepts/build-backend/)).
`uv_build` finds `src/tkc_packdemo/` on its own, data and `py.typed` included.
It accepts static metadata only. Put `dynamic = ["version"]` back and build:

```console
$ uv build
Building source distribution...
error: Failed to build `/tmp/pkgtut-static-exp`
  cause: Invalid metadata format in: pyproject.toml
  cause: TOML parse error at line 5, column 1
           |
         5 | [project]
           | ^^^^^^^^^
         missing field `version`
```

The error never mentions `dynamic`; it wants a literal version. `uv version`
edits that literal and re-syncs:

```console
$ uv version
tkc-packdemo 0.1.0
$ uv version --bump minor
tkc-packdemo 0.1.0 => 0.2.0
```

You trade the "only tags publish" safety net for one fewer dependency.
