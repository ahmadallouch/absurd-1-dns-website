# 01 · A website hosted in DNS

**Absurdity #1** in a series I post on [LinkedIn](https://www.linkedin.com/in/ahmad-allouch). [See them all](..).

**Live:** [dns.ahmadallouch.com](https://dns.ahmadallouch.com)

DNS is the internet's phone book. It turns `google.com` into an IP address. It also has **TXT records**: little text notes attached to a domain name, normally used to prove you own it.

I stored an entire website in them. And a game.

## How it works

```mermaid
flowchart LR
    A[Browser] -->|1. GET /| W[Worker<br/>14 lines]
    W -->|tiny loader| A
    A -->|2. DNS-over-HTTPS| R[(TXT records)]
    R -->|boot, c0, c1, c2| A
    A -->|3. join, base64 decode, gunzip| P[The site]
```

1. **The server is basically empty.** The Worker is 14 lines and sends back a tiny loader. None of the site lives there.
2. **The loader asks DNS for the rest.** It looks up `boot.dns.ahmadallouch.com`, which holds the next bit of code.
3. **The site is chopped into DNS records.** The HTML is gzipped, base64'd and split into 2,000-character chunks. The browser fetches them, glues them together, unzips, and renders.

Try it from a terminal:

```bash
for i in 0 1 2; do dig +short TXT c$i.dns.ahmadallouch.com; done | tr -d '" \n' | base64 -d | gunzip
```

## The game is worse

**DNS Breaker** is a brick breaker, also loaded from DNS. It has no bounce physics. Every hit is a DNS lookup:

| Record | Answer | Meaning |
|---|---|---|
| `t.pn.hit.game.dns.ahmadallouch.com` | `vx=1 vy=-1` | hit the top of a brick, new direction |
| `4.bounce.game.dns.ahmadallouch.com` | `a=-6` | hit paddle zone 4, launch at -6° |

Change a record and the physics change for everyone within 60 seconds.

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
