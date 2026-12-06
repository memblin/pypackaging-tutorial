# How we got here

You will meet every era below in real repositories. Dates are the year of first PyPI release, PEP creation or acceptance, or [PyPA's history](https://www.pypa.io/en/latest/history/), as stated per row; PEP numbers link to the standard.

## Chronology

| Year | Event | Why it matters |
|---|---|---|
| ~2000 | `distutils` joins the stdlib (Python 1.6) | `setup.py` and `python setup.py ...` start here |
| 2004 | setuptools and eggs (Phillip Eby), with `easy_install` bundled; declarative `setup.cfg` came later | Dependencies, entry points, `.egg` |
| 2007 | virtualenv (Ian Bicking), first release 2007-09-14 | Per-project environments |
| 2008 | pip, first release 2008-10-28 | Replaces `easy_install` |
| 2011-2012 | `venv` in the stdlib, [PEP 405](https://peps.python.org/pep-0405/) (created 2011-06-13; shipped in Python 3.3) | Built-in virtualenv |
| 2012 | Wheels, [PEP 427](https://peps.python.org/pep-0427/) (created 2012-09-20, accepted 2013-02-16) | Install by unpacking, no `setup.py` run |
| 2016 | [PEP 518](https://peps.python.org/pep-0518/): `[build-system]` in `pyproject.toml` | Build dependencies declared, not assumed |
| 2017 | [PEP 517](https://peps.python.org/pep-0517/) backend hooks (created 2015-09-30, accepted 2017) | Any backend, not just setuptools |
| 2015-2020 | flit (2015), pipenv (2017), poetry (2018), pdm (2020) | First alternatives to setuptools + pip |
| 2020 | [PEP 621](https://peps.python.org/pep-0621/): standard `[project]` table | Metadata moves out of tool-specific files |
| 2021 | [PEP 660](https://peps.python.org/pep-0660/) editable installs via backends; [PEP 668](https://peps.python.org/pep-0668/) externally-managed environments (created 2021, accepted 2022) | `pip install -e .` without `setup.py`; why `pip install` errors on distro Pythons |
| 2022 | hatchling (first release 0.8.0, Jan), Hatch 1.0 (rewrite, Apr) | The backend used here |
| 2024 | uv (first release 2024-02-15) | One tool for env, lock, build, publish |
| 2024-2025 | Accepted: [PEP 723](https://peps.python.org/pep-0723/) inline script metadata (Jan 2024), [PEP 735](https://peps.python.org/pep-0735/) dependency groups (Oct 2024), [PEP 639](https://peps.python.org/pep-0639/) SPDX license expressions (Aug 2024; created 2019), [PEP 751](https://peps.python.org/pep-0751/) `pylock.toml` (Mar 2025) | The current standards baseline |

`distutils` was deprecated in 3.10 and removed in 3.12 ([PEP 632](https://peps.python.org/pep-0632/)); 3.12 also stopped pre-installing setuptools in new venvs.

!!! note "Dating easy_install"
    PyPA dates setuptools and eggs to 2004. We found no primary source for `easy_install`'s year, so it is tied to setuptools here. It was removed from setuptools in v80.

## Recognition table

| You see | It means | Modern equivalent here |
|---|---|---|
| `setup.py` | Executable build script; `python setup.py ...` is [deprecated](https://packaging.python.org/en/latest/discussions/setup-py-deprecated/) | `[project]` + `[build-system]` in `pyproject.toml`; `uv build` |
| `setup.cfg` | Declarative setuptools config | `pyproject.toml` |
| `MANIFEST.in` | sdist file inclusion rules | Backend config, e.g. `[tool.hatch.build]` |
| `requirements.txt`, `requirements-dev.txt` | Flat pins, or loose deps, or both | `[project].dependencies`, `[dependency-groups]`, `uv.lock` |
| `requirements.in` | pip-tools input; `.txt` is compiled output | `uv.lock` |
| `Pipfile`, `Pipfile.lock` | pipenv | `pyproject.toml` + `uv.lock` |
| `[tool.poetry]`, `poetry.lock` | Poetry 1.x layout; Poetry 2 reads `[project]` | `[project]`; `uv.lock` |
| `pdm.lock` | PDM lockfile | `uv.lock`, or [`pylock.toml`](https://packaging.python.org/en/latest/specifications/pylock-toml/) |
| `tox.ini`, `noxfile.py` | Multi-env test runner | `uv run`, CI matrix |
| `environment.yml` | conda environment | See [Alternatives](alternatives.md) |
| `*.egg-info/`, `.egg` | setuptools build debris / pre-wheel format | `*.dist-info/` in wheels; ignore in git |
| `python setup.py install` / `develop` / `sdist` | Legacy install and build commands | `pip install .` / `uv sync` / `uv build` |
| `pip install -e .` | Editable install ([PEP 660](https://peps.python.org/pep-0660/)) | Still valid; `uv sync` does it for the project |
| Hand-edited `__version__ = "1.2.3"`, or a committed `_version.py` | Version drifts from tags | hatch-vcs: tag `v0.1.0` is the version |
| `setuptools_scm` config | Same idea, setuptools plugin | hatch-vcs wraps it for hatchling |
| `uv_build` in `build-system` | uv's own backend, static versions only | Choice, see [The build](the-build.md) |
| `pylock.toml` | Standard lockfile ([PEP 751](https://peps.python.org/pep-0751/)) | Interchange format; `uv.lock` is uv-specific |

!!! warning "Gotcha"
    `pip` with only a `setup.py` and no `[build-system]` assumes `setuptools>=40.8.0` and `setuptools.build_meta:__legacy__`. A missing table is not "no backend".
