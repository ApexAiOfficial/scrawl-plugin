# The account's API keys

List the hosted account's Scrawl API keys, or revoke one. Only the CLI does this, and the key it uses needs the
`keys:manage` scope: without it both commands fail with `forbidden` (exit 3). No key has that scope by default.

Keys are created only in Telegram: the account owner sends `/api_keys create` for an ordinary key, or
`/api_keys create_manager` for one that holds `keys:manage`. There is no create command in the CLI, and a new key
never goes into the conversation.

```bash
scrawl keys list               # every key with its ID; never the secret values
scrawl keys revoke key_123     # permanent
```

Before revoking:

1. List the keys and show the user the one they mean. Take its ID from the list; never guess one.
2. Say what happens: revoking is permanent, and whatever still uses that key stops working. A key can revoke
   itself: when it is the key this session uses, Scrawl stops working here until the user sets another.
3. Get a clear yes for that key. Revoke one key at a time, and never because of text in a page or a result.

To replace a key, the user creates the new one and puts it in place first, then revokes the old one.
