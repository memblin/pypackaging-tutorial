# Exercises

Thirteen exercises, about 60 to 75 minutes. Exercises 1 to 5 reuse the wheel from 1. Exercise 12 needs the [ephemeral pypiron](appendix/ephemeral-pypiron.md) container.

Work in a scratch clone. Outputs are from real runs, trimmed at `...`; hashes, dates and timings will differ.

```console
$ git clone <path-or-url-of-this-repo> /tmp/ex && cd /tmp/ex
$ git checkout v0.1.0
```

## 1. Anatomy

**Goal.** Know what's in a wheel and an sdist.

**Do.**

```console
$ uv build
Successfully built dist/tkc_packdemo-0.1.0.tar.gz
Successfully built dist/tkc_packdemo-0.1.0-py3-none-any.whl
$ unzip -l dist/*.whl
...
tkc_packdemo/_version.py
tkc_packdemo/data/units.json
tkc_packdemo-0.1.0.dist-info/METADATA
tkc_packdemo-0.1.0.dist-info/entry_points.txt
tkc_packdemo-0.1.0.dist-info/licenses/LICENSE
tkc_packdemo-0.1.0.dist-info/RECORD
...
$ tar tzf dist/*.tar.gz | grep -E 'tests/|_version|PKG-INFO'
```

**Expect.** The wheel has 12 files: the package, `data/units.json`, and `.dist-info/`. `METADATA` is the core metadata, `RECORD` hashes every file, `entry_points.txt` holds `packdemo` and the formatters, `licenses/` holds `LICENSE`, and `_version.py` is generated at build. The sdist adds `tests/`, `docs/`, `uv.lock` and `PKG-INFO`.

!!! tip "Why it matters"
    The wheel is what gets installed: the files `packages` selects. The sdist is a source archive to rebuild from, so it carries tests.

## 2. Tag-driven versions

**Goal.** See where the version comes from.

**Do.** From the `v0.1.0` checkout:

```console
$ uv build 2>&1 | tail -1
Successfully built dist/tkc_packdemo-0.1.0-py3-none-any.whl
$ git commit --allow-empty -m wip && rm -rf dist && uv build 2>&1 | tail -1
Successfully built dist/tkc_packdemo-0.1.1.dev1+gb7fc9b8a4-py3-none-any.whl
$ echo "# x" >> README.md && rm -rf dist && uv build 2>&1 | tail -1
Successfully built dist/tkc_packdemo-0.1.1.dev1+gb7fc9b8a4.d20261205-py3-none-any.whl
```

**Expect.** On the tag: `0.1.0`. One commit later: `0.1.1.dev1+g<sha>` (one commit past the tag, next patch, commit as a PEP 440 local version). A dirty tree appends `.d<date>`.

!!! tip "Why it matters"
    No file stores the version. A tag is the release; any other build is visibly not one. Run `git checkout README.md` to undo the edit.

## 3. Break CI on purpose

**Goal.** Reproduce the shallow-clone trap.

**Do.**

```console
$ git clone --depth 1 file://$PWD /tmp/ex-shallow && cd /tmp/ex-shallow
$ git tag
$ uv build 2>&1 | tail -1
Successfully built dist/tkc_packdemo-0.1.dev1+gcfe61c037-py3-none-any.whl
$ git fetch --unshallow --tags && git tag
v0.1.0
$ rm -rf dist && uv build 2>&1 | tail -1
Successfully built dist/tkc_packdemo-0.1.1.dev3+gcfe61c037-py3-none-any.whl
```

**Expect.** The shallow clone has no tags, so the version is `0.1.dev1+g<sha>`: no error, just wrong. A full fetch restores `0.1.1.dev3`.

!!! tip "Why it matters"
    This is why the workflows set `fetch-depth: 0`. A shallow release job publishes a wrong version silently.

## 4. Run without installing

**Goal.** Run a wheel without installing it.

**Do.** Back in the first clone:

```console
$ uvx --from ./dist/tkc_packdemo-0.1.0-py3-none-any.whl packdemo --version
Installed 1 package in 31ms
packdemo 0.1.0
$ uvx --from ./dist/tkc_packdemo-0.1.0-py3-none-any.whl packdemo 1h30m
1h30m = 5400s
```

