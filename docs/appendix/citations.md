# Citations

Sources the guide relies on, grouped by page, then the tools used across pages. All links were checked on 2026-12-06 and returned HTTP 200.

## Home

- [Python Enhancement Proposals](https://peps.python.org/): index of the PEPs the guide cites.
- [PyPA specifications](https://packaging.python.org/en/latest/specifications/): the packaging standards the guide follows.
- [uv documentation](https://docs.astral.sh/uv/): the tool the build is driven by.
- [Installing uv](https://docs.astral.sh/uv/getting-started/installation/): installers and package-manager options for the prerequisite.

## The mental model

- [PEP 517](https://peps.python.org/pep-0517/): build frontend and backend interface.
- [PEP 518](https://peps.python.org/pep-0518/): the `[build-system]` table.
- [Source distribution format](https://packaging.python.org/en/latest/specifications/source-distribution-format/): what an sdist contains.
- [Binary distribution format](https://packaging.python.org/en/latest/specifications/binary-distribution-format/): what a wheel contains.
- [PEP 427](https://peps.python.org/pep-0427/): original wheel format proposal.
- [Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/): how `[project.scripts]` becomes a command.
- [Core metadata specification](https://packaging.python.org/en/latest/specifications/core-metadata/): the `METADATA` fields in a wheel.
- [Names and normalization](https://packaging.python.org/en/latest/specifications/name-normalization/): how distribution names are compared.
- [PEP 735](https://peps.python.org/pep-0735/): dependency groups are not shipped in metadata.
- [uv: dependency groups](https://docs.astral.sh/uv/concepts/projects/dependencies/#default-groups): `dev` is synced by default; other groups need `--group`.
- [pip changelog](https://pip.pypa.io/en/stable/news/): 25.1 (2025-04-26) added `pip install --group` for PEP 735 groups.

## How we got here

- [PyPA history](https://www.pypa.io/en/latest/history/): dated timeline of distutils, setuptools, virtualenv, pip and wheels.
- [What's new in Python 2.0](https://docs.python.org/3/whatsnew/2.0.html): describes distutils as a new part of the standard library. It first shipped in Python 1.6, weeks earlier (PyPA history, above).
- [What's new in Python 3.12](https://docs.python.org/3/whatsnew/3.12.html): distutils removed; setuptools no longer pre-installed.
- [Setuptools changelog](https://setuptools.pypa.io/en/latest/history.html): `easy_install` removal.
- [PEP 405](https://peps.python.org/pep-0405/): `venv` in the standard library.
- [PEP 621](https://peps.python.org/pep-0621/): the standard `[project]` table.
- [PEP 660](https://peps.python.org/pep-0660/): editable installs through backends.
- [PEP 668](https://peps.python.org/pep-0668/): externally managed environments.
- [PEP 632](https://peps.python.org/pep-0632/): distutils deprecation.
- [PEP 723](https://peps.python.org/pep-0723/): inline script metadata.
- [PEP 639](https://peps.python.org/pep-0639/): SPDX license expressions. Approval date (August 2024) from the [core metadata history](https://packaging.python.org/en/latest/specifications/core-metadata/#history).
- [PEP 751](https://peps.python.org/pep-0751/): the `pylock.toml` lock format.
- [pylock.toml specification](https://packaging.python.org/en/latest/specifications/pylock-toml/): the lock file format as specified.
- [Is setup.py deprecated?](https://packaging.python.org/en/latest/discussions/setup-py-deprecated/): replacements for each `python setup.py` command.
- [hatchling on PyPI](https://pypi.org/pypi/hatchling/json): first release, 0.8.0 on 2022-01-09.
- [Hatch history](https://hatch.pypa.io/latest/history/hatch/): Hatch 1.0.0 on 2022-04-28.
- PyPI first-release dates: [virtualenv](https://pypi.org/pypi/virtualenv/json) (2007-09-14), [flit](https://pypi.org/pypi/flit/json) (2015), [pipenv](https://pypi.org/pypi/pipenv/json) (2017), [poetry](https://pypi.org/pypi/poetry/json) (2018), [pdm](https://pypi.org/pypi/pdm/json) (2020).
- [pip on PyPI](https://pypi.org/pypi/pip/json): first-release date of pip.
- [uv on PyPI](https://pypi.org/pypi/uv/json): first-release date of uv.

## The opinionated build

- [PEP 517](https://peps.python.org/pep-0517/), [PEP 518](https://peps.python.org/pep-0518/), [PEP 621](https://peps.python.org/pep-0621/): the three standards behind `pyproject.toml`.
- [PEP 735](https://peps.python.org/pep-0735/): the `dev` dependency group.
- [uv: TLS certificates](https://docs.astral.sh/uv/concepts/authentication/certificates/): uv ships its own roots; `--system-certs` and `SSL_CERT_FILE` switch them.
- [PEP 440](https://peps.python.org/pep-0440/): version scheme; [local versions](https://peps.python.org/pep-0440/#local-version-identifiers) must not be accepted by PyPI.
- [Simple repository API](https://packaging.python.org/en/latest/specifications/simple-repository-api/): simple index layout behind `--index` examples.
- [PEP 751](https://peps.python.org/pep-0751/): `pylock.toml` as the portable lock format.
- [PEP 660](https://peps.python.org/pep-0660/): editable installs.
- [uv build backend](https://docs.astral.sh/uv/concepts/build-backend/): `uv_build`, pure Python only.
- [hatchling history](https://hatch.pypa.io/latest/history/hatchling/): 1.27.0 made core metadata 2.4 (PEP 639 license fields) the default.
- [Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/): version ranges and environment markers.
- [PEP 592](https://peps.python.org/pep-0592/): yanked releases.
- [PyPI classifiers](https://pypi.org/classifiers/): PyPI rejects uploads with a `Private ::` classifier.
- [Hatch build configuration](https://hatch.pypa.io/latest/config/build/): file selection from `.gitignore`, and `include` for the sdist.
- [uv issue 11718](https://github.com/astral-sh/uv/issues/11718): the static-metadata limitation, stated by the uv maintainers.
- [uv project init](https://docs.astral.sh/uv/concepts/projects/init/): `uv_build` is the default backend for packaged projects.
- [uv: dynamic metadata](https://docs.astral.sh/uv/concepts/cache/#dynamic-metadata): cache behavior with dynamic versions.
- [uv: building and publishing](https://docs.astral.sh/uv/guides/package/): `uv build` and `uv publish`.
- [uv settings reference](https://docs.astral.sh/uv/reference/settings/): `publish-url`, set here through `UV_PUBLISH_URL`.
- [pip install reference](https://pip.pypa.io/en/stable/cli/pip_install/): `--index-url` and `--extra-index-url` behavior.
- [PyPI: filename reuse](https://docs.pypi.org/publishing/troubleshooting/#why-am-i-getting-a-filename-or-contents-already-exists-or-filename-has-been-previously-used-error): why a deleted file name cannot be re-uploaded.
- [TestPyPI upload endpoint](https://test.pypi.org/legacy/) and [simple index](https://test.pypi.org/simple/): the producer example.
- [hatch-vcs](https://github.com/ofek/hatch-vcs): version from git tags, `version-file` hook and `fallback-version`.
- [pre-commit](https://pre-commit.com/): optional hook framework, mentioned but not used here.

## Layouts

- [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/): PyPA's trade-offs and import shadowing.
- [pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html): recommends the `src` layout.
- [PEP 420](https://peps.python.org/pep-0420/): implicit namespace packages.
- [Packaging namespace packages](https://packaging.python.org/en/latest/guides/packaging-namespace-packages/): building namespace packages.
- [Salt extensions](https://docs.saltproject.io/en/master/topics/development/salt_extensions.html): real-world `saltext.<name>` namespace.
- [uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/): the workspace layout variant.
- [hatch-vcs](https://github.com/ofek/hatch-vcs): versioning in the dynamic-version variant.
- [uv build backend](https://docs.astral.sh/uv/concepts/build-backend/): the `uv_build` variant.

## Alternatives

- [Tool recommendations](https://packaging.python.org/en/latest/guides/tool-recommendations/): PyPA's list of backends and tools; stale on Poetry and uv.
- [Poetry 2.0.0 announcement](https://python-poetry.org/blog/announcing-poetry-2.0.0/): Poetry gains `[project]` support.
- [Zensical](https://zensical.org/): the docs generator this site uses.
- [Zensical announcement](https://squidfunk.github.io/mkdocs-material/blog/2025/11/05/zensical/): maintainer source for Zensical replacing Material for MkDocs and MkDocs being unmaintained.
- [pypistats](https://pypistats.org/): download counts; per-package pages for [Sphinx](https://pypistats.org/packages/sphinx), [MkDocs](https://pypistats.org/packages/mkdocs), [mkdocs-material](https://pypistats.org/packages/mkdocs-material) and [Zensical](https://pypistats.org/packages/zensical).
- [mkdocs on PyPI](https://pypi.org/pypi/mkdocs/json): 1.6.1 release date; 2.0 exists only as pre-releases.
- [zensical on PyPI](https://pypi.org/pypi/zensical/json): 0.1.5 released 2026-12-02.
- [About the Python documentation](https://docs.python.org/3/about.html): CPython's docs are built with Sphinx.

## Type checkers

- [PEP 561](https://peps.python.org/pep-0561/): `py.typed` and distributing inline types.
- [Pyright](https://github.com/microsoft/pyright): Microsoft's open-source checker, the core of Pylance.
- [Open Source For You, April 2019 (secondary)](https://www.opensourceforu.com/2019/04/microsoft-introduces-open-source-static-type-checker-for-python/): Pyright's open-source release year.
- [ty 1.0 announcement](https://astral.sh/blog/ty-1.0): stable release on 2026-12-01.
- [ty on PyPI](https://pypi.org/pypi/ty/json): release dates of 1.0, 1.1 and 1.2.

## Exercises

- [uv: building and publishing](https://docs.astral.sh/uv/guides/package/): `uv build`, `uv publish` and index options used in the publish exercises.
- [uv settings reference](https://docs.astral.sh/uv/reference/settings/): `publish-url`, the `--publish-url` flag.
- [PEP 440](https://peps.python.org/pep-0440/#local-version-identifiers): local versions, behind the version exercises.
- [PyPI: filename reuse](https://docs.pypi.org/publishing/troubleshooting/#why-am-i-getting-a-filename-or-contents-already-exists-or-filename-has-been-previously-used-error): the re-upload error.
- [uv issue 11718](https://github.com/astral-sh/uv/issues/11718): `uv_build` and dynamic versions.
- [pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html) and [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/): the layout and test-import exercise.
- [PEP 735](https://peps.python.org/pep-0735/): the dependency-group exercise.
- [TestPyPI upload endpoint](https://test.pypi.org/legacy/) and [simple index](https://test.pypi.org/simple/): TestPyPI URLs in the exercise 12 side note.
- [pypiron publish and install guide](https://pypiron.com/guides/publish-install/): the local-index upload and install exercises.

## Appendix: Ephemeral pypiron

- [pypiron](https://pypiron.com/): the throwaway package index the page runs.
- [pypiron configuration reference](https://pypiron.com/reference/configuration/): `PYPIRON_*` settings and credentials.
- [pypiron publish and install guide](https://pypiron.com/guides/publish-install/): publishing to and installing from the index.
- [PyPI](https://pypi.org): the upstream index pypiron mirrors.

## Appendix: Anti-patterns

- [PEP 668](https://peps.python.org/pep-0668/) and the [externally managed environments specification](https://packaging.python.org/en/latest/specifications/externally-managed-environments/): why `pip install` fails on distro Pythons.
- [install_requires vs requirements files](https://packaging.python.org/en/latest/discussions/install-requires-vs-requirements/): abstract vs concrete dependencies.
- [pip user guide](https://pip.pypa.io/en/stable/user_guide/): requirements files are pip arguments, not metadata.
- [PEP 735](https://peps.python.org/pep-0735/) and [PEP 751](https://peps.python.org/pep-0751/): standard replacements for dev and lock requirements files.
- [Is setup.py deprecated?](https://packaging.python.org/en/latest/discussions/setup-py-deprecated/): what replaces `python setup.py`.
- [pip build-system behavior](https://pip.pypa.io/en/stable/reference/build-system/): the legacy fallback when `[build-system]` is missing.
- [Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/): `[build-system]` should always be present.
- [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) and [pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html): why tests should run against the installed package.
- [Trusted publishers security model](https://docs.pypi.org/trusted-publishers/security-model/): why short-lived tokens beat stored API tokens.
- [PyPI in 2025: a year in review](https://blog.pypi.org/posts/2025-12-31-pypi-2025-in-review/): trusted publishing adoption.
- [warehouse issue 18970](https://github.com/pypi/warehouse/issues/18970): GitHub Enterprise Server support request.
- [Setuptools changelog](https://setuptools.pypa.io/en/latest/history.html): `easy_install` removal.
- [pip changelog](https://pip.pypa.io/en/stable/news/): 23.1 removed the `setup.py install` fallback; 25.3 removed `setup.py develop` and `bdist_wheel` fallbacks.

## Tools

- [uv](https://docs.astral.sh/uv/): environments, locking, build and publish.
- [Hatch and hatchling](https://hatch.pypa.io/latest/): the build backend.
- [hatch-vcs](https://github.com/ofek/hatch-vcs): git-tag versioning plugin for hatchling.
- [Zensical](https://zensical.org/docs/get-started/): the docs site generator.
- [pytest](https://docs.pytest.org/en/stable/): the test runner.
- [ruff](https://docs.astral.sh/ruff/): linter and formatter.
- [ty](https://docs.astral.sh/ty/): Astral's type checker, used here.
- [ty configuration reference](https://docs.astral.sh/ty/reference/configuration/): `src.include`, `analysis.allowed-unresolved-imports`, `terminal.error-on-warning`.
- [ruff flake8-annotations (`ANN`)](https://docs.astral.sh/ruff/rules/#flake8-annotations-ann): requires annotations, which ty does not enforce.
- [mypy](https://mypy.readthedocs.io/en/stable/): the most widely deployed checker; exercise 11 compares it with ty.
- [pypiron](https://pypiron.com/): the ephemeral package index; see its [configuration](https://pypiron.com/reference/configuration/) and [publish and install](https://pypiron.com/guides/publish-install/) guides.
