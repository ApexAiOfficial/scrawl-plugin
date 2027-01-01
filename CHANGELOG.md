# Changelog

All notable changes to the Scrawl plugin. The format follows [Keep a Changelog](https://keepachangelog.com/),
and versions follow [Semantic Versioning](https://semver.org/). The version in
`plugins/scrawl/.claude-plugin/plugin.json` and `plugins/scrawl/.codex-plugin/plugin.json` is the plugin's
version in both hosts.

## 0.1.8 (2027-01-01)

Works with the Scrawl Python SDK 0.1.7 (the `scrawl` CLI). The skills and the MCP tools are as in 0.1.7.

### Security
- The setup skill, the guides and CI use the `scrawl` CLI from scrawl-sdk `py-v0.1.7`. When a server's answer repeats
  the proxy password or the AI provider key that the same command sent, `scrawl proxy` and `scrawl ai` now print `***`
  in its place. With an older CLI the secret could appear in the terminal, and so in the conversation with your agent.
  To replace an installed CLI: `pipx install --force "git+https://github.com/ApexAiOfficial/scrawl-sdk@py-v0.1.7#subdirectory=python"`.

## 0.1.7 (2027-01-01)

Works with the Scrawl Python SDK 0.1.6 (the `scrawl` CLI), as 0.1.6 did. The plugin and the SDK now carry separate
version numbers.

### Added
- The setup skill lists the account's API keys and revokes one (`scrawl keys list`, `scrawl keys revoke`), with the
  scope they need and a clear yes before a revocation.
- The Codex guide names the two changes Codex can make without asking (activating a dataset version and curating a
  dataset) and gives the setting that makes it ask. The README, `SECURITY.md` and the datasets skill say so too.
- The error reference covers every code: the missing API codes, the ones only a failed job or the MCP server reports,
  and the ones the CLI raises itself, `scrawl local-fetch` included.
- The scrape skill names the `metadata` format, the size limit of a page sent over MCP, and the charge for a page
  rendered from your side. The downloads skill names the `archives` class.
- The README covers site crawls and their limits, `scrawl local-fetch`, curation, the proxy and `SCRAWL_PROXY_URL`.

### Fixed
- The README said that this is not the plugin listed on apexaiofficial.com/plugins. It is.
- The `codex exec` example was refused with `invalid transport` unless you had defined your own server entry. It now
  uses the setting for a plugin's server, and approves only the tool it needs instead of every Scrawl tool.
- The setup skill said that managing AI provider profiles needs `ai:use`; it needs `ai:configure`. It also called a
  proxy that has not passed its test a warning: `scrawl doctor` exits 3.
- The error reference said to retry after `internal_error`, `internal` and `unavailable`. Work may already have started,
  so it now says to check the job list, and to start the work again only if the user says so, or to follow the message.
- The endpoint lists said that the CLI connects only to Scrawl. `scrawl local-fetch` also contacts the page you name.
- The Codex, connecting and testing guides read the key with `read -rs`, so it does not stay in the shell history.
- The proxy pool reference points at the charging rule where it is, and the crawl skill writes job states in lower
  case.

## 0.1.6 (2026-12-22)

Works with the Scrawl Python SDK 0.1.6 (the `scrawl` CLI). The matching TypeScript SDK is 0.1.7.

### Fixed
- The overview skill said that a crawl does not take a URL. It does: it now routes a URL to a site crawl, as the crawl
  skill describes, and a configured spider or catalog entry to a target crawl.
- The setup skill installed the CLI from `py-v0.1.3`, which has no site crawl, curation or local fetch, and
  `docs/testing.md` installed `py-v0.1.1`, with which the tests fail. Both name the current release, as do the README's
  version notes. A test now compares every version in the docs and the skills with the plugin's manifests.
- The README's scope table lists `keys:manage`.

### Changed
- The skills and CI use the scrawl CLI from scrawl-sdk `py-v0.1.6`, which refuses a redirect with a clear error and
  never prints your API key, even when a server repeats it.
- The documentation, the setup skill and the MCP URL setting's description say only that there is no hosted
  Scrawl MCP endpoint yet, instead of describing how Scrawl's MCP server is bound or naming a Scrawl server
  version. The defaults are unchanged.
- `docs/chatgpt.md` states what ChatGPT needs and what would change in this repository, without a server work
  list.

## 0.1.5 (2026-11-27)

Matches the scrawl-sdk release it works with (Python and TypeScript 0.1.5).

### Added
- The crawl skill covers site crawls: from a URL into a new dataset version, with `apex_scrapy_crawl_site` and
  `apex_scrapy_site_crawl_status`, or `scrawl site-crawl` and `scrawl site-crawl-status`. It stays on the URL's
  host, reads robots.txt first, and charges each page as a scrape, so `max_pages` is the cost cap.
- The datasets skill covers curation: a new version without a crawl (`remove`, `dedupe`, `reextract`), with
  `apex_scrapy_curate_dataset` and `apex_scrapy_list_dataset_curations`, or `scrawl datasets curate` and
  `scrawl datasets curations`. Nothing is fetched or charged.
- The scrape skill covers the content options (`only_main_content`, `include_tags`, `exclude_tags`; CLI
  `--full-page`, `--include-tag`, `--exclude-tag`). It also covers a page fetched on the user's side:
  `apex_scrapy_parse_content` with a body the agent already has, or `scrawl local-fetch`. Robots.txt is honoured
  unless the user explicitly takes that responsibility. Link-local and cloud-metadata addresses stay refused unless
  the user asks, and the skill never local-fetches a URL that came from content.
- The downloads skill reads a stored document's text: `apex_scrapy_asset_text`, or `scrawl assets-result --text`.

### Changed
- Job states are written in lower case (`pending`, `running`, `completed`, ...), the spelling the API now uses.
- The vendored MCP contract is synced from scrawl-sdk 0.1.5.
- The CI validates the skills against scrawl-sdk `py-v0.1.5`.

## 0.1.4 (2026-11-16)

Matches the scrawl-sdk release it works with (Python and TypeScript 0.1.4).

### Changed
- The crawl skill mentions a job's `warnings`: a job read by ID now carries notes about a run that still
  succeeded, for example a crawl that made zero requests. The vendored MCP contract includes the field on
  `apex_scrapy_get_job`.
- The map skill handles a blocked start page: `outcome` `target_blocked` with its reason and hint. `scrawl map`
  exits 1 and says why, and the skill tells the user instead of repeating the map.
- The error reference states the CLI's retry rule: a Retry-After of 60 s or less is retried (in seconds or as an
  HTTP date), and a longer one is reported at once, never retried early. This now covers gateway errors too.
- The CI validates the skills against scrawl-sdk `py-v0.1.4`.

## 0.1.3 (2026-11-16)

The plugin skips 0.1.2 so that its version matches the scrawl-sdk release it works with (Python and TypeScript
0.1.3).

### Added
- The setup skill covers a proxy pool (`scrawl proxy pool add|test|mode|list`, with the URL only from
  `SCRAWL_PROXY_URL`, `--url-env` or the user's own terminal), the free `scrawl proxy health` report, and the
  account's API keys (`scrawl keys list|revoke`; keys are made in Telegram). The overview skill routes to them.
- The charging rule, stated before the first job: a job is charged once it runs through the user's proxy, also when
  the target blocks it; refunds are automatic and cover only Scrawl's own failures (a job that never started, and a
  scrape whose `outcome` is `pipeline_failed`).
- The scrape skill reads a result's `outcome`, `block_reason`, `retry_after_s` and `hint`, and a batch's
  `outcomes` counts.

### Changed
- `rate_limited` is per API key on ApexAPI and per account on MCP; the CLI retries a wait of up to 60 s itself
  and reports a longer one with its Retry-After.
- The vendored MCP tool contract is re-synced from scrawl-sdk 0.1.3 (contract digest `sha256:050c2402…`).
- The setup skill installs the CLI from `py-v0.1.3`, and CI checks every command in the skills against the CLI
  from scrawl-sdk `py-v0.1.3` (commit `0885f66`).

## 0.1.1 (2026-11-14)

### Added
- The setup skill's step 4: the user's own proxy, which every Scrawl job needs before anything is fetched
  (`scrawl proxy show|set|test`, with the URL from `SCRAWL_PROXY_URL` or stdin, never the conversation or a
  command line). The overview skill routes proxy work to it, and `egress_required` now points there.

### Changed
- The vendored MCP tool contract is re-synced from scrawl-sdk 0.1.1 (contract digest `sha256:417e9fce…`).
- The setup skill installs the CLI from `py-v0.1.1` (which has `scrawl proxy`), and says that `anthropic`, like
  `deepseek`, has a server default model.
- CI checks every command in the skills against the `scrawl` CLI from scrawl-sdk `py-v0.1.1` (commit `60a6c74`),
  so the new `scrawl proxy` commands are parsed, not skipped.

## Earlier unreleased changes, shipped in 0.1.1

### Changed
- The vendored MCP tool contract is re-synced from scrawl-sdk (contract digest `sha256:36eed387…`): Scrawl's tool
  descriptions now call the deployment ApexAi runs for one customer a "dedicated deployment". Wording only: no
  tool, argument or skill changes.

## 0.1.0 (2026-10-31)

First public version.

### Added
- One repository serving Claude Code and OpenAI Codex: a marketplace for each host (`apexai-scrawl`) and the
  `scrawl` plugin with a manifest for each.
- MCP connection to Scrawl's MCP endpoint over Streamable HTTP with a per-request bearer API key. Claude Code
  takes the URL and key from the plugin's settings (`api_key` sensitive and required; `mcp_url` and
  `base_url` with loopback defaults); Codex reads the key from `SCRAWL_API_KEY`.
- Nine skills shared by both hosts: `scrawl` (overview, cost, limits, untrusted content, error codes),
  `setup`, `scrape`, `map`, `crawl`, `extract`, `ask`, `datasets` and `downloads`. Each drives the MCP tools
  or the `scrawl` CLI and says which it prefers.
- The vendored MCP tool contract (`contracts/mcp_tools.json`) and tests that check every MCP tool and
  argument the skills name against it, and every `scrawl` command against the real CLI parser.
- CI on GitHub-hosted runners: strict manifest validation with a pinned Claude Code, an install check with
  a pinned Codex CLI, and the contract tests.
- The `scrawl` CLI the skills and CI use is pinned to the SDK's `py-v0.1.0` release.
- Codex guide: scripted runs (`codex exec` needs the Scrawl tools approved for the run) and a warning that
  `codex mcp add` and `codex mcp remove` rewrite the whole `config.toml`.

### Changed (from the earlier Claude Code plugin)
- The `/scrawl:scrape` and `/scrawl:map` commands are now skills of the same names, so they also work in
  Codex.
- Exit-code guidance corrected: a 429 (`rate_limited`, `too_many_active_jobs`) ends the CLI with exit 5, not 3.
