# Exercises

Thirteen exercises that run in order from one clone. Setup and exercises 1–4 are the core path; stop there if you're short on time. Exercise 12 needs the [ephemeral pypiron](appendix/ephemeral-pypiron.md) container.

## Setup

Run once. Every exercise starts in `pkgtut-ex` and ends with a clean tree. Scratch directories and `wheels/` sit beside it. Outputs are from real runs, trimmed at `...`; hashes, dates and timings will differ.

```sh
REPO=<url-of-this-repo>    # for a local path, use file://$PWD/... so --depth works
git clone "$REPO" pkgtut-ex && cd pkgtut-ex
git switch --detach v0.1.0
```

## 1. Anatomy

**Goal.** Know what's in a wheel and an sdist.

**Do.** Build on the tag and keep the artifacts for later exercises.

```sh
rm -rf dist && uv build
unzip -l dist/*.whl
tar tzf dist/*.tar.gz | grep -E 'tests/|_version|PKG-INFO'
unzip -l dist/*.whl | grep -E 'docs/|zensical|tests/'
mkdir -p ../wheels && cp dist/* ../wheels/
```

```text
Successfully built dist/tkc_packdemo-0.1.0.tar.gz
Successfully built dist/tkc_packdemo-0.1.0-py3-none-any.whl
...
tkc_packdemo/_version.py
tkc_packdemo/data/units.json
tkc_packdemo-0.1.0.dist-info/METADATA
tkc_packdemo-0.1.0.dist-info/entry_points.txt
tkc_packdemo-0.1.0.dist-info/licenses/LICENSE
tkc_packdemo-0.1.0.dist-info/RECORD
...
```

**Expect.** The wheel has 12 files: the package, `data/units.json`, and `.dist-info/`. `METADATA` is the core metadata, `RECORD` hashes every file, `entry_points.txt` holds `packdemo` and the formatters, `licenses/` holds `LICENSE`, and `_version.py` is generated at build. The sdist adds `tests/`, `docs/`, `zensical.toml`, `uv.lock` and `PKG-INFO`. The last `grep` prints nothing: `docs/`, `zensical.toml` and `tests/` are not in the wheel.

!!! tip "Why it matters"
    The wheel is what gets installed: the files `packages` selects. The sdist is a source archive to rebuild from, so it carries tests.

## 2. Tag-driven versions

**Goal.** See where the version comes from.

**Do.**

```sh
rm -rf dist && uv build 2>&1 | tail -1
git -c user.name=t -c user.email=t@example.com commit --allow-empty -m wip
rm -rf dist && uv build 2>&1 | tail -1
echo "# x" >> README.md
rm -rf dist && uv build 2>&1 | tail -1
git checkout -- README.md && git reset --hard v0.1.0 && rm -rf dist
```

```text
Successfully built dist/tkc_packdemo-0.1.0-py3-none-any.whl
Successfully built dist/tkc_packdemo-0.1.1.dev1+gfd8b6401d-py3-none-any.whl
Successfully built dist/tkc_packdemo-0.1.1.dev1+gfd8b6401d.d20261205-py3-none-any.whl
```

**Expect.** On the tag: `0.1.0`. One commit later: `0.1.1.dev1+g<sha>` (one commit past the tag, next patch, commit as a PEP 440 local version). A dirty tree appends `.d<date>`. The last line restores the tag.

!!! tip "Why it matters"
    No file stores the version. A tag is the release; any other build is visibly not one.

## 3. Break CI on purpose

**Goal.** Reproduce the shallow-clone trap.

**Do.** Clone the original again, shallowly:

```sh
git clone --depth 1 --no-tags "$REPO" ../shallow && cd ../shallow
git tag                       # prints nothing: no tags
uv build 2>&1 | tail -1       # wrong version, and no error
git fetch --unshallow --tags && git tag
rm -rf dist && uv build 2>&1 | tail -1
cd ../pkgtut-ex
```

```text
Successfully built dist/tkc_packdemo-0.1.dev1+g0cbcd0bc2-py3-none-any.whl
v0.1.0
Successfully built dist/tkc_packdemo-0.1.0-py3-none-any.whl
```

**Expect.** The shallow clone prints no tags, so the version is `0.1.dev1+g<sha>`: no error, just wrong. After a full fetch it is `0.1.0` when the tag is on your commit, or `0.1.<n>.dev<k>` past it. The sample output above had the tag on `main`'s tip; the sha will differ.

