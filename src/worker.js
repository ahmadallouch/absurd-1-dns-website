const LOADER = {{LOADER}};

export default {
  fetch(req) {
    const url = new URL(req.url);
    const name = url.searchParams.get("name") || "";
    if (url.pathname === "/dns-query" && name.endsWith(".{{DOMAIN}}")) {
      return fetch(`https://cloudflare-dns.com/dns-query?name=${encodeURIComponent(name)}&type=TXT`, {
        headers: { accept: "application/dns-json" },
      });
    }
    return new Response(LOADER, { headers: { "content-type": "text/html; charset=utf-8" } });
  },
};