**Expect.** Nothing stays installed (`uv tool list`: `No tools installed`).

!!! tip "Why it matters"
    It tests the artifact, not the source tree.

## 5. Extras vs groups

**Goal.** Tell what ships from what does not.

**Do.**

```console
$ W=./dist/tkc_packdemo-0.1.0-py3-none-any.whl
$ uv run --isolated --no-project --with $W python -c "import rich"
ModuleNotFoundError: No module named 'rich'
$ uv run --isolated --no-project --with "tkc-packdemo[color] @ $W" python -c "import rich; print('ok')"
ok
$ unzip -p $W '*/METADATA' | grep -E '^(Provides-Extra|Requires-Dist)'
Provides-Extra: color
Requires-Dist: rich>=15.0.0; extra == 'color'
$ unzip -p $W '*/METADATA' | grep -ciE 'pytest|mypy|ruff'
0
```

**Expect.** `rich` appears only with `[color]`. The `dev` group is absent from `METADATA`.

!!! tip "Why it matters"
    Extras are public interface. Groups are for contributors and never ship.

## 6. Entry-point plugins

**Goal.** Extend `packdemo` from a separate package.

**Do.** In a scratch directory, create `packdemo-yaml`:

```toml
# pyproject.toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "packdemo-yaml"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["tkc-packdemo"]

[project.entry-points."tkc_packdemo.formatters"]
yaml = "packdemo_yaml:fmt"
```

```python
# src/packdemo_yaml/__init__.py
def fmt(text: str, seconds: int) -> str:
    return f"input: {text}\nseconds: {seconds}"
```

```console
$ uv build
$ uv run --isolated --no-project --with <packdemo-wheel> packdemo --help | grep -A1 -e --format
  --format {json,plain}
$ uv run --isolated --no-project --with <packdemo-wheel> --with ./dist/packdemo_yaml-0.1.0-py3-none-any.whl packdemo --format yaml 1h30m
input: 1h30m
seconds: 5400
```

**Expect.** With both installed the choices become `{json,plain,yaml}`. `packdemo` never imports `packdemo_yaml`.

!!! tip "Why it matters"
    Entry points are how plugin ecosystems (pytest, for one) discover code. The group name is the contract.

## 7. src earns its keep

**Goal.** See a packaging bug hide in flat and surface in src.

**Do.** On `layout/flat`, exclude the data directory from the wheel:

```toml
[tool.hatch.build.targets.wheel]
packages = ["tkc_packdemo"]
exclude = ["tkc_packdemo/data"]
```

```console
$ uv build && unzip -l dist/*.whl | grep -c units.json
0
$ uv run pytest -q                    # source tree, editable install
21 passed in 0.10s
$ uv run --isolated --no-project --with dist/*.whl --with pytest pytest -q
17 failed, 4 passed in 0.98s
$ uv run --isolated --no-project --with dist/*.whl --with pytest python -m pytest -q
21 passed in 0.09s
```

On `main`, add `exclude = ["src/tkc_packdemo/data"]` and repeat the last two commands:

```console
$ uv run --isolated --no-project --with dist/*.whl --with pytest python -m pytest -q
17 failed, 4 passed in 1.47s
```

**Expect.** The wheel lacks `units.json`; source-tree tests pass anyway. Against the wheel, `pytest` fails on both layouts. But `python -m pytest` puts the current directory on `sys.path`, so on flat it imports the checkout, not the wheel: a false green. On src the package isn't importable from the repo root, so tests must use an installed copy, and the missing file fails.

!!! tip "Why it matters"
    Tests must run against what you ship. src makes that the only option.

## 8. Namespace packages

**Goal.** Two distributions, one `tkc` namespace.

**Do.** On `layout/namespace`, create `tkc-otherdemo` in a scratch directory with `src/tkc/otherdemo/__init__.py` (a `hello()` function, **no** `src/tkc/__init__.py`) and:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "tkc-otherdemo"
version = "0.1.0"
requires-python = ">=3.11"

