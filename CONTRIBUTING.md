# Contributing

This file is mostly the maintainer's own notes: how the guide and the demo repo are built, checked and published. If you are here to learn packaging, read the guide at <https://memblin.github.io/pypackaging-tutorial/> (the source is in `docs/`).

Issues and pull requests are welcome and will be read. The project has a narrow, deliberate scope, though: one opinionated packaging setup, plus enough history to recognize everything else. Changes that widen that scope, swap the recommended tools or add more alternatives may be declined even when they are correct. For anything bigger than a fix, open an issue first.

Remotes, as the maintainer has them: `origin` is a private Gitea, where day-to-day work is pushed and CI runs; `github` is the public repo, <https://github.com/memblin/pypackaging-tutorial>. In a clone from GitHub, `origin` is the public repo.

## 1. Repo map

| Path | What it is |
|---|---|
| `docs/` | The guide and exercises. Single source of truth. |
| `zensical.toml` | Docs site config. |
| `src/tkc_packdemo/`, `tests/` | The demo package the guide builds and tests. It is never published from this repo. |
| `pyproject.toml`, `uv.lock` | Project metadata, dependency groups, and the lock. |
| `.gitea/workflows/` | CI and docs-build workflows for the maintainer's Gitea. GitHub ignores them. |
| `examples/` | Release-workflow templates for readers' own projects. They never run here. |
| Branches `layout/*`, `contrast/*` | Permanent variants of `main`, each carrying one change. |

## 2. Prerequisites

uv. Everything else (Python, ruff, ty, pytest, Zensical) comes from the lock.

## 3. Preview the docs

```sh
# localhost only (default address is localhost:8000)
uv run --group docs zensical serve

# listen on all interfaces (VM, container, remote box), then browse to http://<host-ip>:8000
uv run --group docs zensical serve --dev-addr 0.0.0.0:8000
```

The dev server honors the path in `site_url`: `/` redirects to `/pypackaging-tutorial/`, so browse there (e.g. `http://localhost:8000/pypackaging-tutorial/`).

`0.0.0.0` exposes the dev server to the network. Use it on trusted networks only, and open the port in the host firewall if needed (e.g. `firewall-cmd --add-port=8000/tcp` on RHEL-family hosts).

## 4. Build the site

```sh
uv run --group docs zensical build --clean
ls site/            # the rendered, self-contained static site
```

`--clean` clears Zensical's build cache, not `site/`. Remove `site/` yourself if you need a from-scratch output directory. `site/` is gitignored.

## 5. Publish somewhere other than GitHub Pages

For GitHub Pages, see section 9.

`site/` is plain static files with no server-side requirements. Any web server that can serve a directory works.

```sh
# trailing slash on site/ = copy the contents, not the directory itself
# --delete removes pages that no longer exist; --dry-run first
rsync -avz --delete --dry-run site/ user@webhost:/var/www/pypackaging-tutorial/
rsync -avz --delete site/ user@webhost:/var/www/pypackaging-tutorial/
```

Set `site_url` in `zensical.toml` to the target URL before building. Serving from a sub-path needs that path in `site_url`.

## 6. Run the demo-package checks

```sh
uv sync --locked && uv run ruff check && uv run ruff format --check && uv run ty check && uv run pytest && rm -rf dist && uv build && uv run --group docs zensical build --clean
```

Then test the installed wheel, not the source tree:

```sh
# the glob must match exactly one wheel; old builds accumulate in dist/, hence `rm -rf dist` above
uv run --isolated --no-project --with dist/*.whl --with pytest pytest
```

## 7. Editing rules

- Every command in the guide must be run before it is committed. If the page shows output, paste the real output.
- Voice: terse, practitioner-honest, no filler.
- Guide pages stay on `main`. Variant branches do not edit `docs/`, except when a guide change is about that variant.

## 8. Maintaining the variant branches

After a change lands on `main` (and is pushed), forward-merge `main` into every variant so the guide and shared files stay identical everywhere.

Do it in a throwaway worktree. Your main checkout is left alone, and the `git clean` below can't touch your local, gitignored files there.

