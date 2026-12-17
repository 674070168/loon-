// Egern BTR: split one bilivideo Range request into chunks,
// download in parallel from multiple domestic CDN hosts, reassemble.
const HOSTS = [
  "upos-sz-mirrorcos.bilivideo.com",
  "upos-sz-mirrorali.bilivideo.com",
  "upos-sz-mirrorhwo1.bilivideo.com",
  "upos-sz-mirrorcoso1.bilivideo.com",
  "upos-sz-mirroralio1.bilivideo.com",
  "upos-sz-mirror14b.bilivideo.com",
];
const CHUNK = 512 * 1024;

export default async function (ctx) {
  const url = new URL(ctx.request.url);
  if (!url.pathname.startsWith("/upgcxcode/")) return;
  const range = ctx.request.headers.get("range") || ctx.request.headers["range"];
  const m = range && /^bytes=(\d+)-(\d*)$/.exec(range.trim());
  if (!m) return;
  const start = parseInt(m[1], 10);
  const end = m[2] ? parseInt(m[2], 10) : null;
  if (end === null || end - start + 1 < CHUNK) return; // small: pass through
  const total = end - start + 1;

  // order hosts by measured speed (bytes/ms) from previous runs
  let stats = {};
  try { stats = ctx.storage.getJSON("biliBtrStats") || {}; } catch (e) {}
  const hosts = [...HOSTS].sort((a, b) => (stats[b] || 0) - (stats[a] || 0));

  const chunks = [];
  for (let s = start, i = 0; s <= end; s += CHUNK, i++) {
    chunks.push({ s, e: Math.min(s + CHUNK - 1, end), host: hosts[i % hosts.length] });
  }

  try {
    const parts = await Promise.all(chunks.map(async (c) => {
      const u = new URL(url.href);
      u.protocol = "https:"; u.port = ""; u.host = c.host;
      const t0 = Date.now();
      const resp = await ctx.http.get(u.href, {
        headers: { Range: `bytes=${c.s}-${c.e}` },
        timeout: 15000,
        policy: "DIRECT",
      });
      if (resp.status !== 206 && resp.status !== 200) throw new Error("status " + resp.status);
      const buf = new Uint8Array(await resp.arrayBuffer());
      if (buf.length !== c.e - c.s + 1) throw new Error("len " + buf.length);
      const speed = buf.length / Math.max(1, Date.now() - t0);
      stats[c.host] = stats[c.host] ? stats[c.host] * 0.7 + speed * 0.3 : speed;
      return buf;
    }));
    try { ctx.storage.setJSON("biliBtrStats", stats); } catch (e) {}
    const body = new Uint8Array(total);
    let off = 0;
    for (const p of parts) { body.set(p, off); off += p.length; }
    return ctx.respond({
      status: 206,
      headers: {
        "Content-Type": "video/mp4",
        "Content-Length": String(total),
        "Content-Range": `bytes ${start}-${end}/*`,
        "Accept-Ranges": "bytes",
      },
      body,
    });
  } catch (e) {
    return; // fall back to normal single-connection download
  }
}
