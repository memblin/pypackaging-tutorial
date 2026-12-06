# The mental model

Most packaging confusion is not knowing which layer a tool lives at.

## Frontend, backend, installer

[PEP 517](https://peps.python.org/pep-0517/) split building into a frontend that you run and a backend that makes the artifacts; [PEP 518](https://peps.python.org/pep-0518/) added `[build-system]` so the project names its backend.

| Layer | Job | Examples |
|---|---|---|
| Frontend | What you type; creates an isolated env, calls the backend | `uv build`, `python -m build`, `pip wheel`, `hatch build`, `pdm build`, `poetry build` |
| Backend | A PEP 517 hook that produces the sdist and wheel | `hatchling.build`, `setuptools.build_meta`, `uv_build`, `poetry.core.masonry.api`, `flit_core.buildapi`, `pdm.backend` |
| Installer | Unpacks a wheel into an environment | `pip`, `uv pip`; `uv sync`, `poetry install` and `pdm sync` install a project and its lock; `uv tool install` and `pipx` install an app into its own environment |

!!! tip "Compiled extensions"
    Compiled extensions use their own backends: `maturin` (Rust), `scikit_build_core.build` (C/C++ via CMake) and `mesonpy` (Meson, used by NumPy and SciPy).

The backend is chosen by two lines in `pyproject.toml`:

```toml
[build-system]
requires = ["hatchling>=1.27", "hatch-vcs"]
build-backend = "hatchling.build"
```

## sdist vs wheel

An sdist ([source distribution format](https://packaging.python.org/en/latest/specifications/source-distribution-format/)) is source plus metadata; building it needs a backend. A wheel ([PEP 427](https://peps.python.org/pep-0427/), [binary distribution format](https://packaging.python.org/en/latest/specifications/binary-distribution-format/)) is a zip that installs by unpacking. Installers prefer wheels: a wheel install never runs build code, so it is fast and deterministic. An sdist install runs the backend on your machine, which needs the build requirements and possibly a compiler. Output from this repo at tag `v0.1.0`:

```console
$ uv build
$ unzip -l dist/*.whl
  Length      Date    Time    Name
---------  ---------- -----   ----
       73  02-02-2020 00:00   tkc_packdemo/__init__.py
      520  02-02-2020 00:00   tkc_packdemo/_version.py
...
       41  02-02-2020 00:00   tkc_packdemo/data/units.json
     2176  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/METADATA
       87  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/WHEEL
      152  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/entry_points.txt
    11358  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/licenses/LICENSE
      977  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/RECORD
$ tar tzf dist/*.tar.gz
tkc_packdemo-0.1.0/.python-version
tkc_packdemo-0.1.0/CONTRIBUTING.md
tkc_packdemo-0.1.0/uv.lock
tkc_packdemo-0.1.0/zensical.toml
...
tkc_packdemo-0.1.0/docs/alternatives.md
...
tkc_packdemo-0.1.0/docs/type-checkers.md
tkc_packdemo-0.1.0/docs/appendix/...
tkc_packdemo-0.1.0/src/tkc_packdemo/__init__.py
tkc_packdemo-0.1.0/src/tkc_packdemo/_version.py
tkc_packdemo-0.1.0/src/tkc_packdemo/cli.py
tkc_packdemo-0.1.0/src/tkc_packdemo/core.py
tkc_packdemo-0.1.0/src/tkc_packdemo/formatters.py
tkc_packdemo-0.1.0/src/tkc_packdemo/py.typed
tkc_packdemo-0.1.0/src/tkc_packdemo/data/units.json
tkc_packdemo-0.1.0/tests/test_cli.py
tkc_packdemo-0.1.0/tests/test_core.py
tkc_packdemo-0.1.0/tests/test_formatters.py
tkc_packdemo-0.1.0/.gitignore
tkc_packdemo-0.1.0/LICENSE
tkc_packdemo-0.1.0/README.md
tkc_packdemo-0.1.0/pyproject.toml
tkc_packdemo-0.1.0/PKG-INFO
```

(Timestamps are hatchling's reproducible-build default. Lists trimmed with `...`.)

The sdist also carries `tests/`, `docs/`, `uv.lock` and `zensical.toml`; the wheel carries only the package. `_version.py` is generated at build time by the hatch-vcs hook, in both.

| | sdist | wheel |
|---|---|---|
| Layout | Repo tree: `src/`, `tests/`, `docs/`, `pyproject.toml` | Installed layout: `tkc_packdemo/` (no `src/`), `*.dist-info/` |
| `tests/` | Included | Absent |
| Entry points | Declared in `pyproject.toml` (`[project.scripts]`, `[project.entry-points]`) | Rendered into `entry_points.txt` ([spec](https://packaging.python.org/en/latest/specifications/entry-points/)) |
| Needs a backend to install | Yes | No |

!!! note "Gotcha"
    The wheel has no `src/` directory: `src/` is a repo layout choice, not part of the installed package. Layouts are covered in [Layouts](layouts.md).

## Distribution name vs import name

The distribution name is what you `pip install`; the import name is what you `import`. They are independent, though most projects keep them aligned.

| | This repo | Rule |
|---|---|---|
| Distribution | `tkc-packdemo` | Compared after normalization: runs of `-`, `_`, `.` collapse to `-`, lowercased ([names and normalization](https://packaging.python.org/en/latest/specifications/name-normalization/)) |
| Import | `tkc_packdemo` | Must be a valid identifier, so no hyphens |
| Wheel file | `tkc_packdemo-0.1.0-...whl` | Dashes become underscores in filenames |

## Extras vs dependency groups

Both are named lists of packages to install beyond the required `dependencies`
in `[project]`. You choose the names; nothing is predefined except that uv
installs a group named `dev` by default.

- **An extra** is an optional *feature* of your package. `tkc-packdemo[color]` is
  not a separate package: it is the same `tkc-packdemo` wheel, plus an
  instruction to also install the `color` list (here, `rich`). The code has to
  work without it, which is why `cli.py` falls back to plain `print` when `rich`
  is missing.
- **A dependency group** is tooling for people *working on* the project: tests,
  linters, docs. Groups never leave the repo, so users never see them.

| | Extras | Dependency groups |
|---|---|---|
| Table | `[project.optional-dependencies]` | `[dependency-groups]` |
| Standard | [Core metadata](https://packaging.python.org/en/latest/specifications/core-metadata/) | [PEP 735](https://peps.python.org/pep-0735/) |
| Ships in the wheel | Yes (`Provides-Extra`, `Requires-Dist`) | Never |
| Audience | Users who want the feature | Developers: `dev`, `docs` |
| Add one | `uv add --optional color rich` | `uv add --dev pytest`, `uv add --group docs zensical` |
| Install | `pip install "tkc-packdemo[color]"` | `uv sync` (`dev` only), `uv sync --group docs`, `pip install --group dev` (pip 25.1+) |

Verify against the wheel above:

```console
$ unzip -p dist/*.whl '*/METADATA' | grep -E 'Provides-Extra|Requires-Dist'
Provides-Extra: color
Requires-Dist: rich>=15.0.0; extra == 'color'
```

No `pytest`, `ruff`, or `zensical` appears: those live in groups.
