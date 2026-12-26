# MCP Servers Usable by Individuals (mcp-index)

[日本語版 README](README.md)

A static index of public MCP servers that individuals can actually use, searchable by field,
API-key requirement, and transport. It aims at a form individuals can query for everyday and
research purposes: public data, statistics, geography, weather, academia, medicine,
population, policy, elections, and more.

The site UI is bilingual (Japanese by default; English via the header switch, `?lang=en`,
or `en.html`). The hand-written annotations themselves remain in Japanese; in English mode
only entry titles and the field / key / transport labels are translated, with a notice that
the annotation body is in Japanese.

## Two-layer structure

1. **Hand-written layer** (`data/annotations.json`): a few dozen entries in fields relevant
   to personal use, hand-checked for how to obtain a key, whether personal use is allowed,
   review periods, and cautions.
2. **Machine layer** (`data/registry-index.json`): a daily sync of the official MCP Registry,
   with transport and key requirement judged mechanically from each `server.json` declaration.

Existing directories (Glama, mcp.so, PulseMCP, etc.) are aimed at developers and do not
organise personal-use eligibility or key-acquisition steps. This index does not compete on
coverage; it adds the missing axis as a small hand-written layer.

## Operating policy

- **Minimal operation**: only a daily GitHub Actions sync plus static GitHub Pages hosting.
  No always-on server. If a sync fails, publishing continues with the existing index, so the
  site degrades into a stale index rather than going down.
- **No key custody**: this site does not obtain API keys on your behalf, hold them, or broker
  connections. Connecting and authenticating happen between you and the provider. Never hand
  your own key to a third-party remote server.
- **No warranty**: listed information is as of the time it was checked; accuracy and
  continuity are not guaranteed. Check the provider and its terms before connecting.
  Machine judgements of key requirement rest on self-declarations, and OAuth-based servers
  may be misjudged as "no key needed", so they are marked "as declared".

## Forking is welcome

Copy it and fork it — that is fine, and encouraged. If this index is useful in another
language, field, or community, fork the repository and run your own copy rather than waiting
for this one to grow. The operating model (daily sync + static hosting, no key custody) is
designed to be copied as-is. Attribution under the licence below is all that is asked.

## Data sources and licence

- Official registry metadata: [Official MCP Registry](https://registry.modelcontextprotocol.io)
  (CC0 1.0). CC0 covers the metadata only, not the licences of the packages or data it
  points to. The official registry is currently in preview; breaking changes and data
  resets are possible.
- Hand-written annotations: see the source URL on each entry. The annotation text is
  published under **CC BY 4.0**.
- The registry's rate-limit figures are not officially published, so syncing is daily, with
  page intervals and backoff.

## How annotations are written

The hand-written layer originates from a research memo,
`mcp-servers-personal-2026-12-27.md` (60 entries). `scripts/parse_annotations.py` splits it
by `### N-M. Title【kind】` headings and extracts provider / what it does / transport /
API key / outlook with Muse / source into `data/annotations.json`.

Rules for adding or editing annotations:

- Write only what has been checked; mark anything unchecked as "unconfirmed" (do not fill
  gaps by guessing).
- Call something "official" only when the provider domain or official GitHub organisation
  confirms it; otherwise mark it community-made.
- For key acquisition, record the application URL, review period, whether it is free, and
  whether an individual category exists.
- Explicitly note entries where search content passes through a third-party server, or that
  touch personal health records.
- Never include personal information, tokens, or API keys.

## Building and checking locally

```sh
python3 scripts/parse_annotations.py   # research memo -> data/annotations.json
python3 scripts/sync_registry.py --max-pages 2   # sync official registry (few pages for a trial)
python3 scripts/build_site.py          # site/ + data/ -> dist/
python3 -m http.server -d dist 8000    # check at http://localhost:8000 (English: /?lang=en or /en.html)
```

## Publishing (GitHub)

1. Create a public repository and push this directory.
2. Settings → Pages → Source: "GitHub Actions".
3. Run `sync-and-publish` manually from the Actions tab and check the published URL.
4. After that, the daily schedule syncs and republishes automatically.

Unconfirmed: the official registry's rate-limit figures, its current exact entry count,
its GA timing, and what changes in the v1 API.
