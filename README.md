# Python Packaging: Then and Now

> You are on `contrast/uv-build-static`: uv's own `uv_build` backend with a static version. Compare with `git diff main..contrast/uv-build-static`.

Enough Python packaging to get started, and no more. This is not an exhaustive
survey. It's a short history of the patterns you'll still meet in the wild, plus a
small set of patterns that have made packaging predictable in day-to-day systems
engineering work. The core path takes about an hour; the rest is reference. For Python engineers new to packaging, or anyone who wants a refresher.

**Read the guide:** <https://GHE_HOST/pages/memblin/pypackaging-tutorial/>
(or preview it locally; see [CONTRIBUTING.md](CONTRIBUTING.md)).

| Branch | What it shows |
|---|---|
| `main` | src layout, hatchling + hatch-vcs, version from the git tag |
| `layout/flat` | flat layout, and the mistake src layout would have caught |
| `layout/namespace` | PEP 420 namespace package: `import tkc.packdemo` |
| `layout/workspace` | uv workspace: two packages, one lock, one tag |
| `contrast/uv-build-static` | uv's own `uv_build` backend with a static version |

```sh
git clone <this repo> && cd pypackaging-tutorial
uv sync && uv run packdemo --version
git diff main..origin/layout/flat    # every edit the flat layout needs; the guide's Layouts page explains why
```

Licensed under Apache-2.0.
