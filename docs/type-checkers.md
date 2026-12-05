# Type checker note

This repo uses **mypy**: the most widely deployed checker, and the one you will meet in existing codebases. The package ships `py.typed` ([PEP 561](https://peps.python.org/pep-0561/)) so downstream checkers use its inline types.

| Checker | Maker | Notes |
|---|---|---|
| mypy | mypy project | Used here; strict mode |
| Pyright | Microsoft | Released as open source in 2019; its core powers Pylance |
| ty | Astral | 1.0 stable on 2026-12-01; fits the uv/ruff toolchain |

Pyright is a mature alternative. Pin ty's version. Swapping it in is [exercise 11](exercises.md).

```sh
uv remove --dev mypy && uv add --dev ty
uv run ty check
```

!!! note
    Time both on your own code before switching: the exercise asks you to compare output and runtime.
