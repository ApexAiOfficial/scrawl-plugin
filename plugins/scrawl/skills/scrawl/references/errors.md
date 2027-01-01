# Scrawl errors: codes, statuses, CLI exit codes and what to do

Read this when a Scrawl MCP tool or `scrawl` command fails. The same server codes reach both routes:

- **MCP tool error:** the text starts with `[code]`, then the message, then `Fix:` and a remedy.
- **CLI:** stderr shows `error: [code] message (request req_…)`; the exit code is in the last column.
  The CLI already retries rate limits and transient gateway errors when their Retry-After (seconds or an HTTP
  date) is 60 s or less. A longer one is reported at once with its Retry-After, never retried early.

## API codes

| Code | HTTP | CLI exit | Meaning | What to do |
| --- | --- | --- | --- | --- |
| `unauthorized` | 401 | 3 | The API key is missing, invalid or revoked | Ask the user to set a valid key (setup skill); never guess or retry |
| `forbidden` | 403 | 3 | The key lacks the scope this call needs, or Scrawl refuses this feature for the account (for example a custom AI endpoint on a hosted account) | Name the operation; the user needs a key with that scope from ApexAi |
| `account_not_active` | 403 | 3 | The key's hosted account cannot act now: it is suspended or banned, or its owner has not accepted the Trust Pledge (or its current terms) | Tell the user; the account owner resolves it where the account is managed (the `Fix:` text says how); nothing to retry |
| `bad_request` | 400 | 5 | The request was refused as it stands (the code is `error` when there is no more specific one) | Read the message; fix the request |
| `dispatch_refused` | 400 | 5 | A gate refused the job (for example, a crawl target the key may not use) | List the allowed crawl targets; do not retry the same call |
| `egress_required` | 400 | 5 | The job needs the user's own proxy, tested, and there is none (or it has not passed); nothing was sent | Load the **setup** skill, step 4: the user sets the proxy, then `scrawl proxy test` |
| `insufficient_credits` | 402 | 5 | The hosted account cannot cover the job's credit hold | Show the balance; narrow the job or ask the user to add credits |
| `not_found` | 404 | 5 | Unknown, or not owned by this key | List jobs or datasets to find the right ID; never guess IDs |
| `method_not_allowed` | 405 | 5 | The route does not accept this HTTP method | Do not resend it; check that `SCRAWL_BASE_URL` is the ApexAPI base URL (`scrawl doctor`) |
| `conflict` | 409 | 5 | A request with the same idempotency key is still running, or the job it needs has not finished | Wait, then check the job list |
| `payload_too_large` | 413 | 5 | The request body is too large | Shorten the schema, instruction or URL list |
| `unsupported_media_type` | 415 | 5 | The request body's content type is not accepted | Do not resend it unchanged |
| `invalid_request` | 422 | 5 | Malformed or outside a bound | Check the arguments against the limits; fix and resend once |
| `budget_exceeded` | 422 | 5 | The estimate is above `max_credits`; nothing was reserved | Quote again; raise the cap only with the user's agreement, or narrow the job |
| `invalid_artifact_name`, `unsafe_artifact_path` | 422 | 5 | Not a file name from the job's artifact list | List the job's artifacts and use a listed name |
| `rate_limited` | 429 | 5 | Too many requests: per API key on ApexAPI (the CLI), per account on MCP | MCP: wait the Retry-After seconds, then retry once. CLI: a wait up to 60 s was already retried; a longer one is raised at once with its Retry-After: tell the user when to try again |
| `ai_daily_budget_exceeded` | 429 | 5 | The user's daily AI token budget on Scrawl is used up; it resets at 00:00 UTC | Tell the user when it resets (the Retry-After seconds); do not retry before |
| `too_many_active_jobs` | 429 | 5 | The account already has its maximum of running or queued jobs; or, for a browser render, the renderer is busy (the `Fix:` text says so) | Wait for a job to finish, or cancel one with the user's agreement; a busy renderer: retry in a few seconds |
| `internal_error` | 500 | 5 | Unexpected server failure, possibly after work started | List the jobs: if the work is there, follow it. If it is not, that proves nothing (one list shows at most 100): report the error with the request ID, and start the work again only if the user says so, because it may be charged twice |
| `submission_failed` | 500 | 5 | An earlier submit with this idempotency key failed, possibly after work started | List the jobs and follow the work if it is there; otherwise as for `internal_error`: submit again only if the user says so |
| `ai_auth`, `ai_quota`, `ai_rate_limited`, `ai_refused`, `ai_timeout`, `ai_unavailable`, `ai_bad_request`, `ai_context_overflow`, `ai_malformed_output`, `ai_endpoint_forbidden`, `ai_unsupported`, `ai_provider_error` | 502 | 5 | The user's own AI provider failed (`ai_unsupported`: the profile's model or endpoint does not support tool calls) | Report which (key, quota, limit, refusal, model, size); the user fixes the AI profile (setup skill) |
| `ai_kill_switch_engaged` | 503 | 5 | ApexAi has switched AI features off; no call reaches the AI provider. Profiles can still be listed and removed | Tell the user; only ApexAi can switch them on |
| `unavailable` | 503 | 5 | Something the operation needs is switched off, not configured or not running, for example AI features (`apex_scrapy_ai_status` reports `enabled` false) | Tell the user. Try again only when the message says to; AI features only ApexAi can turn on |
| `browser_unavailable` | 503 | 5 | Browser rendering is not available | Scrape with the static engine instead |
| `render_not_supported` | none | 5 | Raised by the CLI: `--browser` was asked for, but another engine rendered the result | Scrawl did not render it in a browser; use a plain scrape |
| `redirect_refused` | none | 5 | Raised by the CLI: the endpoint answered with a redirect, which is never followed, so the key goes to no other address | The user sets `SCRAWL_BASE_URL` to the API's final address |

