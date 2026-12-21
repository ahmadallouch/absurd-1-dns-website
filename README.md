# A website hosted in DNS

**Absurdity #1**, a series I post on [LinkedIn](https://www.linkedin.com/in/ahmad-allouch). All entries: [absurd.ahmadallouch.com](https://absurd.ahmadallouch.com)

**Live:** [dns.ahmadallouch.com](https://dns.ahmadallouch.com)

DNS maps names to IP addresses. It also supports TXT records, free-form text normally used to verify domain ownership. This site is stored in them, along with a game.

## How it works

```mermaid
flowchart LR
    A[Browser] -->|1. GET /| W[Worker<br/>17 lines]
    W -->|tiny loader| A
    A -->|2. DNS-over-HTTPS| R[(TXT records)]
    R -->|boot, meta, c0-c2| A
    A -->|3. join, base64 decode, gunzip| P[The site]
```

1. The Worker is 17 lines. It returns a small loader. None of the site lives there.
2. The loader resolves `boot.dns.ahmadallouch.com` over DNS-over-HTTPS. That record holds the next script.
3. The script reads `meta` for the chunk count, then fetches `c0` to `c2`: the site, gzipped, base64'd and split into 2,000-character TXT records. It joins them, decompresses, and writes the page.

Link previews come from DNS too. Crawlers don't run JavaScript, so the Worker resolves `og.dns.ahmadallouch.com` (`title|description`) and adds the Open Graph tags to the loader before sending it.

If a network blocks Cloudflare's resolver, the loader falls back to Google's, then to `/dns-query` on the Worker, a relay that only answers for this domain.

Try it from a terminal:

```bash
for i in 0 1 2; do dig +short TXT c$i.dns.ahmadallouch.com; done | tr -d '" \n' | base64 -d | gunzip
```

## The game is worse

DNS Breaker is a brick breaker, also loaded from DNS. It detects hits but has no bounce logic. Every bounce is a TXT lookup:

| Record | Answer | Meaning |
|---|---|---|
| `t.pn.hit.game.dns.ahmadallouch.com` | `vx=1 vy=-1` | hit the top of a brick, new direction |
| `4.bounce.game.dns.ahmadallouch.com` | `a=-6` | hit paddle zone 4, launch at -6° |

Edit a record and running games pick up the new physics within a couple of minutes (60 second TTL, 60 second refresh).

## Run it

```bash
python3 build.py                                       # dist/: worker, records, preview
open dist/preview.html                                 # local preview, no DNS needed
terraform -chdir=terraform init                        # once
terraform -chdir=terraform apply -var zone_id=...      # publish the 34 TXT records
npx wrangler deploy                                    # deploy the Worker
```

| File | What it is |
|---|---|
| `src/worker.js` | The whole server |
| `src/loader.html` | What the Worker sends. Resolves DNS, with fallbacks for networks that block it |
| `src/boot.js` | Stored in DNS. Fetches the chunks and renders the site |
| `src/site.html` | The site |
| `src/game.html` | DNS Breaker |
| `build.py` | Renders `src/` into `dist/` |
| `terraform/main.tf` | Publishes `dist/records.json` as TXT records |
