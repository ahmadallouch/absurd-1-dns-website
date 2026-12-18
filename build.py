import base64, gzip, json, pathlib

CFG = {
    "domain":   "dns.ahmadallouch.com",
    "name":     "AHMAD",
    "role":     "platform / infrastructure engineer",
    "linkedin": "https://www.linkedin.com/in/ahmad-allouch",
    "github":   "https://github.com/ahmadallouch",
}
CHUNK = 2000  # Cloudflare's API rejects some TXT values well under its documented limit
ANGLES = [-60, -46, -32, -18, -6, 6, 18, 32, 46, 60]

root = pathlib.Path(__file__).parent
dist = root / "dist"
dist.mkdir(exist_ok=True)


def src(name):
    text = (root / "src" / name).read_text()
    for k, v in {**CFG, "worker_lines": str(len(worker.splitlines()))}.items():
        text = text.replace("{{" + k.upper() + "}}", v)
    return text


def chunk(html, zone, records):
    b64 = base64.b64encode(gzip.compress(html.encode(), mtime=0)).decode()
    parts = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
    records[f"meta.{zone}"] = f"count={len(parts)}"
    for i, p in enumerate(parts):
        records[f"c{i}.{zone}"] = p


def fill(text):
    for k, v in CFG.items():
        text = text.replace("{{" + k.upper() + "}}", v)
    return text


stage1 = fill((root / "src" / "stage1.html").read_text())
escaped = stage1.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
worker = (
    f"const STAGE1 = `{escaped}`;\n\n"
    "export default {\n"
    "  fetch(req) {\n"
    "    const u = new URL(req.url), name = u.searchParams.get(\"name\") || \"\";\n"
    "    // DNS relay for networks that block public DoH: TXT lookups under this site only\n"
    f"    if (u.pathname === \"/dns-query\" && name.endsWith(\"{CFG['domain']}\"))\n"
    "      return fetch(`https://cloudflare-dns.com/dns-query?name=${encodeURIComponent(name)}&type=TXT`, { headers: { accept: \"application/dns-json\" } });\n"
    "    return new Response(STAGE1, { headers: { \"content-type\": \"text/html; charset=utf-8\" } });\n"
    "  }\n"
    "};\n"
)

d = CFG["domain"]
game = f"game.{d}"
records = {f"boot.{d}": base64.b64encode(src("stage2.js").encode()).decode()}
chunk(src("page.html"), d, records)
chunk(src("game.html"), game, records)

for face in "lrtb":
    for sx in "pn":
        for sy in "pn":
            vx = {"l": -1, "r": 1}.get(face, 1 if sx == "p" else -1)
            vy = {"t": -1, "b": 1}.get(face, 1 if sy == "p" else -1)
            records[f"{face}.{sx}{sy}.hit.{game}"] = f"vx={vx} vy={vy}"
for z, a in enumerate(ANGLES):
    records[f"{z}.bounce.{game}"] = f"a={a}"

assert all(len(v) <= CHUNK for v in records.values())

(dist / "records.json").write_text(json.dumps(records, indent=2))
(dist / "stage1.html").write_text(stage1)
(dist / "worker.js").write_text(worker)

# preview: stage 1 with DNS swapped for records.json, everything else unchanged
fake = (
    "<script>\nwindow.RESOLVER = \"preview\";\n"
    f"const RECORDS = {json.dumps(records)};\n"
    "window.resolve = name => new Promise(r => setTimeout(() => r(RECORDS[name] || \"\"), 15 + Math.random() * 35));\n"
    "</script>\n"
)
(dist / "preview.html").write_text(stage1.replace("<script>", fake + "<script>", 1))

print(f"{len(records)} records, largest {max(map(len, records.values()))} chars, worker {len(worker.splitlines())} lines")
