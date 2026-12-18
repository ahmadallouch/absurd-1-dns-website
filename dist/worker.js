const STAGE1 = `<!DOCTYPE html><meta charset="utf-8"><title>dns.ahmadallouch.com</title><body style="margin:0;background:#0b0700"><script>
// ask public DoH first; if this network blocks it, fall back to Google, then to a relay on this Worker
const DOH = ["https://cloudflare-dns.com/dns-query", "https://dns.google/resolve", "/dns-query"];
window.resolve = window.resolve || (async name => {
  for (const url of [...DOH]) {
    try {
      const r = await fetch(\`\${url}?name=\${name}&type=TXT\`, { headers: { accept: "application/dns-json" } });
      if (!r.ok) throw r.status;
      const j = await r.json();
      DOH.unshift(...DOH.splice(DOH.indexOf(url), 1)); // remember what works
      return (j.Answer || []).map(a => a.data.replace(/^"|"$/g, "").replace(/" "/g, "")).join("");
    } catch (e) {}
  }
  return "";
});
resolve("boot.dns.ahmadallouch.com").then(b => new Function(atob(b))());
</script>
`;

export default {
  fetch(req) {
    const u = new URL(req.url), name = u.searchParams.get("name") || "";
    // DNS relay for networks that block public DoH: TXT lookups under this site only
    if (u.pathname === "/dns-query" && name.endsWith("dns.ahmadallouch.com"))
      return fetch(`https://cloudflare-dns.com/dns-query?name=${encodeURIComponent(name)}&type=TXT`, { headers: { accept: "application/dns-json" } });
    return new Response(STAGE1, { headers: { "content-type": "text/html; charset=utf-8" } });
  }
};
