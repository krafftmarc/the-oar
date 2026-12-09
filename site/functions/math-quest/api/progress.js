// Number Dojo progress sync: GET/PUT /math-quest/api/progress
//
// Sits behind functions/math-quest/_middleware.js, so the same password guards it.
// Storage: KV namespace bound to the Pages project as MATH_QUEST_KV
// (bound via the Cloudflare API, not wrangler.toml, so dashboard settings stay editable).
//
// Keys:
//   progress               -> latest saved state (JSON, includes `updated` ms timestamp)
//   backup:YYYY-MM-DD      -> first save of each day's previous state, kept 60 days
//                             (undo for an accidental reset or a bad sync)

const MAX_BYTES = 1_000_000;
const BACKUP_TTL = 60 * 24 * 3600;

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" },
  });

export async function onRequestGet({ env }) {
  if (!env.MATH_QUEST_KV) return json({ error: "storage not configured" }, 503);
  const raw = await env.MATH_QUEST_KV.get("progress");
  return raw
    ? new Response(raw, { headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" } })
    : json(null);
}

export async function onRequestPut({ request, env }) {
  const kv = env.MATH_QUEST_KV;
  if (!kv) return json({ error: "storage not configured" }, 503);

  const text = await request.text();
  if (text.length > MAX_BYTES) return json({ error: "too large" }, 413);
  let incoming;
  try { incoming = JSON.parse(text); } catch { return json({ error: "bad json" }, 400); }
  if (!incoming || typeof incoming !== "object" || !incoming.skills || typeof incoming.updated !== "number") {
    return json({ error: "not a Number Dojo save" }, 400);
  }

  const currentRaw = await kv.get("progress");
  if (currentRaw) {
    let current = null;
    try { current = JSON.parse(currentRaw); } catch { }
    // A device with older progress must not overwrite newer progress from another device.
    // The client pulls the server copy first; `force` is used by an explicit import.
    if (current && current.updated > incoming.updated && !incoming.force) {
      return json({ ok: false, stale: true, updated: current.updated }, 409);
    }
    const day = new Date().toISOString().slice(0, 10);
    const bkey = `backup:${day}`;
    if (!(await kv.get(bkey))) await kv.put(bkey, currentRaw, { expirationTtl: BACKUP_TTL });
  }

  delete incoming.force;
  await kv.put("progress", JSON.stringify(incoming));
  return json({ ok: true, updated: incoming.updated });
}
