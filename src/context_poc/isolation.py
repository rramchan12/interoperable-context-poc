"""Clean CLI profiles and explicit Windows ProcessContainer policies."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys

from .config import Config
from .evidence import sha256, write_json


SHELL_TOOLS = ("powershell", "read_powershell", "stop_powershell", "list_powershell", "task_complete")
SYSTEM_ENVIRONMENT = {
    "SYSTEMROOT", "WINDIR", "COMSPEC", "PATH", "PATHEXT", "APPDATA",
    "LOCALAPPDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMDATA",
    "ALLUSERSPROFILE", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
    "OS", "SYSTEMDRIVE",
}


def clean_environment(profile: Path) -> dict[str, str]:
    env = {key: value for key, value in os.environ.items() if key.upper() in SYSTEM_ENVIRONMENT}
    for folder in ("home", "cache", "temp", "user"):
        (profile / folder).mkdir(parents=True, exist_ok=True)
    env.update({
        "USERPROFILE": str(profile / "user"), "HOME": str(profile / "user"),
        "TEMP": str(profile / "temp"), "TMP": str(profile / "temp"),
        "COPILOT_HOME": str(profile / "home"), "COPILOT_CACHE_HOME": str(profile / "cache"),
        "COPILOT_AUTO_UPDATE": "false", "COPILOT_PLUGIN_DIR_ONLY": "true",
        "COPILOT_TELEMETRY_DISABLED": "true", "USE_TGREP": "false",
        "PYTHONDONTWRITEBYTECODE": "1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    })
    return env


def runtime_paths(config: Config) -> tuple[Path, Path, Path]:
    runtime = config.raw["runtime"]
    paths = []
    for key in ("executable", "distribution_dir", "sandbox_executable"):
        value = runtime.get(key)
        if not isinstance(value, str) or not value:
            raise ValueError(f"real execution blocked: runtime.{key} is required")
        path = Path(os.path.expandvars(value))
        if not path.is_absolute():
            path = config.root / path
        paths.append(path.resolve(strict=True))
    executable, distribution, sandbox = paths
    if not executable.is_file() or not distribution.is_dir() or not sandbox.is_file():
        raise ValueError("invalid native runtime paths")
    for key, path in (("executable_sha256", executable), ("sandbox_sha256", sandbox)):
        if sha256(path) != runtime.get(key):
            raise ValueError(f"runtime integrity mismatch: {key}")
    return executable, distribution, sandbox


def cli_environment(config: Config, profile: Path) -> dict[str, str]:
    _, distribution, _ = runtime_paths(config)
    pwsh = shutil.which("pwsh")
    if pwsh is None:
        raise ValueError("PowerShell 7 is required")
    env = clean_environment(profile)
    env["COPILOT_CLI_DIST_DIR"] = str(distribution)
    write_json(profile / "home" / "settings.json", {
        "extensions": {"enabled": False},
        "skillDirectories": [],
        "sandbox": {
            "enabled": True, "allowBypass": False, "allowDevToolAccess": False,
            "addCurrentWorkingDirectory": True,
            "auth": {"git": False, "gh": False},
            "userPolicy": {
                "filesystem": {
                    "readonlyPaths": [str(Path(sys.executable).parent), str(Path(pwsh).parent)],
                    "readwritePaths": [], "deniedPaths": [],
                },
                "network": {"allowOutbound": False, "allowLocalNetwork": False},
                "capabilities": [],
            },
        },
    })
    return env


def grading_command(
    config: Config, command: list[str], cwd: Path, policy: Path,
    readonly: list[Path], timeout: float,
) -> tuple[list[str], dict[str, str]]:
    _, _, sandbox = runtime_paths(config)
    env = clean_environment(policy.parent / (policy.stem + "-profile"))
    env["PYTHONPATH"] = str(readonly[0])
    write_json(policy, {
        "version": "1.0.0", "containment": "processcontainer",
        "lifecycle": {"destroyOnExit": True, "preservePolicy": False},
        "process": {
            "commandLine": subprocess.list2cmdline(command), "cwd": str(cwd),
            "env": [f"{key}={value}" for key, value in sorted(env.items())],
            "inheritDefaultEnv": False, "timeout": int(timeout * 1000),
        },
        "filesystem": {
            "readonlyPaths": [str(Path(sys.executable).parent), *map(str, readonly)],
            "readwritePaths": [str(cwd), env["TEMP"]], "deniedPaths": [],
        },
        "network": {
            "egress": {"default": "deny"},
            "ingress": {"default": "deny", "hostLoopback": "deny"},
        },
        # Python's platform/WMI import initializes Win32, requiring isolated UI rather than disabled UI.
        "ui": {"disable": False, "clipboard": "none", "injection": False},
        "processContainer": {
            "capabilities": [],
            "ui": {"isolation": "container", "desktopSystemControl": False, "ime": False},
        },
    })
    return [str(sandbox), str(policy)], env
