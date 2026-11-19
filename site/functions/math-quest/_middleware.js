// Cloudflare Pages middleware: password-protects everything under /math-quest.
//
// The password lives in the Cloudflare dashboard, never in the repo:
//   Pages project "theoar" -> Settings -> Variables and Secrets -> add a Secret
//   MATH_QUEST_PASSWORD (required) and optionally MATH_QUEST_USER.
// If the password isn't set, the page stays locked (fails closed).

const REALM = 'Basic realm="Number Dojo", charset="UTF-8"';

async function sameText(a, b) {
  // Hash both so the comparison is constant-time regardless of length.
  const enc = new TextEncoder();
  const [ha, hb] = await Promise.all([
    crypto.subtle.digest("SHA-256", enc.encode(a)),
    crypto.subtle.digest("SHA-256", enc.encode(b)),
  ]);
  return crypto.subtle.timingSafeEqual(ha, hb);
}

function locked(message, status = 401) {
  return new Response(message, {
    status,
    headers: {
      "WWW-Authenticate": REALM,
      "Cache-Control": "no-store",
      "Content-Type": "text/plain; charset=utf-8",
    },
  });
}

export async function onRequest({ request, env, next }) {
  const password = env.MATH_QUEST_PASSWORD;
  if (!password) return locked("This page isn't set up yet.", 503);

  const header = request.headers.get("Authorization") || "";
  const [scheme, encoded] = header.split(" ");
  if (scheme === "Basic" && encoded) {
    let decoded = "";
    try {
      decoded = new TextDecoder().decode(Uint8Array.from(atob(encoded), c => c.charCodeAt(0)));
    } catch {
      return locked("Password required.");
    }
    const sep = decoded.indexOf(":");
    const user = sep >= 0 ? decoded.slice(0, sep) : "";
    const pass = sep >= 0 ? decoded.slice(sep + 1) : "";
    const userOk = env.MATH_QUEST_USER ? await sameText(user, env.MATH_QUEST_USER) : true;
    const passOk = await sameText(pass, password);
    if (userOk && passOk) {
      const res = await next();
      const out = new Response(res.body, res);
      out.headers.set("Cache-Control", "private, no-store");
      out.headers.set("X-Robots-Tag", "noindex, nofollow");
      return out;
    }
  }
  return locked("Password required.");
}