Codes `scrawl local-fetch` reports itself (exit 5). Nothing was sent to Scrawl:

| Code | Meaning | What to do |
| --- | --- | --- |
| `link_local_refused` | The address is link-local or a cloud-metadata address | Do not fetch it (scrape skill) |
| `robots_disallowed` | robots.txt disallows the page | Tell the user; only they can take that responsibility (scrape skill) |
| `robots_unavailable` | robots.txt could not be read: it answered 429 or a server error, or redirected too often | Try later |
| `insecure_redirect` | The page redirects from https to http | Tell the user; it is not followed |
| `too_many_redirects` | More redirects than `--max-redirects` (default 5) | Ask the user for the final URL |
| `fetch_timeout`, `fetch_failed` | The page did not answer in time, or could not be fetched | Check the URL; try later |
| `empty_body` | The page answered with no body | Nothing to render |
| `payload_too_large` | The page is larger than `--max-bytes` or Scrawl's limit | Tell the user |

Codes only the MCP server reports:

| Code | Meaning | What to do |
| --- | --- | --- |
| `internal` | A tool failed unexpectedly, possibly after it started work | As for `internal_error`: list the jobs, and start the work again only if the user says so |
| `key_revoked` | The key was revoked | The user sets an active key |
| `listen_expired` | A listen stream reached its lifetime | The host listens again |
| `too_many_streams` | The account holds the maximum number of open listen streams | Close one first, for example another session that uses Scrawl |

## MCP connection errors (before any tool runs)

| HTTP | Body | Meaning | What to do |
| --- | --- | --- | --- |
| 401 | `unauthorized` | No `Authorization: Bearer` header reached the server | The plugin's API key is not set (setup skill) |
| 401 | `invalid_token` | The key was not accepted | The user sets a valid key; there is no browser sign-in |
| 429 | JSON-RPC error with `rate_limited` | Per-account requests-per-minute allowance used up | Wait the Retry-After seconds (about a minute if none is shown) |
| 503 | `temporarily_unavailable` | The server cannot check keys right now | Retry after a few seconds |
| none | connection refused or name not found | Nothing answers at the MCP URL | No Scrawl MCP endpoint answers at that URL: correct it, or use the CLI (setup skill) |

## Failed jobs

A job that ran and failed is returned as a result, not raised: `status` is failed, `error_code` says why, and
`error` or `failure_reason` explains it. The CLI exits 1 for it. Report the reason. Starting a job again is a new
job, which may be charged again, so ask the user first.

| `error_code` | Meaning | Can a new job help? |
| --- | --- | --- |
| `fetch_failed` | The page could not be fetched: a network error, a timeout or an error response | Yes, later |
| `job_timeout` | The job did not finish within its time limit | Yes, or with smaller limits |
| `interrupted` | The job stopped before it finished, for example on a service restart | Yes |
| `egress_unavailable` | The user's proxy could not be used, so the page was not fetched | Yes, after `scrawl proxy test` passes |
| `render_interrupted` | A scrape's JSON step was interrupted | Yes, or extract from the finished job |
| `preflight_denied` | Scrawl's destination policy refused the page before any fetch | No |
| `robots_disallowed` | The site's robots.txt refused the page | No |
| `settlement_failed` | The job's charge could not be settled or confirmed | Not before reading `failure_reason`, which says whether anything was charged |
| `internal_error` | Unexpected server failure | Only if the user says so, after checking the job list; report it |

An AI step that failed carries one of the `ai_*` codes above.

## CLI exit codes

| Exit | Meaning |
| --- | --- |
| 0 | Success |
| 1 | The job or a batch item failed; a map's start page was blocked; a download did not match its size or SHA-256 (it was not written), or the job's files are not available; `scrawl ai providers test main` failed |
| 2 | Usage error, or a file already exists where a download would go (nothing is overwritten) |
| 3 | Authentication or configuration: 401 or 403, no API key, an unusable base URL or AI key; in `scrawl doctor`, also a TLS failure, or no proxy that has passed its test |
| 4 | Still pending or running at the deadline: the job continues; follow it up with its ID |
| 5 | Any other API or connection error |

`scrawl job`, `scrawl jobs` and the other read commands exit 0 whatever state the job is in: read `status` in
their JSON.
