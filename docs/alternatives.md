# Alternatives, briefly

Everything here is a reasonable choice that this repo did not make.

## Packaging

| Tool | Layer | Still a good choice when |
|---|---|---|
| Poetry | Frontend + backend (`poetry-core`) | Existing Poetry team and workflow; Poetry 2.x reads the standard `[project]` table, and 2.2+ accepts PEP 735 groups |
| PDM | Frontend + backend (`pdm-backend`) | You want a PEP-first, uv-independent workflow |
| Hatch | Frontend/env manager (distinct from the `hatchling` backend used here) | You want matrix environments and scripts in `pyproject.toml` |
| setuptools + setuptools-scm | Backend + version plugin | Large legacy project, C extensions via setuptools, or you want no change |
| flit (`flit-core`) | Backend | Pure-Python library, static metadata, minimal config |
| `uv_build` | Backend (uv's own) | Static version, pure Python; the `uv init` default for packaged projects. See `contrast/uv-build-static` |
| uv-dynamic-versioning | Version plugin for hatchling | You want VCS versions without hatch-vcs |
| maturin, scikit-build-core | Backend | Compiled extensions (Rust, C/C++/CMake); out of scope here |
| pip-tools | Lock compiler | pip-only environments that need hash-pinned `requirements.txt` |
| conda, pixi | Environment + non-Python packages | You need non-Python binaries (CUDA, GDAL, compilers) |

!!! warning "Gotcha"
    PyPA's [tool-recommendations](https://packaging.python.org/en/latest/guides/tool-recommendations/) page still says `poetry-core` does not support `[project]`, and mentions neither uv nor `uv_build`. Poetry's [2.0 announcement](https://python-poetry.org/blog/announcing-poetry-2.0.0/) contradicts the first claim.

## Docs site

This site is built with [Zensical](https://zensical.org/), from the team behind Material for MkDocs. Per that team's [announcement](https://squidfunk.github.io/mkdocs-material/blog/2025/11/05/zensical/), it is the next-generation static site generator meant to replace Material for MkDocs and to succeed MkDocs; it reads an existing `mkdocs.yml`. They also call MkDocs unmaintained since August 2024 (the last 1.x release, 1.6.1, is dated 2024-08-30 on PyPI).

The three most-used Python-community docs tools by [pypistats](https://pypistats.org/) downloads, last 30 days as of 2026-12-05 (CI traffic inflates all of these; read as ordering, not users):

| Rank | Tool | Downloads (30 days) |
|---|---|---|
| 1 | Sphinx | 19.9M |
| 2 | MkDocs, ranked together with its theme Material | 18.0M for `mkdocs` alone; `mkdocs-material` (16.4M) is the theme layered on top, so do not sum them |
| 3 | Zensical | 3.0M |

| Tool | Ecosystem | Still a good choice when |
|---|---|---|
| Sphinx | Python (reStructuredText, or Markdown via MyST) | API reference from docstrings, cross-project links, or you want what [CPython's docs](https://docs.python.org/3/about.html) use |
| MkDocs + Material | Python (Markdown) | You maintain an existing site; pin `mkdocs<2` (2.0 exists only as pre-releases); Material's team promises critical fixes through 2027-05-05 |
| Zensical | Python with a Rust core (Markdown) | A new Markdown docs site; this repo's choice. Pre-1.0 (0.1.5 on 2026-12-02), so pin it |

Outside Python, Hugo and Docusaurus are common; not measured here.

Reproduce the numbers: `curl -s https://pypistats.org/api/packages/sphinx/recent`.

This repo's stack is a choice, not the only correct one.
