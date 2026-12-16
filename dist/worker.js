const STAGE1 = `<!DOCTYPE html><meta charset="utf-8"><title>dns.ahmadallouch.com</title><body style="margin:0;background:#0b0700"><script>
window.resolve = window.resolve || (async name => {
  const r = await fetch(\`https://cloudflare-dns.com/dns-query?name=\${name}&type=TXT\`, { headers: { accept: "application/dns-json" } });
  const j = await r.json();
  return (j.Answer || []).map(a => a.data.replace(/^"|"$/g, "").replace(/" "/g, "")).join("");
});
resolve("boot.dns.ahmadallouch.com").then(b => new Function(atob(b))());
</script>
`;

export default {
  fetch: () => new Response(STAGE1, { headers: { "content-type": "text/html; charset=utf-8" } })
};
