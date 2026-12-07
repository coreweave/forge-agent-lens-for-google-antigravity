# Changelog

All notable changes to this project are documented here. The project follows
[Semantic Versioning](https://semver.org/).

## [0.2.2](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/compare/v0.2.1...v0.2.2) (2026-12-07)


### Bug Fixes

* find the API key saved by current wandb login ([#19](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/19)) ([49fd3df](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/49fd3df7a01ec2124a0e96a7e862a32289ec665d))

## [0.2.1](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/compare/v0.2.0...v0.2.1) (2026-12-01)


### Bug Fixes

* keep turns exported without content out of later history ([#15](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/15)) ([9ac70bd](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/9ac70bd1177eb10c454343a893bb200f62053e95))
* link traces on CoreWeave Forge ([#18](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/18)) ([cb6f02c](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/cb6f02c37f29477c73705a6975caf30b84f378c8))

## [0.2.0](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/compare/v0.1.4...v0.2.0) (2026-11-20)


### ⚠ BREAKING CHANGES

* `agy plugin disable|enable|uninstall` now take `forge-agent-lens`.

### Features

* make the bundled Stop hook work without the CLI installer ([#12](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/12)) ([82ccf81](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/82ccf81db80f816d3e6aa68dbcd38f6a9382d09c))
* rename the plugin to forge-agent-lens and add Marketplace listing assets ([#13](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/13)) ([38ec0df](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/38ec0dfe70ee71da47aae19c4b3a6cb7d50fe4f8))

## [0.1.4](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/compare/v0.1.3...v0.1.4) (2026-11-09)


### Features

* add Antigravity Marketplace metadata to the plugin manifest ([#8](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/8)) ([0105b16](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/0105b163659ebf30b2b2f60febaf0523b5061885))


### Documentation

* add a Releases section to the README ([#7](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/7)) ([41b1b43](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/41b1b43dd8ea4b2baff4906ed1373199339aaa6b))

## [0.1.3](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/compare/v0.1.2...v0.1.3) (2026-10-08)


### Documentation

* rewrite the README and release with release-please ([#4](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/issues/4)) ([9f9d6a2](https://github.com/coreweave/forge-agent-lens-for-google-antigravity/commit/9f9d6a2aaafca6c628aef44c587d417bdbf86c20))

## [0.1.2] - 2026-09-29

### Added

- `uvx forge-agent-lens-for-google-antigravity@latest install` registers the
  plugin through `agy plugin install`, checks `uvx`, the destination, and the
  W&B API key, and prints the project's Agent Lens link. Pin a version with
  `@X.Y.Z`.
- `forge-agent-lens-for-google-antigravity --version`.
- The hook logs a link to the conversation after each exported turn, and logs
  a warning instead of exiting silently when `FORGE_TRACE_PROJECT` is unset.

### Changed

- When run from a terminal without a command, the executable prints usage and
  exits instead of waiting for a hook payload on stdin.
- A plugin registered by `install` runs its Stop hook as
  `uvx forge-agent-lens-for-google-antigravity@X.Y.Z`, so the executable no
  longer needs to be installed on `PATH`. Run from an editable checkout,
  `install` points the hook at the checkout's executable; run through
  `uvx --from <path or URL>`, the hook reruns that source.
- The plugin files moved from `plugin/` into the Python package
  (`src/forge_antigravity/plugin/`) so the wheel ships them. Release archive
  contents are unchanged, and the archive's hook still runs the executable on
  `PATH`.

## [0.1.1] - 2026-09-29

### Changed

- Release plugin archives are named without the version, so the latest plugin
  is always at `releases/latest/download/forge-agent-lens-for-google-antigravity-plugin.zip`.
- The README installs the hook executable from PyPI and the plugin from the
  latest GitHub release.

## [0.1.0] - 2026-09-29

### Added

- An Antigravity plugin that exports each newly completed turn from the
  fully-idle `Stop` hook.
- Forge SDK spans for the root agent, LLM chat, tool executions, and delegated
  sub-agents, with one trace per turn and a shared Antigravity conversation ID.
- `forge.integration.*` provenance and Antigravity workspace, execution, and
  termination attributes alongside Forge's standard `gen_ai.*` attributes.
- Transcript stabilization, retry-safe SDK-flush checkpoints, environment-based
  content controls, and fail-open export behavior.
- A network-isolated local smoke example and unit, integration, privacy,
  packaging, and plugin tests.
- CI across Python 3.10 through 3.14 and tag-triggered publishing to PyPI and
  GitHub Releases.

### Changed

- Install the Forge SDK from PyPI (`coreweave==0.1.0b0`) instead of a Git checkout.

### Export boundary

- Prompt, response, reasoning, tool, and sub-agent delegation content is
  exported only when it is present in Antigravity's transcript.
- Token usage, exact model request settings, response IDs, and delegated
  sub-agent internals are not exposed by the transcript and are not synthesized.

[0.1.2]: https://github.com/coreweave/forge-agent-lens-for-google-antigravity/releases/tag/v0.1.2
[0.1.1]: https://github.com/coreweave/forge-agent-lens-for-google-antigravity/releases/tag/v0.1.1
[0.1.0]: https://github.com/coreweave/forge-agent-lens-for-google-antigravity/releases/tag/v0.1.0
