# Citations

Sources the guide relies on, grouped by page. All links were checked on 2026-12-05 and returned HTTP 200.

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
- [Simple repository API](https://packaging.python.org/en/latest/specifications/simple-repository-api/): the index API that indexes serve (originally PEP 503).
- [Core metadata specification](https://packaging.python.org/en/latest/specifications/core-metadata/): the `METADATA` fields in a wheel.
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
- [hatchling history](https://hatch.pypa.io/latest/history/hatchling/): hatchling release dates.
- [pip on PyPI](https://pypi.org/pypi/pip/json): first-release date of pip.
- [uv on PyPI](https://pypi.org/pypi/uv/json): first-release date of uv.

## The opinionated build

- [PEP 517](https://peps.python.org/pep-0517/), [PEP 518](https://peps.python.org/pep-0518/), [PEP 621](https://peps.python.org/pep-0621/): the three standards behind `pyproject.toml`.
- [PEP 735](https://peps.python.org/pep-0735/): the `dev` dependency group.
- [Gitea Actions variables](https://docs.gitea.com/usage/actions/actions-variables): user, organization and repository variables and the `vars` context; holds `PRIVATE_CA_PEM` (Gitea gotcha).
- [uv: TLS certificates](https://docs.astral.sh/uv/concepts/authentication/certificates/): uv ships its own roots; `SSL_CERT_FILE` points it at a bundle.
- [Node.js `NODE_EXTRA_CA_CERTS`](https://nodejs.org/api/cli.html#node_extra_ca_certsfile): extra CAs for Node-based actions.
- [update-ca-certificates(8)](https://manpages.debian.org/stable/ca-certificates/update-ca-certificates.8.en.html): merges `/usr/local/share/ca-certificates` into Debian's bundle.
- [PEP 440](https://peps.python.org/pep-0440/): version scheme; [local versions](https://peps.python.org/pep-0440/#local-version-identifiers) must not be accepted by public indexes.
- [Simple repository API](https://packaging.python.org/en/latest/specifications/simple-repository-api/): simple index layout behind `--index` examples.
- [PEP 751](https://peps.python.org/pep-0751/): `pylock.toml` as the portable lock format.
- [PEP 660](https://peps.python.org/pep-0660/): editable installs.
- [uv build backend](https://docs.astral.sh/uv/concepts/build-backend/): `uv_build` supports static metadata only.
- [uv issue 11718](https://github.com/astral-sh/uv/issues/11718): the static-metadata limitation, stated by the uv maintainers.
- [uv project init](https://docs.astral.sh/uv/concepts/projects/init/): `uv_build` is the default backend for packaged projects.
- [uv: dynamic metadata](https://docs.astral.sh/uv/concepts/cache/#dynamic-metadata): cache behaviour with dynamic versions.
- [uv: building and publishing](https://docs.astral.sh/uv/guides/package/): `uv build` and `uv publish`.
- [uv settings reference](https://docs.astral.sh/uv/reference/settings/): `publish-url` and `trusted-publishing`.
- [pip install reference](https://pip.pypa.io/en/stable/cli/pip_install/): `--index-url` and `--extra-index-url` behaviour.
- [PyPI help: file name reuse](https://pypi.org/help/#file-name-reuse): why a deleted file name cannot be re-uploaded.
- [PyPI trusted publishers](https://docs.pypi.org/trusted-publishers/): the OIDC publishing model.
- [Adding a trusted publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/): configuring the publisher on PyPI.
- [Using a trusted publisher](https://docs.pypi.org/trusted-publishers/using-a-publisher/): short-lived tokens in a publish job.
- [warehouse issue 18970](https://github.com/pypi/warehouse/issues/18970): open request for GitHub Enterprise Server support.
- [Gitea configuration cheat sheet](https://docs.gitea.com/administration/config-cheat-sheet): server settings the build refers to.
- [hatch-vcs](https://github.com/ofek/hatch-vcs): version from git tags, `version-file` hook and `fallback-version`.
- [pre-commit](https://pre-commit.com/): optional hook framework, mentioned but not used here.
- [Python versions (devguide)](https://devguide.python.org/versions/): 3.15 and 3.10 status behind the CI matrix.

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
- [mkdocs on PyPI](https://pypi.org/pypi/mkdocs/json): 1.6.1 release date.
- [About the Python documentation](https://docs.python.org/3/about.html): CPython's docs are built with Sphinx.

## Type checkers

- [PEP 561](https://peps.python.org/pep-0561/): `py.typed` and distributing inline types.
- [Pyright](https://github.com/microsoft/pyright): Microsoft's open-source checker, the core of Pylance.
- [Open Source For You, April 2019 (secondary)](https://www.opensourceforu.com/2019/04/microsoft-introduces-open-source-static-type-checker-for-python/): Pyright's open-source release year.
- [ty 1.0 announcement](https://astral.sh/blog/ty-1.0): stable release on 2026-12-01.
- [ty on PyPI](https://pypi.org/pypi/ty/json): release dates of 1.0, 1.1 and 1.2.

## Exercises

- [uv: building and publishing](https://docs.astral.sh/uv/guides/package/): `uv build`, `uv publish` and index options used in the publish exercises.
- [uv settings reference](https://docs.astral.sh/uv/reference/settings/): `publish-url` and `trusted-publishing`.
- [PEP 440](https://peps.python.org/pep-0440/#local-version-identifiers): local versions, behind the version exercises.
- [PyPI help: file name reuse](https://pypi.org/help/#file-name-reuse): the re-upload error.
- [uv issue 11718](https://github.com/astral-sh/uv/issues/11718): `uv_build` and dynamic versions.
- [pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html) and [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/): the layout and test-import exercise.
- [PEP 735](https://peps.python.org/pep-0735/): the dependency-group exercise.
- [TestPyPI upload endpoint](https://test.pypi.org/legacy/) and [simple index](https://test.pypi.org/simple/): TestPyPI URLs used in the-build's producer example and the exercise 12 side note.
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
- [pip build-system behaviour](https://pip.pypa.io/en/stable/reference/build-system/): the legacy fallback when `[build-system]` is missing.
- [Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/): `[build-system]` should always be present.
- [src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) and [pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html): why tests should run against the installed package.
- [Trusted publishers security model](https://docs.pypi.org/trusted-publishers/security-model/): why short-lived tokens beat stored API tokens.
- [PyPI in 2025: a year in review](https://blog.pypi.org/posts/2025-12-31-pypi-2025-in-review/): trusted publishing adoption.
- [warehouse issue 18970](https://github.com/pypi/warehouse/issues/18970): GitHub Enterprise Server support request.
- [Setuptools changelog](https://setuptools.pypa.io/en/latest/history.html): `easy_install` removal.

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
- [Gitea Actions](https://docs.gitea.com/usage/actions/overview): the CI system; see also [Gitea runner](https://docs.gitea.com/runner/) and the [GitHub Actions comparison](https://docs.gitea.com/usage/actions/comparison).
- [Gitea PyPI registry](https://docs.gitea.com/usage/packages/pypi): the built-in package index.
