# Ephemeral pypiron

A throwaway private index on your machine, so [exercise 12](../exercises.md#12-publish-and-consume) needs no account anywhere. **For testing only.** Nothing here is hardened or persistent.

[pypiron](https://pypiron.com/) is a small package index server. This page runs it with Podman: no volume, so the data dies with the container, and the port is bound to `127.0.0.1` only.

## Start it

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

The digest is the multi-arch index for pypiron `v0.0.33` (the image's `org.opencontainers.image.version` label). pypiron publishes no version tag that was verifiable at the time of writing. To follow the newest build instead, use `ghcr.io/blackthorn-interstellar/pypiron:latest`.

| Variable | Purpose |
|---|---|
| `PYPIRON_ADMIN_PASS` | Admin credential (user `admin`). Setup, mirror, delete, yank. |
| `PYPIRON_UPLOADER_USER`, `PYPIRON_UPLOADER_PASS` | Upload-only credential. This is what a publisher should use. |
| `PYPIRON_PROXY_UPSTREAM` | Fetch anything not hosted here from PyPI, so one index serves your package and its dependencies (`rich`). |

No `PYPIRON_READ_*` variables are set, so reads are anonymous. If you set a user without its password (or the reverse), pypiron refuses to start.

Check that it is up:

```console
$ curl -fsS http://127.0.0.1:8080/health
{"status":"ok"}
$ curl -fsS http://127.0.0.1:8080/ready
{"status":"ready"}
```

## What the exercise uses

| Thing | Value |
|---|---|
| Upload URL | `http://127.0.0.1:8080/legacy/` |
| Index URL | `http://127.0.0.1:8080/simple/` |

```sh
export UV_PUBLISH_URL=http://127.0.0.1:8080/legacy/
export UV_PUBLISH_USERNAME=uploader
export UV_PUBLISH_PASSWORD="$PYPIRON_UPLOADER_PASS"
```

## Notes

- Logs: `podman logs -f pypiron`.
- Plain HTTP is fine here because the port is loopback only. Never publish this port or reuse the pattern across a network.
- The proxy holds back third-party releases newer than 7 days (`PYPIRON_EXCLUDE_NEWER`, default `7`). If a dependency's newest release is that fresh, the resolver picks an older one. Set `-e PYPIRON_EXCLUDE_NEWER=""` to disable.
- Uploads are immutable per filename: pypiron refuses to replace an existing file, even with identical bytes. Exercise 12 shows the error.
- A persistent variant needs a volume mounted at `PYPIRON_DATA_DIR` (the image sets `/data`; it runs as a non-root user). That is out of scope here. See the [pypiron configuration reference](https://pypiron.com/reference/configuration/).

## Tear down

```sh
podman stop pypiron
```

With `--rm`, stopping deletes the container and everything uploaded to it. Confirm with `podman ps -a`.
