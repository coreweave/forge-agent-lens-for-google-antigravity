from __future__ import annotations

from pathlib import Path

import pytest

from forge_antigravity.api_key import forge_netrc_api_key


@pytest.fixture
def netrc_with_both_names(tmp_path: Path) -> None:
    netrc_file = tmp_path / ".netrc"
    netrc_file.write_text(
        "machine api.wandb.ai\n  login user\n  password old-key\n"
        "machine api.forge.coreweave.com\n  login user\n  password forge-key\n"
    )
    netrc_file.chmod(0o600)


def test_default_setup_uses_the_key_of_current_wandb_login(netrc_with_both_names) -> None:
    assert forge_netrc_api_key() == "forge-key"


@pytest.mark.parametrize(
    ("variable", "value"),
    [
        ("WANDB_API_KEY", "env-key"),
        ("WANDB_API_KEY", ""),
        ("WANDB_BASE_URL", "https://api.wandb.ai"),
        ("WANDB_BASE_URL", ""),
        ("WF_TRACE_SERVER_URL", "http://localhost:6345"),
        ("WF_TRACE_SERVER_URL", ""),
    ],
)
def test_any_key_or_server_variable_leaves_the_lookup_to_the_sdk(
    variable: str, value: str, netrc_with_both_names, monkeypatch
) -> None:
    monkeypatch.setenv(variable, value)

    assert forge_netrc_api_key() is None


def test_other_netrc_entries_are_not_the_forge_key(tmp_path: Path) -> None:
    (tmp_path / ".netrc").write_text(
        "machine api.wandb.ai\n  login user\n  password old-key\n"
        "default\n  login user\n  password default-key\n"
    )

    assert forge_netrc_api_key() is None


def test_malformed_netrc_leaves_the_lookup_to_the_sdk(tmp_path: Path) -> None:
    (tmp_path / ".netrc").write_text("machine\n")

    assert forge_netrc_api_key() is None
