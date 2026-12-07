from __future__ import annotations

import argparse
import json
import netrc
import os
import shlex
import shutil

# The installer runs agy with a fixed argument list and never enables a shell.
import subprocess  # nosec B404
import sys
import sysconfig
import tempfile
from importlib.metadata import distribution
from importlib.resources import files
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import unquote, urlparse

from forge_antigravity import __version__, hook
from forge_antigravity.api_key import forge_netrc_api_key
from forge_antigravity.links import agents_url
from forge_antigravity.settings import (
    SETTINGS_DISPLAY_PATH,
    load_settings,
    save_environment_settings,
)

if TYPE_CHECKING:
    from importlib.abc import Traversable

_EXECUTABLE = "forge-agent-lens-for-google-antigravity"
# Versions up to 0.1.4 named the plugin after the package.
_LEGACY_PLUGIN = _EXECUTABLE


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog=_EXECUTABLE,
        description=(
            "Forge Agent Lens tracing for Google Antigravity. "
            "Without a command, runs the plugin's Stop hook on stdin."
        ),
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", metavar="command")
    commands.add_parser("install", help="install the Antigravity plugin and check trace settings")
    commands.add_parser("status", help="check the trace settings the Stop hook will use")
    command = parser.parse_args(argv).command
    if command == "install":
        return install()
    if command == "status":
        return status()
    if sys.stdin is not None and sys.stdin.isatty():
        parser.error(
            "expected a Stop hook payload on stdin; "
            f"to set up the plugin, run: {_EXECUTABLE} install"
        )
    hook.main()
    return 0


def install() -> int:
    agy = shutil.which("agy")
    if agy is None:
        print(
            f"{_EXECUTABLE}: agy is not on PATH; install the Antigravity CLI first", file=sys.stderr
        )
        return 1
    hook_command = _hook_command()
    with tempfile.TemporaryDirectory() as plugin:
        _write_plugin(Path(plugin), shlex.join(hook_command))
        completed = subprocess.run([agy, "plugin", "install", plugin], check=False)  # nosec B603
    if completed.returncode != 0:
        return completed.returncode
    _uninstall_legacy_plugin(agy)

    print(f"Installed the Antigravity plugin ({_EXECUTABLE} {__version__}).")
    try:
        if save_environment_settings():
            print(f"Saved trace settings from the environment to {SETTINGS_DISPLAY_PATH}.")
    except ValueError:
        pass  # _report_trace_settings reports the same unreadable settings file.
    runner = shutil.which(hook_command[0])
    _report(
        runner is not None,
        "Hook command",
        shlex.join(hook_command) if runner else f"{hook_command[0]} not on PATH: install uv",
    )
    _report_trace_settings(ready=runner is not None)
    return 0


def status() -> int:
    uvx = shutil.which("uvx")
    _report(uvx is not None, "uvx", uvx or "not on PATH: install uv")
    _report_trace_settings(ready=uvx is not None)
    return 0


def _report_trace_settings(*, ready: bool) -> None:
    try:
        settings = load_settings()
    except ValueError as error:
        _report(False, "Settings file", str(error))
        return

    url = agents_url(settings.project)
    from_file = f" ({SETTINGS_DISPLAY_PATH})"
    if url:
        detail = settings.project + (
            from_file if settings.project_source == "settings file" else ""
        )
    elif settings.project:
        detail = f"{settings.project!r} must be entity/project"
    else:
        detail = "not set: export FORGE_TRACE_PROJECT=entity/project"
    _report(url is not None, "Project", detail)

    host = urlparse(os.environ.get("WANDB_BASE_URL", "https://api.wandb.ai")).netloc
    key_source = _api_key_source(host)
    _report(
        key_source is not None,
        "W&B API key",
        key_source or f"not found: set WANDB_API_KEY or add {host} to ~/.netrc",
    )

    content = (
        "on: prompts, responses, reasoning, and tool I/O are exported"
        if settings.include_content
        else "off: only names and timing are exported"
    )
    if settings.include_content_source == "settings file":
        content += from_file
    _report(True, "Content capture", content)

    if url:
        print(f"View traces: {url}")
    if not ready or url is None or key_source is None:
        print(
            "Antigravity started outside a shell doesn't see shell exports. Put the project in "
            f"{SETTINGS_DISPLAY_PATH} and the API key in ~/.netrc."
        )


def _hook_command() -> list[str]:
    direct_url = distribution(_EXECUTABLE).read_text("direct_url.json")
    if direct_url is None:
        return ["uvx", f"{_EXECUTABLE}@{__version__}"]
    origin = json.loads(direct_url)
    if origin.get("dir_info", {}).get("editable"):
        # An editable install is a live checkout, so the hook runs its environment in place.
        return [str(Path(sysconfig.get_path("scripts")) / _EXECUTABLE)]
    # Any other local build may live in uvx's temporary cache, so the hook reruns its source.
    source: str = origin["url"]
    if vcs := origin.get("vcs_info"):
        source = f"{vcs['vcs']}+{source}@{vcs['commit_id']}"
    elif source.startswith("file://"):
        source = unquote(urlparse(source).path)
    return ["uvx", "--from", source, _EXECUTABLE]


def _write_plugin(destination: Path, command: str) -> None:
    _copy_tree(files("forge_antigravity") / "plugin", destination)
    hooks_path = destination / "hooks.json"
    hooks = json.loads(hooks_path.read_text(encoding="utf-8"))
    for handler in hooks["forge-agentlens"]["Stop"]:
        handler["command"] = command
    hooks_path.write_text(json.dumps(hooks, indent=2) + "\n", encoding="utf-8")


def _copy_tree(source: Traversable, destination: Path) -> None:
    destination.mkdir(exist_ok=True)
    for entry in source.iterdir():
        if entry.is_dir():
            _copy_tree(entry, destination / entry.name)
        else:
            (destination / entry.name).write_bytes(entry.read_bytes())


def _uninstall_legacy_plugin(agy: str) -> None:
    listed = subprocess.run(  # nosec B603
        [agy, "plugin", "list"], capture_output=True, check=False, text=True
    )
    try:
        names = {entry["name"] for entry in json.loads(listed.stdout)["imports"]}
    except (ValueError, LookupError, TypeError):
        return
    if _LEGACY_PLUGIN in names:
        subprocess.run([agy, "plugin", "uninstall", _LEGACY_PLUGIN], check=False)  # nosec B603


def _report(ok: bool, label: str, detail: str) -> None:
    print(f"{'✓' if ok else '✗'} {label:<20} {detail}")


def _api_key_source(host: str) -> str | None:
    # Mirrors the hook: WANDB_API_KEY, the Forge .netrc entry, then the SDK's W&B host lookup.
    if os.environ.get("WANDB_API_KEY"):
        return "WANDB_API_KEY"
    if forge_netrc_api_key():
        return "~/.netrc"
    try:
        credentials = netrc.netrc().authenticators(host)
    except (OSError, netrc.NetrcParseError):
        return None
    return "~/.netrc" if credentials and credentials[2] else None
