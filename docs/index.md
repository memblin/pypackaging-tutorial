# Python Packaging: Then and Now

Enough Python packaging to get started, and no more. Not an exhaustive survey: a short history of the patterns you will still meet in the wild, plus a small set of patterns that make packaging predictable. For Python engineers new to packaging, or anyone who wants a refresher.

Each concept names the standard behind it (a [PEP](https://peps.python.org/) or a [PyPA specification](https://packaging.python.org/en/latest/specifications/)), so you can check the claim yourself.

## The path (about 3 hours)

About 3 hours; budget 3.5 if you do every exercise.

| Page | Minutes |
|---|---|
| [The mental model](mental-model.md) | 15 |
| [How we got here](history.md) | 15 |
| [The opinionated build](the-build.md) | 60 |
| [Layouts](layouts.md) | 45 |
| [Alternatives](alternatives.md) | 10 |
| [Type checkers](type-checkers.md) | 5 |
| [Exercises](exercises.md) | 60-75 |

## Prerequisites

* [uv installed](https://docs.astral.sh/uv/getting-started/installation/).
* git.
* Python is not required up front: uv installs the interpreter the project asks for.

## Branches

Each branch changes one thing about `main` and keeps everything else the same.
`git diff main..origin/<branch>` lists every edit that change needs;
[Layouts](layouts.md) explains why.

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