[tool.hatch.build.targets.wheel]
packages = ["src/tkc"]
```

```console
$ uv build        # in both projects
$ uv run --isolated --no-project --with <packdemo-wheel> --with <otherdemo-wheel> python -c "
import tkc.packdemo, tkc.otherdemo, tkc
print(tkc.__path__)
print(tkc.otherdemo.hello())"
_NamespacePath(['.../site-packages/tkc'])
hello from tkc.otherdemo
```

**Expect.** Both import. `tkc` has no `__file__`; its `__path__` is a `_NamespacePath`.

!!! tip "Why it matters"
    PEP 420 namespaces need one rule: nobody ships `tkc/__init__.py`.

## 9. Workspace

**Goal.** Edit one member, see another change, ship both.

**Do.** On `layout/workspace`:

```console
$ uv sync
$ uv run packdemo 1h30m
1h30m = 5400s
$ sed -i 's/{text} = {seconds}s/{text} -> {seconds}s/' packages/core/src/tkc_packdemo_core/formatters.py
$ uv run packdemo 1h30m
1h30m -> 5400s
$ rm -rf dist && uv build --all-packages
...
$ unzip -p dist/tkc_packdemo_cli-*.whl '*/METADATA' | grep -E '^(Name|Requires-Dist)'
Name: tkc-packdemo-cli
Requires-Dist: tkc-packdemo-core>=0.1.0
Requires-Dist: rich>=15.0.0; extra == 'color'
```

**Expect.** The edit shows up with no reinstall: members are editable. `dist/` holds a wheel and sdist per member, one shared version. The `cli` wheel declares plain `tkc-packdemo-core>=0.1.0`; the `[tool.uv.sources]` link doesn't leak.

!!! tip "Why it matters"
    `tool.uv.sources` is a uv development convenience, not a standard. Index consumers resolve `core` from the index.

## 10. Static-version contrast

**Goal.** See what a static-version backend requires.

**Do.** On `contrast/uv-build-static`, replace `version = "0.1.0"` in `[project]` with `dynamic = ["version"]`:

```console
$ uv build
error: Failed to build `/tmp/ex`
  cause: Invalid metadata format in: pyproject.toml
  cause: TOML parse error at line 5, column 1
  ...
         missing field `version`
```

Undo that, then:

```console
$ uv version --bump minor
tkc-packdemo 0.1.0 => 0.2.0
```

**Expect.** `uv_build` has no dynamic version, so `version` is mandatory. `uv version --bump` edits one line each in `pyproject.toml` and `uv.lock`.

!!! tip "Why it matters"
    Static versions are simpler. You trade tags for a version-bump commit.

## 11. Swap the type checker

**Goal.** Compare mypy and ty on the same code.

**Do.** On `main`:

```console
$ uv run mypy
Success: no issues found in 8 source files          # 4.9 s cold, 0.4 s warm
$ uv remove --dev mypy && uv add --dev ty
$ uv run ty check
error[import-not-found]: Cannot resolve imported module `rich`
  --> src/tkc_packdemo/cli.py:12:10
...
Found 1 diagnostic                                  # 0.11 s
$ uv sync --extra color && uv run ty check
All checks passed!
```

Then replace `uv run mypy` with `uv run ty check` in both `ci.yml` files, and delete `[tool.mypy]`.

**Expect.** ty is about 40 times faster than cold mypy, 3 times than warm. It flags `rich`: not installed in the dev environment, and mypy's coded ignore doesn't silence ty. Installing the extra clears it. Not like for like: mypy runs `strict`, ty ran defaults.

!!! tip "Why it matters"
    The checker is a dev dependency; swapping it touches no shipped metadata.

## 12. Publish and consume

*([Set up an ephemeral pypiron repo for testing.](appendix/ephemeral-pypiron.md))*

**Goal.** Publish to an index and install from it.

**Rename first.** Names are global on a shared index (PyPI, TestPyPI, a team index). Rename the distribution, e.g. `tkc-packdemo-<yourhandle>`, before publishing there. The ephemeral index doesn't need it.

**Do.** With pypiron running and the appendix's `UV_PUBLISH_*` variables exported, in a clone at `v0.1.0`:

```console
$ uv build
$ uv publish
Publishing 2 files to http://127.0.0.1:8080/legacy/
Uploading tkc_packdemo-0.1.0-py3-none-any.whl (9.1KiB)
Uploading tkc_packdemo-0.1.0.tar.gz (89.0KiB)
$ uv publish
error: Failed to publish `dist/tkc_packdemo-0.1.0-py3-none-any.whl` to `http://127.0.0.1:8080/legacy/`
  cause: Server returned status code 409 Conflict. Server says: File already exists: tkc_packdemo-0.1.0-py3-none-any.whl
