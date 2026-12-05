# The mental model

Most packaging confusion is not knowing which layer a tool lives at.

## Frontend, backend, installer

[PEP 517](https://peps.python.org/pep-0517/) split building into a frontend that you run and a backend that makes the artifacts; [PEP 518](https://peps.python.org/pep-0518/) added `[build-system]` so the project names its backend.

| Layer | Job | Examples |
|---|---|---|
| Frontend | What you type; creates an isolated env, calls the backend | `uv build`, `python -m build`, `pip wheel` |
| Backend | A PEP 517 hook that produces the sdist and wheel | `hatchling.build`, `setuptools.build_meta`, `uv_build`, `poetry.core.masonry.api` |
| Installer | Unpacks a wheel into an environment | `uv pip`, `pip` |

The backend is chosen by two lines in `pyproject.toml`:

```toml
[build-system]
requires = ["hatchling>=1.27", "hatch-vcs"]
build-backend = "hatchling.build"
```

## sdist vs wheel

An sdist is source plus metadata; building it needs a backend. A wheel ([PEP 427](https://peps.python.org/pep-0427/)) is a zip that installs by unpacking. Installers prefer wheels. Output from this repo at tag `v0.1.0`:

```console
$ uv build
$ unzip -l dist/*.whl
  Length      Date    Time    Name
---------  ---------- -----   ----
       73  02-02-2020 00:00   tkc_packdemo/__init__.py
      520  02-02-2020 00:00   tkc_packdemo/_version.py
...
       41  02-02-2020 00:00   tkc_packdemo/data/units.json
     2145  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/METADATA
       87  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/WHEEL
      152  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/entry_points.txt
    11358  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/licenses/LICENSE
      977  02-02-2020 00:00   tkc_packdemo-0.1.0.dist-info/RECORD
$ tar tzf dist/*.tar.gz
tkc_packdemo-0.1.0/CONTRIBUTING.md
tkc_packdemo-0.1.0/uv.lock
...
tkc_packdemo-0.1.0/src/tkc_packdemo/core.py
...
tkc_packdemo-0.1.0/tests/test_cli.py
...
tkc_packdemo-0.1.0/pyproject.toml
tkc_packdemo-0.1.0/PKG-INFO
```

(Timestamps are hatchling's reproducible-build default. Lists trimmed with `...`.)

| | sdist | wheel |
|---|---|---|
| Layout | Repo tree: `src/`, `tests/`, `docs/`, `pyproject.toml` | Installed layout: `tkc_packdemo/` (no `src/`), `*.dist-info/` |
| `tests/` | Included | Absent |
| Entry points | Declared in `pyproject.toml` | Rendered into `entry_points.txt` |
| Needs a backend to install | Yes | No |

!!! note "Gotcha"
    The wheel has no `src/` directory: `src/` is a repo layout choice, not part of the installed package. Layouts are covered in [Layouts](layouts.md).

## Distribution name vs import name

The distribution name is what you `pip install`; the import name is what you `import`. They are independent, though most projects keep them aligned.

| | This repo | Rule |
|---|---|---|
| Distribution | `tkc-packdemo` | Compared after normalization: runs of `-`, `_`, `.` collapse to `-`, lowercased ([PEP 503](https://peps.python.org/pep-0503/)) |
| Import | `tkc_packdemo` | Must be a valid identifier, so no hyphens |
| Wheel file | `tkc_packdemo-0.1.0-...whl` | Dashes become underscores in filenames |

## Extras vs dependency groups

| | Extras | Dependency groups |
|---|---|---|
| Table | `[project.optional-dependencies]` | `[dependency-groups]` |
| Standard | [Core metadata](https://packaging.python.org/en/latest/specifications/core-metadata/) | [PEP 735](https://peps.python.org/pep-0735/) |
| Ships in the wheel | Yes (`Provides-Extra`, `Requires-Dist`) | Never |
| Audience | Users: `pip install tkc-packdemo[color]` | Developers: `dev`, `docs` |

Verify against the wheel above:

```console
$ unzip -p dist/*.whl '*/METADATA' | grep -E 'Provides-Extra|Requires-Dist'
Provides-Extra: color
Requires-Dist: rich>=15.0.0; extra == 'color'
```

No `pytest`, `ruff`, or `zensical` appears: those live in groups.
