from __future__ import annotations

import netrc
import os

# `wandb login` saves the W&B cloud key under this name since wandb 0.31.
_FORGE_NETRC_MACHINE = "api.forge.coreweave.com"


# The pinned Forge SDK only looks up `api.wandb.ai` by default. The new name is
# tried only in the default setup, with no key or server variable set.
def forge_netrc_api_key() -> str | None:
    if any(
        name in os.environ for name in ("WANDB_API_KEY", "WANDB_BASE_URL", "WF_TRACE_SERVER_URL")
    ):
        return None
    try:
        credentials = netrc.netrc().hosts.get(_FORGE_NETRC_MACHINE)
    except (OSError, netrc.NetrcParseError):
        return None
    return credentials[2] if credentials else None
