import base64, gzip, json, pathlib

DOMAIN = "dns.ahmadallouch.com"
VARS = {
    "DOMAIN": DOMAIN,
    "NAME": "AHMAD",
    "ROLE": "platform / infrastructure engineer",
    "LINKEDIN": "https://www.linkedin.com/in/ahmad-allouch",
    "GITHUB": "https://github.com/ahmadallouch",
}
OG = "A website hosted in DNS|This site lives in DNS TXT records. So does this link preview. The server holds none of it."
CHUNK = 2000
ANGLES = [-60, -46, -32, -18, -6, 6, 18, 32, 46, 60]

root = pathlib.Path(__file__).parent
dist = root / "dist"


def render(name):
    text = (root / "src" / name).read_text()
    for key, value in VARS.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def chunks(html, zone):
    b64 = base64.b64encode(gzip.compress(html.encode(), mtime=0)).decode()
    parts = [b64[i:i + CHUNK] for i in range(0, len(b64), CHUNK)]
    return {f"meta.{zone}": f"count={len(parts)}"} | {f"c{i}.{zone}": p for i, p in enumerate(parts)}


def physics(zone):
    records = {}
    for face in "lrtb":
        for sx in "pn":
            for sy in "pn":
                vx = {"l": -1, "r": 1}.get(face, 1 if sx == "p" else -1)
                vy = {"t": -1, "b": 1}.get(face, 1 if sy == "p" else -1)
                records[f"{face}.{sx}{sy}.hit.{zone}"] = f"vx={vx} vy={vy}"
    for i, angle in enumerate(ANGLES):
        records[f"{i}.bounce.{zone}"] = f"a={angle}"
    return records


loader = render("loader.html")
VARS["LOADER"] = json.dumps(loader)
worker = render("worker.js")
VARS["WORKER_LINES"] = str(len(worker.splitlines()))

game = f"game.{DOMAIN}"
records = (
    {f"boot.{DOMAIN}": base64.b64encode(render("boot.js").encode()).decode(), f"og.{DOMAIN}": OG}
    | chunks(render("site.html"), DOMAIN)
    | chunks(render("game.html"), game)
    | physics(game)
)
assert all(len(v) <= CHUNK for v in records.values())

dist.mkdir(exist_ok=True)
(dist / "worker.js").write_text(worker)
(dist / "records.json").write_text(json.dumps(records, indent=2))
(dist / "preview.html").write_text(
    f"<script>const RECORDS = {json.dumps(records)}; window.RESOLVER = \"preview\"; window.resolve = async n => RECORDS[n] || \"\";</script>\n{loader}"
)

print(f"{len(records)} records, worker {VARS['WORKER_LINES']} lines")
