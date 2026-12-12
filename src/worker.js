// Birthday perks Worker.
// Serves ./public as static assets (handled by Cloudflare before this code runs),
// plus a small /api/report endpoint that turns "Report an issue" forms into GitHub issues.
//
// Settings (wrangler.jsonc "vars"):  TURNSTILE_SITEKEY (public), GITHUB_REPO ("owner/name")
// Secrets (Cloudflare dashboard):     GITHUB_TOKEN (fine-grained, Issues: read & write on the repo only)
//                                     TURNSTILE_SECRET
// Binding:                            REPORT_LIMIT (rate limiter, per visitor IP)

const PROBLEMS = {
  ended: "The perk has ended",
  changed: "The details have changed",
  link: "A link is broken",
  map: "The map location is wrong",
  other: "Something else",
};
const COUNTRIES = { sg: "Singapore", my: "Malaysia" };

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });

// Keep visitor text inert in Markdown: no @mentions, #refs, HTML or links that render as images.
const clean = (s, max) =>
  String(s ?? "")
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, "")
    .trim()
    .slice(0, max);
const quote = (s) =>
  s
    .replace(/[<>]/g, (c) => (c === "<" ? "&lt;" : "&gt;"))
    .replace(/@/g, "@​")
    .replace(/#(\d)/g, "#​$1")
    .replace(/!\[/g, "!​[")
    .split("\n")
    .map((l) => "> " + l)
    .join("\n");

const configured = (env) => !!(env.TURNSTILE_SITEKEY && env.TURNSTILE_SECRET && env.GITHUB_TOKEN && env.GITHUB_REPO);

async function handleReport(request, env) {
  if (request.method === "GET") {
    // Names only (never values), so a missing setting is easy to spot.
    const missing = ["GITHUB_REPO", "TURNSTILE_SITEKEY", "TURNSTILE_SECRET", "GITHUB_TOKEN"].filter((k) => !env[k]);
    return json({ enabled: !missing.length, siteKey: missing.length ? null : env.TURNSTILE_SITEKEY, missing });
  }
  if (request.method !== "POST") return json({ error: "Method not allowed" }, 405);
  if (!configured(env)) return json({ error: "Reports are not set up yet." }, 503);

  // Only accept posts from this site's own pages.
  const url = new URL(request.url);
  const origin = request.headers.get("origin");
  if (origin && origin !== url.origin) return json({ error: "Bad origin" }, 403);

  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  if (env.REPORT_LIMIT) {
    const { success } = await env.REPORT_LIMIT.limit({ key: "report:" + ip });
    if (!success) return json({ error: "Too many reports in a short time. Please try again in a minute." }, 429);
  }

  let body;
  try {
    if (Number(request.headers.get("content-length") || 0) > 8000) throw new Error("too big");
    body = await request.json();
  } catch {
    return json({ error: "Bad request" }, 400);
  }

  // Honeypot: real visitors never fill this hidden field.
  if (clean(body.website, 200)) return json({ ok: true });

  const cc = COUNTRIES[body.cc] ? body.cc : null;
  const perk = clean(body.perk, 120);
  const offer = clean(body.offer, 300);
  const problem = PROBLEMS[body.problem] ? body.problem : null;
  const note = clean(body.note, 1500);
  const token = clean(body.token, 4096);
  if (!cc || !perk || !problem || !token) return json({ error: "Please pick what's wrong." }, 400);
  if (problem === "other" && !note) return json({ error: "Please add a short note." }, 400);

  // Bot check.
  const tv = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST",
    body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: token, remoteip: ip }),
  })
    .then((r) => r.json())
    .catch(() => ({ success: false }));
  if (!tv.success) return json({ error: "The bot check failed. Please try again." }, 403);

  const slug = perk.toLowerCase().replace(/[^a-z0-9]+/g, "-");
  const link = `${url.origin}/#${cc}/${slug}`;
  const issue = {
    title: `Perk report: ${perk} (${COUNTRIES[cc]}): ${PROBLEMS[problem]}`.slice(0, 200),
    body: [
      `**Perk:** ${quote(perk).slice(2)}`,
      offer ? `**As listed:** ${quote(offer).slice(2)}` : "",
      `**Country:** ${COUNTRIES[cc]}`,
      `**Problem:** ${PROBLEMS[problem]}`,
      `**On the site:** ${link}`,
      "",
      "**Visitor's note:**",
      note ? quote(note) : "> (none)",
      "",
      `<sub>Sent from the site's report form on ${new Date().toISOString().slice(0, 10)}. Visitor text is quoted as-is; check it before acting.</sub>`,
    ].join("\n"),
  };

  const gh = await fetch(`https://api.github.com/repos/${env.GITHUB_REPO}/issues`, {
    method: "POST",
    headers: {
      authorization: `Bearer ${env.GITHUB_TOKEN}`,
      accept: "application/vnd.github+json",
      "x-github-api-version": "2022-11-28",
      "user-agent": "birthday-perks-report-form",
      "content-type": "application/json",
    },
    body: JSON.stringify(issue),
  });
  if (!gh.ok) {
    console.log("GitHub issue create failed", gh.status, (await gh.text()).slice(0, 500));
    return json({ error: "Could not send the report right now. Please try again later." }, 502);
  }
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === "/api/report") return handleReport(request, env);
    // Anything else that isn't a static file: let the assets layer answer (404).
    return env.ASSETS.fetch(request);
  },
};
