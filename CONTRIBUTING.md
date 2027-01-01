# Contributing

Issues and pull requests are welcome. A security problem goes through [SECURITY.md](SECURITY.md), never into a
public issue.

## Run the checks

```bash
python -m pip install pytest "git+https://github.com/ApexAiOfficial/scrawl-sdk@py-v0.1.6#subdirectory=python"
SCRAWL_PLUGIN_REQUIRE_CLI=1 python -m pytest tests
claude plugin validate --strict .
claude plugin validate --strict ./plugins/scrawl
```

They need no Scrawl address and no key. [docs/testing.md](docs/testing.md) explains what the tests prove.

## Rules of the road

- **One plugin, two hosts.** Claude Code and Codex read the same skills. The manifests in `.claude-plugin` and
  `.codex-plugin` carry the same version.
- **The plugin is a guide to Scrawl's public tools.** A skill names only tools and arguments that stand in
  `contracts/mcp_tools.json`, and only commands that the Scrawl CLI has. The tests fail on any other.
- **The contract is copied, not edited.** `tools/sync_contract.py` takes it from a scrawl-sdk checkout and records
  where it came from.
- **Failing test first.** A fix comes with a test that fails without it. Never weaken an assertion to get a green run.
- **No secrets, no real hosts.** Use `.example` hosts and obviously fake keys.
- **Write it down.** Add a line to [CHANGELOG.md](CHANGELOG.md).

By contributing you agree that your contribution is licensed under the [Apache License 2.0](LICENSE).