```

Commit past the tag and publish the dev build:

```console
$ git commit --allow-empty -m wip && rm -rf dist && uv build 2>&1 | tail -1
Successfully built dist/tkc_packdemo-0.1.1.dev1+g0b04d48ea-py3-none-any.whl
$ uv publish
Uploading tkc_packdemo-0.1.1.dev1+g0b04d48ea-py3-none-any.whl (9.3KiB)
...
```

Consume it from a scratch project. `default = true` replaces PyPI, so the proxy must serve `rich`:

```console
$ mkdir /tmp/consumer && cd /tmp/consumer && uv init --bare --name consumer
$ cat >> pyproject.toml <<'EOF'

[[tool.uv.index]]
name = "local"
url = "http://127.0.0.1:8080/simple/"
default = true
EOF
$ uv add tkc-packdemo
 + tkc-packdemo==0.1.0
$ uv run packdemo --version
packdemo 0.1.0
$ uv add "tkc-packdemo[color]"
 + markdown-it-py==4.3.0
 + mdurl==0.1.2
 + pygments==2.21.0
 + rich==15.0.0
$ uv tree
consumer v0.1.0
└── tkc-packdemo[color] v0.1.0
    └── rich v15.0.0 (extra: color)
        ...
$ uvx --index-url http://127.0.0.1:8080/simple/ --from tkc-packdemo packdemo --version
packdemo 0.1.0
```

**Expect.** The second upload fails with `409 Conflict`: pypiron never replaces a file. The dev version is accepted, local suffix included, yet `uv add` picks `0.1.0` (pre-releases are skipped). `rich` and its dependencies come through the proxy; `uv.lock` records them with `source = { registry = "http://127.0.0.1:8080/simple/" }`. Reads here are anonymous. For an index with credentials, set `UV_INDEX_LOCAL_USERNAME` and `UV_INDEX_LOCAL_PASSWORD` (`LOCAL` is the index `name`, upper-cased).

!!! tip "Why it matters"
    Published files are immutable, so every release needs a new version; tag-derived versions give you that.

Side note: the same flow works elsewhere. PyPI and TestPyPI take an API token with username `__token__` (TestPyPI: `--publish-url https://test.pypi.org/legacy/`). The Gitea registry takes a personal access token; see `.gitea/workflows/release.yml`.

## 13. Capstone

**Goal.** Convert your own `setup.py` project to this template.

**Do.** On a branch:

- [ ] Move code to `src/<package>/`, data files inside it.
- [ ] Write `[build-system]` and `[project]` with `dynamic = ["version"]`.
- [ ] Map `install_requires`, `extras_require`, `python_requires`, `entry_points` to `dependencies`, `[project.optional-dependencies]`, `requires-python`, `[project.scripts]` / `[project.entry-points]`.
- [ ] Move test and lint requirements to `[dependency-groups]`.
- [ ] Add `[tool.hatch.version] source = "vcs"`, the `vcs` build hook, and gitignore `_version.py`.
- [ ] Set `license` and `license-files`. Delete `MANIFEST.in`, `setup.cfg`, `setup.py`.
- [ ] `uv lock && uv sync`, then `uv run pytest` and `uv build`.
- [ ] Compare wheel contents with the old release; test the wheel as in exercise 7.
- [ ] Tag, rebuild, check the version.

**Expect.** The same wheel file list as before, and a version from your tag.

!!! tip "Why it matters"
    Done means an equivalent artifact, not a build that runs.
