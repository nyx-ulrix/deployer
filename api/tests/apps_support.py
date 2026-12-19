"""Fake Docker/git CLI and app factory for the deployment tests (docs/DEPLOYMENTS.md)."""

from __future__ import annotations

import os
import secrets

from app.crypto import encrypt_secret
from app.models import App
from app.services import deployments
from app.services.app_runner import DockerCli, DockerError

FAKE_SHA = "a" * 40


class FakeDockerCli(DockerCli):
    """Records the call sequence; `fail_at = <step>` makes that step raise; `hooks[step]()` runs first."""

    def __init__(self):
        self.calls: list[tuple] = []
        self.fail_at: str | None = None
        self.hooks: dict[str, callable] = {}
        self.containers: dict[str, dict] = {}
        self.images: set[str] = set()
        self.dockerfiles: list[str] = []
        self.log_lines = ["hello from the app"]
        self.head = (FAKE_SHA, "Initial commit")
        self.leak = "nothing"  # text echoed into git output (tests put the token here)

    def _step(self, name: str, *args) -> None:
        self.calls.append((name, *args))
        if name in self.hooks:
            self.hooks[name]()
        if self.fail_at == name:
            raise DockerError(f"{name} failed (exit 1)", f"some output\ncontains {self.leak}\n")

    def steps(self) -> list[str]:
        return [c[0] for c in self.calls]

    # git
    def git_clone(self, url, branch, dest, *, token, on_line=None):
        self._step("clone", url, branch)
        os.makedirs(dest, exist_ok=True)
        if on_line:
            on_line(f"Cloning into '{dest}'... helper saw {token or self.leak}")

    def git_checkout(self, dest, sha, *, token, on_line=None):
        self._step("checkout", sha)
        self.head = (sha, "pushed commit")

    def git_head(self, dest):
        return self.head

    # docker
    def build(self, context, dockerfile, tag, *, on_line=None):
        self._step("build", tag)
        with open(dockerfile, encoding="utf-8") as fh:
            self.dockerfiles.append(fh.read())
        self.images.add(tag)
        if on_line:
            on_line("#1 [internal] load build definition")

    # docs/CLOUD.md: static build output and registry pushes
    site = {"index.html": "<h1>hi</h1>", "assets/app-1a2b3c4d.js": "console.log(1)", "logo.png": "png"}

    def export_dir(self, image, path, dest):
        self._step("export", image, path)
        for rel, text in self.site.items():
            os.makedirs(os.path.dirname(os.path.join(dest, rel)), exist_ok=True)
            with open(os.path.join(dest, rel), "w", encoding="utf-8") as fh:
                fh.write(text)
        try:  # a build that links to the worker's own files: never uploaded
            os.symlink(os.path.abspath(__file__), os.path.join(dest, "leak.txt"))
        except OSError:
            pass  # Windows without symlink rights

    def push(self, local_tag, remote, *, registry, username, password, config_dir, on_line=None):
        self._step("push", local_tag, remote, registry, username)
        self.passwords = [*getattr(self, "passwords", []), password]
        self.images.discard(local_tag)

    volumes: set[str] = set()

    def run_container(self, name, image, *, labels, env, memory=None, volume=None, clean_tmp=False):
        self._step("run", name, image)
        self.containers[name] = {
            "image": image,
            "labels": labels,
            "env": env,
            "memory": memory,
            "volume": volume,
            "clean_tmp": clean_tmp,
        }

    def volume_exists(self, name):
        return name in self.volumes

    def network_connect(self, network, container):
        self._step("connect", network, container)

    def remove_container(self, name):
        self._step("rm", name)
        self.containers.pop(name, None)

    def list_containers(self):
        return [
            {
                "name": n,
                "app": c["labels"].get("deployer.app", ""),
                "deployment": c["labels"].get("deployer.deployment", ""),
            }
            for n, c in self.containers.items()
            if "deployer.app" in c["labels"]  # like `docker ps --filter label=deployer.app`
        ]

    def remove_image(self, tag):
        self._step("rmi", tag)
        self.images.discard(tag)

    def list_images(self, repository):
        return [t.split(":", 1)[1] for t in self.images if t.startswith(repository + ":")]

    def wait_tcp(self, host, port, timeout):
        self.calls.append(("health", host, port))
        return self.fail_at != "health"

    def logs(self, container, *, since, tail):
        self._step("logs", container, since)
        return list(self.log_lines)

    # on-demand apps (services/ondemand.py)
    net: dict[str, str] = {}

    def running_containers(self):
        return [n for n, c in self.containers.items() if c.get("running", True) and "deployer.app" in c["labels"]]

    def start_container(self, name):
        self._step("start", name)
        self.containers[name]["running"] = True

    def stop_container(self, name):
        self._step("stop", name)
        self.containers[name]["running"] = False

    def net_io(self, names):
        return {n: self.net.get(n, "0B / 0B") for n in names}

    def caddy_container(self):
        return "deployer-caddy-1"

    def caddy_reload(self):
        self._step("reload")


def make_app(db, project, name="Shop", *, preset="node", env=None, token=None, **fields) -> App:
    app = App(
        project_id=project.id,
        name=name,
        slug=deployments.app_slug(db, project.id, name),
        repo_url="https://github.com/acme/shop",
        preset=preset,
        port=deployments.allocate_port(db),
        **fields,
    )
    deployments.set_env(app, env or {})
    deployments.rotate_webhook_secret(app)
    if token:
        app.repo_token_encrypted = encrypt_secret(token)
    db.add(app)
    db.commit()
    return app


def new_token() -> str:
    return "ghp_" + secrets.token_hex(12)