!!! tip "Why it matters"
    This is why the workflows set `fetch-depth: 0`. A shallow release job publishes a wrong version silently.

## 4. Run without installing

**Goal.** Run a wheel without installing it.

**Do.**

```sh
uvx --from ../wheels/tkc_packdemo-0.1.0-py3-none-any.whl packdemo --version
uvx --from ../wheels/tkc_packdemo-0.1.0-py3-none-any.whl packdemo 1h30m
uv tool list
```

```text
Installed 1 package in 31ms
packdemo 0.1.0
1h30m = 5400s
```

**Expect.** `uv tool list` does not list `packdemo`: `uvx` used a cached throwaway environment.

!!! tip "Why it matters"
    It tests the artifact, not the source tree.

## 5. Extras vs groups

**Goal.** Tell what ships from what does not.

**Do.**

```sh
W=../wheels/tkc_packdemo-0.1.0-py3-none-any.whl
uv run --isolated --no-project --with $W python -c "import rich"   # fails on purpose
uv run --isolated --no-project --with "tkc-packdemo[color] @ $W" python -c "import rich; print('ok')"
unzip -p $W '*/METADATA' | grep -E '^(Provides-Extra|Requires-Dist)'
unzip -p $W '*/METADATA' | grep -ciE 'pytest|ruff|ty>='
```

```text
Traceback (most recent call last):
...
ModuleNotFoundError: No module named 'rich'
ok
Provides-Extra: color
Requires-Dist: rich>=15.0.0; extra == 'color'
0
```

**Expect.** `rich` appears only with `[color]`. The `dev` group is absent from `METADATA`.

!!! tip "Why it matters"
    Extras are public interface. Groups are for contributors and never ship.

## 6. Entry-point plugins

**Goal.** Extend `packdemo` from a separate package.

**Do.** Create `../packdemo-yaml` and build it:

```sh
mkdir -p ../packdemo-yaml/src/packdemo_yaml && cd ../packdemo-yaml
cat > pyproject.toml <<'EOF'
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
EOF
cat > src/packdemo_yaml/__init__.py <<'EOF'
def fmt(text: str, seconds: int) -> str:
    return f"input: {text}\nseconds: {seconds}"
EOF
uv build
W=../wheels/tkc_packdemo-0.1.0-py3-none-any.whl
uv run --isolated --no-project --with $W packdemo --help | grep -A1 '^  --format'
uv run --isolated --no-project --with $W --with ./dist/packdemo_yaml-0.1.0-py3-none-any.whl packdemo --format yaml 1h30m
cd ../pkgtut-ex
```

```text
  --format {json,plain}
                        output format
...
input: 1h30m
seconds: 5400
```

**Expect.** With both installed, `--format` accepts `{json,plain,yaml}` and `yaml` prints. `packdemo` never imports `packdemo_yaml`.

!!! tip "Why it matters"
    Entry points are how plugin ecosystems (pytest, for one) discover code. The group name is the contract.

## 7. src earns its keep

**Goal.** See a packaging bug hide in flat and surface in src.

**Do.** On `layout/flat`, exclude the data directory from the wheel, then test the source tree and the wheel:

```sh
git switch layout/flat
sed -i 's|^packages = \["tkc_packdemo"\]|&\nexclude = ["tkc_packdemo/data"]|' pyproject.toml
rm -rf dist && uv build 2>&1 | tail -1
unzip -l dist/*.whl | grep -c units.json
uv run pytest -q    # passes: editable install
uv run --isolated --no-project --with dist/*.whl --with pytest pytest -q 2>&1 | tail -1             # fails on purpose
uv run --isolated --no-project --with dist/*.whl --with pytest python -m pytest -q 2>&1 | tail -1   # false green
git checkout -- . && git clean -fdxq
```

```text
0
21 passed in 0.12s
17 failed, 4 passed in 0.99s
21 passed in 0.09s
```

Repeat the break on `main`, where the package lives under `src/`:

```sh
git switch main
sed -i 's|^packages = \["src/tkc_packdemo"\]|&\nexclude = ["src/tkc_packdemo/data"]|' pyproject.toml
rm -rf dist && uv build 2>&1 | tail -1
uv run --isolated --no-project --with dist/*.whl --with pytest python -m pytest -q 2>&1 | tail -1   # fails on purpose
git checkout -- . && git clean -fdxq
```

```text
17 failed, 4 passed in 1.01s
```

