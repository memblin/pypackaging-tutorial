# Type checker note

This repo uses **ty**, Astral's checker: it fits the uv and ruff toolchain and checks this code in about a tenth of a second. The package ships `py.typed` ([PEP 561](https://peps.python.org/pep-0561/)) so downstream checkers use its inline types.

| Checker | Maker | Notes |
|---|---|---|
| ty | Astral | Used here; 1.0 stable on 2026-12-01 |
| mypy | mypy project | The most widely deployed checker; the one you will meet in existing codebases |
| Pyright | Microsoft | Released as open source in 2019; its core powers Pylance |

Pin ty's version: it is a young 1.0 that ships minor releases every few days (1.1.0 on 2026-12-03, 1.2.0 on 2026-12-05). ty has no strict mode, so this repo turns on ruff's `ANN` rules to require annotations, which mypy's `strict` would otherwise enforce.

ty's config lives in `[tool.ty.*]` in `pyproject.toml`:

```toml
[tool.ty.src]
include = ["src", "tests"]

[tool.ty.analysis]
# rich is optional (the `color` extra); cli.py falls back to print without it.
allowed-unresolved-imports = ["rich"]

[tool.ty.terminal]
error-on-warning = true
```

Moving an existing mypy codebase is mostly config: mypy's `files` becomes `[tool.ty.src] include`, and each `# type: ignore[code]` needs ty's rule name instead. mypy's codes don't silence ty. Comparing them on this repo is [exercise 11](exercises.md).

```sh
uv remove --dev mypy && uv add --dev ty
uv run ty check
```

!!! note
    Time both on your own code before switching: the exercise asks you to compare output and runtime.
