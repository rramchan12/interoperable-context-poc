"""Evidence serialization, input inventories, and bounded subprocesses."""

from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Iterable

import psutil


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_csv(path: Path, columns: list[str], rows: Iterable[dict[str, Any]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="raise")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(directory: Path, *, exclude: tuple[str, ...] = ()) -> dict[str, str]:
    result = {}
    for path in sorted(directory.rglob("*")):
        if path.relative_to(directory).parts[0] in exclude:
            continue
        if any(part in {".git", "__pycache__", ".pytest_cache"} for part in path.parts):
            continue
        if path.is_symlink() or path.resolve() != path.absolute():
            raise ValueError(f"linked evidence paths are not supported: {path}")
        if path.is_file():
            result[path.relative_to(directory).as_posix()] = sha256(path)
    return result


def tree_hash(directory: Path) -> str:
    return hashlib.sha256(json.dumps(inventory(directory), sort_keys=True).encode()).hexdigest()


def _stop_processes(processes: list[psutil.Process]) -> None:
    for process in processes:
        try:
            process.terminate()
        except psutil.NoSuchProcess:
            continue
    _, alive = psutil.wait_procs(processes, timeout=2)
    for process in alive:
        try:
            process.kill()
        except psutil.NoSuchProcess:
            continue
    _, remaining = psutil.wait_procs(alive, timeout=2)
    if remaining:
        raise RuntimeError(f"could not stop owned processes: {[p.pid for p in remaining]}")


@dataclass(frozen=True)
class ProcessResult:
    exit_code: int | None
    seconds: float
    status: str
    error: str | None = None


def run_process(
    command: list[str],
    cwd: Path,
    stdout: Path,
    stderr: Path,
    timeout: float,
    env: dict[str, str] | None = None,
) -> ProcessResult:
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    started = time.monotonic()
    with stdout.open("wb") as out, stderr.open("wb") as err:
        try:
            process = subprocess.Popen(
                command, cwd=cwd, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                env=env, shell=False,
            )
        except OSError as exc:
            return ProcessResult(None, time.monotonic() - started, "launch_failure", str(exc))
        owned: dict[int, psutil.Process] = {}
        try:
            owned[process.pid] = psutil.Process(process.pid)
        except psutil.NoSuchProcess:
            pass

        def capture_children() -> None:
            for parent in tuple(owned.values()):
                try:
                    owned.update({child.pid: child for child in parent.children(recursive=True)})
                except psutil.NoSuchProcess:
                    continue

        def cleanup() -> None:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            _stop_processes([p for pid, p in reversed(tuple(owned.items())) if pid != process.pid])

        try:
            while True:
                capture_children()
                remaining = timeout - (time.monotonic() - started)
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, timeout)
                try:
                    process.wait(timeout=min(remaining, 0.05))
                    break
                except subprocess.TimeoutExpired:
                    if time.monotonic() - started >= timeout:
                        raise
        except subprocess.TimeoutExpired:
            cleanup()
            return ProcessResult(process.returncode, time.monotonic() - started, "timeout")
        except KeyboardInterrupt:
            cleanup()
            raise
        cleanup()
    return ProcessResult(
        process.returncode, time.monotonic() - started,
        "completed" if process.returncode == 0 else "agent_failure",
    )


def python_environment() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    return env