**Expect.** The wheel lacks `units.json`; `uv run pytest` (editable install) passes anyway. Against the wheel, `pytest` fails on both layouts. But `python -m pytest` puts the current directory on `sys.path`, so on flat it imports the checkout, not the wheel: a false green. On src the package isn't importable from the repo root, so tests must use an installed copy, and the missing file fails.

!!! tip "Why it matters"
    Tests must run against what you ship. src makes that the only option.

## 8. Namespace packages

**Goal.** Two distributions, one `tkc` namespace.

**Do.** Build the namespace variant, then a second distribution, `tkc-otherdemo`, with **no** `tkc/__init__.py`:

```sh
git switch layout/namespace
rm -rf dist && uv build 2>&1 | tail -1
mkdir -p ../tkc-otherdemo/src/tkc/otherdemo && cd ../tkc-otherdemo
cat > pyproject.toml <<'EOF'
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "tkc-otherdemo"
version = "0.1.0"
requires-python = ">=3.11"

[tool.hatch.build.targets.wheel]
packages = ["src/tkc"]
EOF
cat > src/tkc/otherdemo/__init__.py <<'EOF'
def hello() -> str:
    return "hello from tkc.otherdemo"
EOF
uv build 2>&1 | tail -1
cd ../pkgtut-ex
uv run --isolated --no-project --with dist/*.whl --with ../tkc-otherdemo/dist/*.whl python -c "
import tkc, tkc.packdemo, tkc.otherdemo
print(tkc.__path__)
print(tkc.__file__)
print(tkc.otherdemo.hello())"
uv run --isolated --no-project --with ../tkc-otherdemo/dist/*.whl python -c "import tkc.packdemo" 2>&1 | tail -1   # fails on purpose
git checkout -- . && git clean -fdxq
```

```text
_NamespacePath(['.../site-packages/tkc'])
None
hello from tkc.otherdemo
ModuleNotFoundError: No module named 'tkc.packdemo'
```

**Expect.** Both import. `tkc` has no `__file__` (`None`); its `__path__` is a `_NamespacePath`. With only `tkc-otherdemo` installed, `tkc.packdemo` is missing.

!!! tip "Why it matters"
    PEP 420 namespaces need one rule: nobody ships `tkc/__init__.py`.

## 9. Workspace

**Goal.** Edit one member, see another change, ship both.

**Do.**

```sh
git switch layout/workspace
uv sync
uv run packdemo 1h30m
sed -i 's/{text} = {seconds}s/{text} -> {seconds}s/' packages/core/src/tkc_packdemo_core/formatters.py
uv run packdemo 1h30m
rm -rf dist && uv build --all-packages 2>&1 | tail -4
unzip -p dist/tkc_packdemo_cli-*.whl '*/METADATA' | grep -E '^(Name|Requires-Dist)'
git checkout -- . && git clean -fdxq
```

```text
1h30m = 5400s
1h30m -> 5400s
...
Name: tkc-packdemo-cli
Requires-Dist: tkc-packdemo-core>=0.1.0
Requires-Dist: rich>=15.0.0; extra == 'color'
```

**Expect.** The edit shows up with no reinstall: members are editable. `dist/` holds a wheel and sdist per member, one shared version. The `cli` wheel declares plain `tkc-packdemo-core>=0.1.0`; the `[tool.uv.sources]` link doesn't leak.

!!! tip "Why it matters"
    `tool.uv.sources` is a uv development convenience, not a standard. Index consumers resolve `core` from the index.

## 10. Static-version contrast

**Goal.** See what a static-version backend requires.

**Do.**

```sh
git switch contrast/uv-build-static
sed -i 's/^version = "0.1.0"/dynamic = ["version"]/' pyproject.toml
uv build 2>&1 | tail -9    # fails on purpose
git checkout -- pyproject.toml
uv version --bump minor
git checkout -- . && git clean -fdxq
```

```text
error: Failed to build `/.../pkgtut-ex`
  cause: Invalid metadata format in: pyproject.toml
  cause: TOML parse error at line 5, column 1
  ...
         missing field `version`
tkc-packdemo 0.1.0 => 0.2.0
```

**Expect.** `uv_build` has no dynamic version, so `version` is mandatory. `uv version --bump` edits one line each in `pyproject.toml` and `uv.lock`; `git checkout` reverts both.

!!! tip "Why it matters"
    Static versions are simpler. You trade tags for a version-bump commit.

## 11. Swap the type checker

**Goal.** Compare ty and mypy on the same code.

**Do.**

