const LOADER = {{LOADER}};
const DOH = "https://cloudflare-dns.com/dns-query";
const lookup = name => fetch(`${DOH}?name=${encodeURIComponent(name)}&type=TXT`, { headers: { accept: "application/dns-json" } });
const esc = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);

export default {
  async fetch(req) {
    const url = new URL(req.url);
    const name = url.searchParams.get("name") || "";
    if (url.pathname === "/dns-query" && name.endsWith(".{{DOMAIN}}")) return lookup(name);
    const { Answer = [] } = await lookup("og.{{DOMAIN}}").then(r => r.json()).catch(() => ({}));
    const [title = "", description = ""] = Answer.map(a => a.data.replace(/^"|"$/g, "").replace(/" "/g, "")).join("").split("|");
    const tags = [["og:title", title], ["og:description", description], ["description", description], ["twitter:card", "summary"]]
      .map(([k, v]) => `<meta ${k.startsWith("og:") ? "property" : "name"}="${k}" content="${esc(v)}">`).join("");
    return new Response(LOADER.replace("<title>", `${tags}<title>`), { headers: { "content-type": "text/html; charset=utf-8" } });
  },
};
