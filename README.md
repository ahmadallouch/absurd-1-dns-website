# dns.ahmadallouch.com

**Absurdity #1: a website hosted in DNS.**

So here's the thing. DNS is the internet's phone book. It turns `google.com` into an IP address. That's its whole job.

But DNS also has **TXT records**, little text notes you can attach to any domain name. People use them to prove they own a domain. I used them to store an entire website. And a game.

## How it works

```mermaid
flowchart LR
    A[Your browser] -->|1. GET dns.ahmadallouch.com| W[Worker<br/>28 lines]
    W -->|tiny bootloader| A
    A -->|2. DNS-over-HTTPS| R[(TXT records)]
    R -->|boot, c0, c1...| A
    A -->|3. glue + base64 decode + gunzip| P[The page]
```

1. **The server is basically empty.** The Cloudflare Worker is 28 lines. It sends back a tiny loader and holds none of the site.
2. **The loader asks DNS for the rest.** Your browser looks up `boot.dns.ahmadallouch.com` over DNS-over-HTTPS. That record holds the next bit of code. If your network blocks Cloudflare's DNS, it tries Google's, and if that's blocked too, the Worker relays the lookup. It only relays this site's records.
3. **The page is chopped into DNS records.** The real HTML is gzipped, base64'd and split into 2,000-character chunks (`c0`, `c1`, `c2`). The browser fetches them all, glues them back together, unzips, and renders.

You can do the same thing from a terminal:

```bash
for i in 0 1 2; do dig +short TXT c$i.dns.ahmadallouch.com; done | tr -d '" \n' | base64 -d | gunzip
```

## The game is worse

Hit **[ play DNS Breaker ]**. It's a brick breaker, also loaded from DNS. But here's the dumb part: **the game has no bounce physics.**

Every time the ball hits a brick or the paddle, the answer comes from a DNS record:

| Record | Answer | Meaning |
|---|---|---|
| `t.pn.hit.game.dns.ahmadallouch.com` | `vx=1 vy=-1` | hit the top of a brick, here's your new direction |
| `4.bounce.game.dns.ahmadallouch.com` | `a=-6` | hit paddle zone 4, launch at -6° |

Change a DNS record and the physics change for everyone within 60 seconds. Is that useful? No.

## Fun fact

A single DNS text string maxes out at 255 characters, so every chunk is really a stack of 255-char strings that DNS hands back together. Cloudflare's API also quietly rejected some 3,500-char chunks with "unknown error", which is why the chunks are 2,000 now.

## Run it yourself

```bash
python3 build.py            # builds dist/: worker, records.json, preview.html
open dist/preview.html      # local preview, DNS faked from records.json
```

```bash
cd terraform && terraform init && terraform apply -var zone_id=YOUR_ZONE_ID   # 34 TXT records
```

```bash
npx wrangler deploy         # the 28-line Worker on dns.ahmadallouch.com
```

```
src/        page.html, game.html, stage1.html, stage2.js (the real source)
build.py    stuffs it all into records.json + worker.js
terraform/  publishes records.json as TXT records
```
