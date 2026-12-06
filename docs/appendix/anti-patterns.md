# Anti-patterns

The five below were chosen on evidence, not taste: PyPA guidance, PEPs, and tool deprecation notices, as of 2026-12. Nobody measures prevalence directly, so each pattern is here because an official source was written to stop it.

## 1. `sudo pip install` into the system Python

**You see:**

```console
$ sudo pip install requests
$ pip install --break-system-packages requests
```

**Why it bites:** The OS package manager and pip share one site-packages and overwrite each other. [PEP 668](https://peps.python.org/pep-0668/) exists because this can "outright break the entire underlying operating system". Current Debian and Ubuntu Pythons refuse (the demo below is Debian 13), and system tools depend on that interpreter.

**Do instead:** Use a virtual environment, `uv run`, or `uv tool install` for command-line tools. See [the mental model](../mental-model.md).

**Source:** [PEP 668](https://peps.python.org/pep-0668/), [PyPA specification](https://packaging.python.org/en/latest/specifications/externally-managed-environments/).

**Try it:**

```console
$ podman run --rm docker.io/library/debian:13 sh -c \
    'apt-get update -qq; apt-get install -y -qq python3-pip; pip install requests'
error: externally-managed-environment

× This environment is externally managed
╰─> To install Python packages system-wide, try apt install
    python3-xyz, where xyz is the package you are trying to
    install.
...
    create a virtual environment using python3 -m venv path/to/venv.
```

## 2. Pinned library dependencies

**You see:**

```toml
[project]
dependencies = ["requests==2.31.0", "urllib3==2.0.7"]
```

Or a frozen `requirements.txt` that a `setup.py` reads as the dependency list.

**Why it bites:** A library's pins become conflicts in every environment that installs it, and block users from upgrades. A requirements file is "just a list of pip install arguments", and pip does not consult it for a project's dependencies. It reads project metadata.

**Do instead:** Declare ranges in `[project].dependencies`. Put exact versions in a lockfile (`uv.lock`) for apps and CI, and dev tools in `[dependency-groups]`. See [the build](../the-build.md).

**Source:** [install_requires vs requirements.txt](https://packaging.python.org/en/latest/discussions/install-requires-vs-requirements/), [pip user guide](https://pip.pypa.io/en/stable/user_guide/), [PEP 735](https://peps.python.org/pep-0735/), [PEP 751](https://peps.python.org/pep-0751/).

**Try it:** this repo ships a range, and the lock stays home.

```console
$ rm -rf dist && uv build && unzip -p dist/*.whl '*/METADATA' | grep -E 'Requires-Dist|Provides-Extra'
Provides-Extra: color
Requires-Dist: rich>=15.0.0; extra == 'color'
```

## 3. Calling `setup.py`, or no `[build-system]`

**You see:**

```console
$ python setup.py install
$ python setup.py sdist bdist_wheel && twine upload dist/*
```

Or a `pyproject.toml` containing only `[tool.*]` tables.

**Why it bites:** PyPA states that `setup.py` as a command-line tool is deprecated. pip removed its `setup.py install` fallback in 23.1 and its `build_wheel` and `develop` fallbacks in 25.3, and setuptools removed `easy_install` in v80. With no `[build-system]`, pip silently assumes legacy setuptools, so you cannot pin or swap the backend.

**Do instead:** Always declare `[build-system]`. Build with `uv build`, install with `pip install .`. See [the build](../the-build.md).

**Source:** [Is setup.py deprecated?](https://packaging.python.org/en/latest/discussions/setup-py-deprecated/), [pip build-system reference](https://pip.pypa.io/en/stable/reference/build-system/), [writing pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/).

## 4. Tests that only pass on the source tree

**You see:** a flat layout (`mypkg/` at the repo root) with `pytest` run from the root.

**Why it bites:** The current directory comes first on `sys.path`, so your working copy shadows the installed package. Imports "work in editable installations but not regular installations". A data file missing from the wheel is never noticed, until a user hits it.

**Do instead:** Use the src layout and run tests against an installed wheel, as the last step of this repo's CI does (`.gitea/workflows/ci.yml`). See [layouts](../layouts.md).

**Source:** [src vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/), [pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html).

**Try it:** [exercise 7](../exercises.md) breaks the wheel on purpose.

## 5. Long-lived upload tokens

**You see:**

```ini
# ~/.pypirc
password = pypi-AgEI...
```

Or `secrets.PYPI_API_TOKEN` in a workflow on github.com.

**Why it bites:** Tokens leak through logs, malware and compromised CI. Trusted publishing mints credentials that expire within 15 minutes. PyPI reported in late 2025 that just over 20% of uploads in the prior year used it.

**Do instead:** On github.com or gitlab.com, use a trusted publisher in a separate `publish` job with `id-token: write`. Caveat: PyPI does not support GitHub Enterprise Server or self-managed GitLab. There you need a token, so scope it to one project and store it as a CI secret, as the release templates in `examples/` do. See [Publishing](../the-build.md#publishing).

**Source:** [PyPI security model](https://docs.pypi.org/trusted-publishers/security-model/), [PyPI 2025 in review](https://blog.pypi.org/posts/2025-12-31-pypi-2025-in-review/), [GHES request](https://github.com/pypi/warehouse/issues/18970).

Older patterns are in the [recognition table](../history.md#recognition-table).
