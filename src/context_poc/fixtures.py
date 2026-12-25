"""Export pinned Git blobs and construct clean agent workspaces."""

from __future__ import annotations

import json
import difflib
from pathlib import Path
import shutil
import subprocess

from .config import Config, RunSpec
from .evidence import inventory, sha256, write_json


def git(repository: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "--no-pager", "-C", str(repository), *args],
        capture_output=True, check=True,
    ).stdout


def export_fixtures(config: Config, source: Path) -> dict[str, object]:
    revision = config.raw["reference"]["revision"]
    prefixes = {
        "harness-poc/fixtures/deploycheck/base": config.base,
        "harness-poc/fixtures/deploycheck/scenarios/s2-duplicate-services/overrides":
            config.root / "context-poc" / "fixtures" / "deploycheck" / "scenarios" /
            "t1-duplicate-services" / "overrides",
    }
    files = []
    for prefix, destination in prefixes.items():
        tracked = git(source, "ls-tree", "-r", "--name-only", revision, "--", prefix)
        if not tracked.strip():
            raise ValueError(f"no tracked fixture files at {revision}:{prefix}")
        for name in tracked.decode("utf-8").splitlines():
            relative = Path(name).relative_to(Path(prefix))
            if ".." in relative.parts:
                raise ValueError(f"invalid Git fixture path: {name}")
            target = destination / relative
            content = git(source, "show", f"{revision}:{name}")
            if target.exists() and target.read_bytes() != content:
                raise FileExistsError(f"refusing to overwrite modified fixture: {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            files.append({
                "source": name, "destination": target.relative_to(config.root).as_posix(),
                "sha256": sha256(target),
            })
    provenance = {
        "repository": config.raw["reference"]["repository"], "revision": revision,
        "files": files,
    }
    write_json(config.base.parent / "provenance.json", provenance)
    return provenance


def verify_fixtures(config: Config) -> None:
    path = config.base.parent / "provenance.json"
    if not path.is_file():
        raise ValueError("fixtures are not prepared; run context-poc prepare first")
    provenance = json.loads(path.read_text(encoding="utf-8"))
    if provenance["revision"] != config.raw["reference"]["revision"]:
        raise ValueError("prepared fixture revision differs from the configuration")
    expected = {}
    for record in provenance["files"]:
        target = (config.root / record["destination"]).resolve()
        if not target.is_relative_to(config.root) or sha256(target) != record["sha256"]:
            raise ValueError(f"fixture integrity mismatch: {record['destination']}")
        expected[target] = record["sha256"]
    for directory in (config.base, *(s.overlay for s in config.scenarios if s.overlay)):
        actual = {directory / name: digest for name, digest in inventory(directory).items()}
        tracked = {name: digest for name, digest in expected.items() if name.is_relative_to(directory)}
        if actual != tracked:
            raise ValueError(f"unexpected files in prepared fixture: {directory}")


def copy_source(source: Path, destination: Path) -> None:
    for relative in inventory(source):
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / relative, target)


def prepare_workspace(config: Config, spec: RunSpec, workspace: Path) -> None:
    workspace.mkdir(parents=True, exist_ok=False)
    copy_source(config.base, workspace)
    if spec.scenario.overlay:
        copy_source(spec.scenario.overlay, workspace)
    shutil.copyfile(spec.scenario.task, workspace / "TASK.md")
    (workspace / "CHANGELOG.md").write_text("# Changelog\n\n## Unreleased\n", encoding="utf-8")
    if spec.condition.instructions:
        shutil.copyfile(spec.condition.instructions, workspace / "AGENTS.md")
    (workspace / ".gitignore").write_text(
        "__pycache__/\n.pytest_cache/\n*.py[cod]\n", encoding="utf-8",
    )
    git(workspace, "init", "-q")
    git(workspace, "-c", "core.autocrlf=false", "add", ".")
    git(
        workspace, "-c", "user.name=Context PoC", "-c",
        "user.email=context-poc@example.invalid", "-c", "commit.gpgsign=false",
        "commit", "-q", "-m", "Scenario baseline",
    )


def capture_diff(initial: Path, final: Path, output: Path) -> None:
    before, after = inventory(initial), inventory(final)
    chunks = []
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) == after.get(name):
            continue
        old = (initial / name).read_bytes() if name in before else b""
        new = (final / name).read_bytes() if name in after else b""
        try:
            old_text, new_text = old.decode("utf-8"), new.decode("utf-8")
        except UnicodeDecodeError:
            chunks.append(f"Binary files a/{name} and b/{name} differ\n")
            continue
        chunks.extend(difflib.unified_diff(
            old_text.splitlines(keepends=True), new_text.splitlines(keepends=True),
            fromfile=f"a/{name}" if name in before else "/dev/null",
            tofile=f"b/{name}" if name in after else "/dev/null",
        ))
    output.write_text("".join(chunks), encoding="utf-8")
