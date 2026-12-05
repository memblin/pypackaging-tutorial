# Layouts

Each variant is a permanent branch; its diff from `main` is the lesson.

```console
$ git switch layout/flat        # or any branch below
$ git diff main..layout/flat
```

| Branch | Import path | Use it when |
|---|---|---|
| `main` | `tkc_packdemo` under `src/` | Default for anything you ship. |
| `layout/flat` | `tkc_packdemo` at the repo root | Reading existing projects; scripts you never package. |
| `layout/namespace` | `tkc.packdemo` | Several distributions share one import prefix. |
| `layout/workspace` | `tkc_packdemo_core`, `tkc_packdemo_cli` | Several packages, one repo, released together. |
| `contrast/uv-build-static` | `tkc_packdemo` under `src/` | Static version, no backend plugins. |

## src vs flat

### `layout/flat`

`git diff main..layout/flat`

The package moves from `src/tkc_packdemo/` to `tkc_packdemo/`; three paths follow:

<!-- TODO after Task 12: verify against branch -->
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
```

**Shadowing.** Python puts the current (or script) directory first on
`sys.path`. In a flat layout, anything started from the repo root (`python -c`,
`python -m pytest`, a REPL) imports the source directory, not the installed
package, so tests pass even when the wheel is missing a file. With `src/`, the
root has no importable package; code must be installed to import. PyPA's
[src vs flat](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
discussion picks no side: src "helps prevent accidental usage of the
in-development copy of the code", at the cost that nothing runs uninstalled. pytest's
[good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html)
"strongly" suggest src. Exercise 7 in [Exercises](exercises.md) breaks a flat
wheel and shows which test run notices.

## Namespace packages

### `layout/namespace`

`git diff main..layout/namespace`

The import path becomes `tkc.packdemo`: `src/tkc/packdemo/...` with **no**
`src/tkc/__init__.py`. The distribution name stays `tkc-packdemo`.

<!-- TODO after Task 12: verify against branch -->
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
```

A directory on `sys.path` with no `__init__.py` is a
[PEP 420](https://peps.python.org/pep-0420/) implicit namespace package: Python
merges every `tkc/` it finds into one `tkc` namespace. So `tkc-packdemo`
can ship `tkc/packdemo/` and another distribution can ship `tkc/otherdemo/`, and
both import. If any one of them ships `tkc/__init__.py`, `tkc` becomes a regular
package, the merge stops, and installers overwrite each other's copy. Nobody owns
the namespace directory. See PyPA's
[namespace packages guide](https://packaging.python.org/en/latest/guides/packaging-namespace-packages/).

Real-world example: Salt extensions are separately versioned packages imported as
`saltext.<name>` (`saltext.vault` comes from the `saltext-vault` repo) and
installed with `salt-pip`
([Salt docs](https://docs.saltproject.io/en/master/topics/development/salt_extensions.html)).

Exercise 8 adds a second distribution into `tkc`.

## Workspaces

### `layout/workspace`

`git diff main..layout/workspace`

Two packages in one repo, one lock:

```text
pyproject.toml              # virtual root: no [build-system], never built
uv.lock                     # one lock for every member
packages/core/pyproject.toml  -> tkc-packdemo-core (tkc_packdemo_core: core, data, formatters)
packages/cli/pyproject.toml   -> tkc-packdemo-cli  (tkc_packdemo_cli: CLI, script, entry points)
```

The root holds the workspace, the `dev` group, and tool config:

<!-- TODO after Task 12: verify against branch -->
```toml
# pyproject.toml (root)
[tool.uv.workspace]
members = ["packages/*"]
```

Each member is a hatchling + hatch-vcs project. The `cli` member:

<!-- TODO after Task 12: verify against branch -->
```toml
# packages/cli/pyproject.toml
[project]
dependencies = ["tkc-packdemo-core"]

[tool.uv.sources]
tkc-packdemo-core = { workspace = true }

[tool.hatch.version]
source = "vcs"
raw-options = { root = "../.." }   # the git repo is two levels up

[tool.hatch.build.hooks.vcs]
version-file = "src/tkc_packdemo_cli/_version.py"

[tool.hatch.build.targets.wheel]
packages = ["src/tkc_packdemo_cli"]
```

What to know:

| Topic | Behavior |
|---|---|
| Shared lock | `uv lock` resolves all members together into one `uv.lock` ([uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/)). Members can't disagree on a dependency version. |
| `{ workspace = true }` | `cli` uses the local `core`, installed editable. Change `core`, and `cli` sees it with no reinstall. |
| Sources don't ship | `[tool.uv.sources]` is uv-only and is dropped at build time. The wheel's `Requires-Dist` is the plain string in `dependencies`. `uv build --no-sources` checks the build without the workspace. |
| hatch-vcs `root` | Members live below the repo root, so set `root` to the repo root through `raw-options` ([hatch-vcs](https://github.com/ofek/hatch-vcs)). |
| Build all | `uv build --all-packages` builds every member into `dist/`. |
| Pinning members | With dynamic versions you can't write `core==<this version>` statically. Give `cli` a range on `core` (for example `>=0.1`) and release them together. |
| One tag vs per-package tags | One `v*` tag versions every member identically: simple, but every release ships every member. Per-package tags (`core-v0.2.0`) need a `tag-pattern` per member and a release workflow per package. Start with one tag. |

Exercise 9 walks the edit-without-reinstall loop and the `Requires-Dist`.

## Static versions

### `contrast/uv-build-static`

`git diff main..contrast/uv-build-static`

The backend becomes `uv_build`, the version becomes static, and the hatch tables
and `_version.py` hook go away. `__version__` comes from
`importlib.metadata.version("tkc-packdemo")`.

<!-- TODO after Task 12: verify against branch -->
```diff
 [build-system]
-requires = ["hatchling>=1.27", "hatch-vcs"]
-build-backend = "hatchling.build"
+requires = ["uv_build>=0.13.13,<0.14"]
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
```

`uv_build` is the default backend for `uv init`; it finds `src/<name>/` on its own,
so no wheel config is needed. The upper bound is deliberate: uv's docs pin it
to the current minor ([build backend](https://docs.astral.sh/uv/concepts/build-backend/)).
It accepts static metadata only. Put `dynamic = ["version"]` back and build:

<!-- TODO after Task 12: verify against branch -->

```console
$ uv build
Building source distribution...
Error: Invalid metadata format in: pyproject.toml

Caused by:
    TOML parse error at line 5, column 1
      |
    5 | [project]
      | ^^^^^^^^^
    missing field `version`
...
```

The error doesn't mention `dynamic`; it means "I need a literal version." With a
static version, uv bumps it for you, editing `pyproject.toml` and re-syncing:

```console
$ uv version --bump minor
...
tkc-packdemo 0.1.0 => 0.2.0
```

You trade the "only tags publish" safety net for one fewer dependency. Exercise 10
runs both commands.