```sh
git fetch origin
git worktree add ../variants --detach origin/main && cd ../variants
for b in layout/flat layout/namespace layout/workspace contrast/uv-build-static; do
  git switch -C "$b" "origin/$b" && git merge --no-ff main -m "Merge main into $b" || break
  git clean -fdx   # drop the previous branch's leftover build output (scratch worktree only)
  # Now run section 6's checks. On layout/workspace, build with
  # `uv build --all-packages` and test each wheel by its own glob.
done
```

Merge, not rebase or cherry-pick: these branches are public and readers have them checked out, so their history must only move forward.

Before pushing each branch:

- **Clean between branches.** Branches move the package (`src/tkc_packdemo/`, `tkc_packdemo/`, `src/tkc/packdemo/`, `packages/*/src/...`). Each layout's generated `_version.py` and `dist/` stay behind as untracked files when you switch. They then fail `ruff format --check` or get picked up by `dist/*.whl` on the next branch. `git clean -fdx` deletes every untracked and ignored file, including `.venv/`. That's why it runs only in the scratch worktree.
- **Docs stay identical.** `git diff --quiet main <branch> -- docs zensical.toml` must exit 0. A variant only edits `docs/` when the guide change is about that variant.
- **The branch diff is unchanged.** `git diff main..<branch> --stat` shows only that variant's files, as before the merge.
- **Conflicts.** Resolve each conflict in favor of the variant's own change (its layout, backend or workspace files). Take `main`'s side for everything else.

Then push all of them at once:

```sh
git push origin layout/flat layout/namespace layout/workspace contrast/uv-build-static
cd - && git worktree remove --force ../variants
```

Then mirror the public refs to GitHub. Force-push the tag only if it moved:

```sh
git push github main layout/flat layout/namespace layout/workspace contrast/uv-build-static
git push --force github v0.1.0
```

Worktrees share branch refs, so after this your main checkout's local variant branches already match the pushed ones. `git switch -C` resets each local variant branch to `origin` first. Push any unpushed work on a variant branch before you start, or `-C` will discard it.

## 9. Publish to GitHub Pages

The repo has no GitHub workflows, so the site is published by hand: the built files go on a `gh-pages` branch, and GitHub serves that branch as-is. Publish from `main` only.

First time, from the repo root:

```sh
rm -rf site && uv run --group docs zensical build --clean
touch site/.nojekyll    # without it, Pages runs Jekyll, which drops paths starting with _
git worktree add --orphan -b gh-pages ../pages    # git 2.42+
cp -r site/. ../pages/
cd ../pages && git add -A && git commit -m "Publish docs" && git push -u github gh-pages
cd -
```

Then, in the repository's **Settings → Pages**, set **Source** to **Deploy from a branch**, branch `gh-pages`, folder `/ (root)`. The site appears at `site_url` from `zensical.toml`.

Every later publish:

```sh
rm -rf site && uv run --group docs zensical build --clean && touch site/.nojekyll
cd ../pages && git rm -rq . && cp -r ../pypackaging-tutorial/site/. .
git add -A && git commit -m "Publish docs"; git push
cd -
```

`git rm -rq .` empties the branch first, so pages removed from the guide disappear from the site. `gh-pages` goes to `github` only: Gitea has no Pages. If nothing changed, `git commit` says so and the push is a no-op. `../pages` is a worktree of this repo; keep it, or recreate it with `git worktree add ../pages gh-pages`.

## 10. Releasing

Tags are `vX.Y.Z`, on `main` only, and version the tutorial. No workflow runs on a tag and nothing is published: `tkc-packdemo` is a teaching package. Docs are published by hand (section 9).

Publishing practice belongs to the reader: exercise 12 uploads to an ephemeral pypiron (see the appendix) or another development index. Never publish `tkc-packdemo` to PyPI or TestPyPI.

## 11. PR checklist

- [ ] Checks pass (section 6), including the installed-wheel test.
- [ ] The docs build cleanly, with no warnings.
- [ ] Branch diffs stay minimal; variants still differ from `main` only by their change.
- [ ] New commands were run and their output verified.
