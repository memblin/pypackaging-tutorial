# Ephemeral pypiron

A throwaway private index on your machine, so [exercise 12](../exercises.md#12-publish-and-consume) needs no account anywhere. **For testing only.**

[pypiron](https://pypiron.com/) is a small package index server. Run it with Podman: no volume (data dies with the container), port bound to `127.0.0.1` only.

```sh
export PYPIRON_ADMIN_PASS="$(openssl rand -hex 16)"
export PYPIRON_UPLOADER_PASS="$(openssl rand -hex 16)"
podman run --rm -d --name pypiron \
  -p 127.0.0.1:8080:8080 \
  -e PYPIRON_ADMIN_PASS \
  -e PYPIRON_UPLOADER_USER=uploader -e PYPIRON_UPLOADER_PASS \
  -e PYPIRON_PROXY_UPSTREAM=https://pypi.org \
  ghcr.io/blackthorn-interstellar/pypiron@sha256:fe3d0507e71b4b2e367634375af74eb26c930029ec99861aa20026e49728bcde
```

The digest is the multi-arch index for pypiron `v0.0.33`. No version tag was verifiable; to follow the newest build use `ghcr.io/blackthorn-interstellar/pypiron:latest`.

| Variable | Purpose |
|---|---|
| `PYPIRON_ADMIN_PASS` | Admin credential (user `admin`): setup, mirror, delete, yank. |
| `PYPIRON_UPLOADER_USER`, `PYPIRON_UPLOADER_PASS` | Upload-only credential for publishers. |
| `PYPIRON_PROXY_UPSTREAM` | Serve anything not hosted here from PyPI, so one index serves your package and `rich`. |

No `PYPIRON_READ_*` variables, so reads are anonymous. A user without its password (or the reverse) stops pypiron starting.

```console
$ curl -fsS http://127.0.0.1:8080/health
{"status":"ok"}
$ curl -fsS http://127.0.0.1:8080/ready
{"status":"ready"}
```

Upload URL `http://127.0.0.1:8080/legacy/`, index URL `http://127.0.0.1:8080/simple/`. Export what exercise 12 uses:

```sh
export UV_PUBLISH_URL=http://127.0.0.1:8080/legacy/
export UV_PUBLISH_USERNAME=uploader
export UV_PUBLISH_PASSWORD="$PYPIRON_UPLOADER_PASS"
```

- Logs: `podman logs -f pypiron`.
- Plain HTTP is acceptable on loopback only.
- The proxy holds back third-party releases newer than 7 days (`PYPIRON_EXCLUDE_NEWER`, default `7`); set it to `""` to disable.
- Uploads are immutable per filename; exercise 12 shows the error.
- Persistent variant: mount a volume at `PYPIRON_DATA_DIR` (the image uses `/data`, as a non-root user). Out of scope; see the [configuration reference](https://pypiron.com/reference/configuration/).

Tear down with `podman stop pypiron`. With `--rm` that deletes everything uploaded; confirm with `podman ps -a`.
