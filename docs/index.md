# Python Packaging: Then and Now

Enough Python packaging to get started, and no more. Not an exhaustive survey: a short history of the patterns you will still meet in the wild, plus a small set of patterns that make packaging predictable. For Python engineers new to packaging, or anyone who wants a refresher.

Each concept names the standard behind it (a [PEP](https://peps.python.org/) or a [PyPA specification](https://packaging.python.org/en/latest/specifications/)), so you can check the claim yourself.

## Where to start

### Prerequisites

* [uv installed](https://docs.astral.sh/uv/getting-started/installation/).
* git.
* Python is not required up front: uv installs the interpreter the project asks for.

### Core path (about an hour)

Enough to build, version and test this setup, and wire it into CI, in your own project.

1. [The mental model](mental-model.md): the frontend, backend and installer, and the files that connect them.
2. [The opinionated build](the-build.md): the setup to copy, table by table.
3. [Exercises](exercises.md): Setup and exercises 1–4. Each one runs real commands on a clone.

### Reference: read when you need it

!!! quote "In a hurry?"
    **Really, don't stop here if you are in a hurry.** This is good reference
    information, but it's not must-have information for the Python packaging
    journey if you just need to package something quickly. At most, if you are
    modernizing an older Python package build configuration, the
    [Recognition table](history.md#recognition-table) might help now. Otherwise,
    stay on the core path and circle back to this later.

Each page stands alone. Open one when the situation comes up.

| Page | Read it when |
|---|---|
| [How we got here](history.md) | You meet `setup.py`, eggs, `setup.cfg` or other older patterns. |
| [Layouts](layouts.md) | You need a flat layout, a namespace package, or several packages in one repo. |
| [Alternatives](alternatives.md) | Someone asks "why not Poetry / PDM / setuptools?" |
| [Type checkers](type-checkers.md) | You work on a codebase that uses mypy or Pyright, or want to compare them with ty. |
| [Exercises](exercises.md) 5–13 | You want hands-on practice with extras, plugins, layouts, publishing and a capstone. |

Times are estimates. Doing every exercise takes a few hours.

## Branches

Each branch makes one design change to `main`, such as moving the package out of
`src/`. One change usually means several edits: the files move, and the paths in
`pyproject.toml` and `.gitignore` follow them. `git diff main..origin/<branch>`
shows all of those edits; [Layouts](layouts.md) explains why the change matters.

| Branch | What it shows |
|---|---|
| `main` | src layout, hatchling + hatch-vcs, version from the git tag |
| `layout/flat` | flat layout, and the mistake src layout would have caught |
| `layout/namespace` | PEP 420 namespace package: `import tkc.packdemo` |
| `layout/workspace` | uv workspace: two packages, one lock, one tag |
| `contrast/uv-build-static` | uv's own `uv_build` backend with a static version |

```sh
git clone https://GHE_HOST/memblin/pypackaging-tutorial.git && cd pypackaging-tutorial
uv sync && uv run packdemo --version
git switch layout/flat
git diff main..layout/flat    # read the diff, then come back
git switch main
```

!!! note
    `uv sync` also installs the `dev` dependency group; `docs` is opt-in (`--group docs`). See [CONTRIBUTING.md](https://GHE_HOST/memblin/pypackaging-tutorial/blob/main/CONTRIBUTING.md) for previewing this site.