```sh
git switch main
time uv run ty check
uv add --dev mypy
time uv run mypy --strict src tests    # fails on purpose: rich is not installed
uv sync --extra color && uv run mypy --strict src tests
git checkout -- . && git clean -fdxq && uv sync
```

```text
All checks passed!                                  # 0.11 s
src/tkc_packdemo/cli.py:12: error: Cannot find implementation or library stub for module named "rich"  [import-not-found]
Found 1 error in 1 file (checked 8 source files)    # 4.6 s cold
Success: no issues found in 8 source files
```

**Expect.** ty is about 40 times faster than a cold mypy run. mypy flags `rich`: it isn't installed in the dev environment, and `allowed-unresolved-imports` is ty's setting, so mypy ignores it. Installing the extra clears it. Not like for like: mypy ran `strict`, ty has no strict mode (ruff's `ANN` rules enforce annotations instead).

!!! tip "Why it matters"
    The checker is a dev dependency; swapping it touches no shipped metadata.

## 12. Publish and consume

*([Set up an ephemeral pypiron repo for testing.](appendix/ephemeral-pypiron.md))*

**Goal.** Publish to an index and install from it.

!!! warning "Rename first"
    Names are global on a shared index (PyPI, TestPyPI, a team index). Rename the distribution, e.g. `tkc-packdemo-<yourhandle>`, before publishing there. The ephemeral index doesn't need it.

**Do.** With pypiron running and the appendix's `UV_PUBLISH_*` variables exported:

```sh
git switch --detach v0.1.0
rm -rf dist && uv build 2>&1 | tail -1
uv publish
uv publish
```

```text
Publishing 2 files to http://127.0.0.1:8080/legacy/
Uploading tkc_packdemo-0.1.0-py3-none-any.whl (9.1KiB)
Uploading tkc_packdemo-0.1.0.tar.gz (89.3KiB)
error: Failed to publish `dist/tkc_packdemo-0.1.0-py3-none-any.whl` to `http://127.0.0.1:8080/legacy/`
  cause: Server returned status code 409 Conflict. Server says: File already exists: tkc_packdemo-0.1.0-py3-none-any.whl
```

Commit past the tag and publish the dev build:

```sh
git -c user.name=t -c user.email=t@example.com commit --allow-empty -m wip
rm -rf dist && uv build 2>&1 | tail -1
uv publish
git reset --hard v0.1.0 && rm -rf dist
```

```text
Successfully built dist/tkc_packdemo-0.1.1.dev1+gd7302ca2e-py3-none-any.whl
Uploading tkc_packdemo-0.1.1.dev1+gd7302ca2e-py3-none-any.whl (9.3KiB)
Uploading tkc_packdemo-0.1.1.dev1+gd7302ca2e.tar.gz (89.3KiB)
```

Consume it from a scratch project. `default = true` replaces PyPI, so the proxy must serve `rich`:

```sh
mkdir ../consumer && cd ../consumer && uv init --bare --name consumer
cat >> pyproject.toml <<'EOF'

[[tool.uv.index]]
name = "local"
url = "http://127.0.0.1:8080/simple/"
default = true
EOF
uv add tkc-packdemo
uv run packdemo --version
uv add "tkc-packdemo[color]"
uv tree
uvx --index-url http://127.0.0.1:8080/simple/ --from tkc-packdemo packdemo --version
cd ../pkgtut-ex
```

```text
 + tkc-packdemo==0.1.0
packdemo 0.1.0
 + markdown-it-py==4.3.0
 + mdurl==0.1.2
 + pygments==2.21.0
 + rich==15.0.0
consumer v0.1.0
└── tkc-packdemo[color] v0.1.0
    └── rich v15.0.0 (extra: color)
        ...
packdemo 0.1.0
```

**Expect.** The second upload fails with `409 Conflict`: pypiron never replaces a file. The dev version is accepted, local suffix included, yet `uv add` picks `0.1.0` (pre-releases are skipped). `rich` and its dependencies come through the proxy; `uv.lock` records them with `source = { registry = "http://127.0.0.1:8080/simple/" }`. Reads here are anonymous. For an index with credentials, set `UV_INDEX_LOCAL_USERNAME` and `UV_INDEX_LOCAL_PASSWORD` (`LOCAL` is the index `name`, upper-cased).

!!! tip "Why it matters"
    Published files are immutable, so every release needs a new version; tag-derived versions give you that.

!!! note "Publishing elsewhere"
    The same flow works elsewhere. PyPI and TestPyPI take an API token with username `__token__` (TestPyPI: `--publish-url https://test.pypi.org/legacy/`).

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
