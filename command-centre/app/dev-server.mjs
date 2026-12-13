// Local preview only. Never deployed: the Lambda bundle is built from src/lambda.mjs.
//
//   npm run dev            pages open without Google, signed in as a made-up teammate
//   npm run dev -- --gate  behave like production: signed-out visitors see the sign-in page
//   npm run dev -- --light | --dark  pin the colour scheme
//
// Downloads are read straight from this machine instead of S3.

import { createServer } from "node:http";
import { createReadStream, readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { randomBytes } from "node:crypto";
import { createApp, mintSession, SESSION_COOKIE_NAME } from "./src/app.mjs";
import { loadSite } from "./src/lambda.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const repo = join(here, "..", "..");
const port = Number(process.env.PORT || 4173);
const gate = process.argv.includes("--gate");
const scheme = process.argv.includes("--light") ? "light" : process.argv.includes("--dark") ? "dark" : null;
const email = "teammate@example.com";
const sessionKey = randomBytes(32).toString("hex");
const inventory = JSON.parse(readFileSync(join(here, "..", "inventory.json"), "utf8")).files;
const localByKey = new Map(inventory.filter((f) => f.download).map((f) => [f.key, { file: join(repo, f.local), type: f.type }]));

// The built site is read again for every request, so a rebuild shows up on the next reload.
const app = (req) => createApp({
  baseUrl: "https://localhost",
  site: loadSite(join(here, "..", "dist")),
  getSettings: async () => ({ allowedEmails: new Set([email]), googleClientId: "dev", googleClientSecret: "dev", sessionKey }),
  jwks: async () => { throw new Error("Google sign-in is not available in local preview"); },
  fetch: async () => { throw new Error("Google sign-in is not available in local preview"); },
  presign: async (key, { inline }) => `/__file?key=${encodeURIComponent(key)}&inline=${inline ? 1 : 0}`,
})(req);

createServer(async (req, res) => {
  const url = new URL(req.url, "http://localhost");
  const cookies = {};
  for (const pair of (req.headers.cookie || "").split(";")) {
    const eq = pair.indexOf("=");
    if (eq > 0) cookies[pair.slice(0, eq).trim().replace(/^dev-/, "__Host-")] = pair.slice(eq + 1).trim();
  }
  if (url.pathname === "/__file") {
    // Stands in for the S3 link. With --gate on it needs a session, like every private page.
    // The type comes from the inventory, never from the request; only PDFs open in the browser,
    // so a saved web page can never run as a page of this preview.
    if (gate) {
      const probe = await app({ method: "GET", path: "/", rawQuery: "", query: new URLSearchParams(), cookies, headers: {} });
      if (probe.statusCode !== 200) return res.writeHead(403).end("sign in first");
    }
    const entry = localByKey.get(url.searchParams.get("key"));
    if (!entry || !existsSync(entry.file)) return res.writeHead(404).end("not on this machine");
    const inline = url.searchParams.get("inline") === "1" && entry.type === "application/pdf";
    res.writeHead(200, {
      "content-type": inline ? "application/pdf" : "application/octet-stream",
      "content-disposition": inline ? "inline" : "attachment",
      "x-content-type-options": "nosniff",
    });
    return createReadStream(entry.file).pipe(res);
  }
  if (!gate) cookies[SESSION_COOKIE_NAME] = mintSession(sessionKey, { email, name: "Teammate" }, Math.floor(Date.now() / 1000));
  const out = await app({
    method: req.method,
    path: url.pathname,
    rawQuery: url.search.slice(1),
    query: url.searchParams,
    cookies,
    // The app is told its address is https://localhost. Translate this preview's own origin to
    // that and pass anything else (another site, "null", nothing) through untouched, so the
    // sign-out check behaves here exactly as it does in production.
    headers: { ...req.headers, origin: req.headers.origin === `http://localhost:${port}` ? "https://localhost" : req.headers.origin },
  });
  const headers = { ...out.headers };
  delete headers["strict-transport-security"];
  if (out.cookies?.length) headers["set-cookie"] = out.cookies.map((c) => c.replace("; Secure", "").replace("__Host-", "dev-"));
  res.writeHead(out.statusCode, headers);
  let body = out.isBase64Encoded ? Buffer.from(out.body, "base64") : out.body;
  // --light / --dark pin the colour scheme so both can be checked whatever the system is set to.
  if (scheme && url.pathname.endsWith(".css")) {
    const css = body.toString("utf8");
    body = scheme === "light"
      ? css.replaceAll("(prefers-color-scheme: dark)", "(max-width: 0px)")
      : css.replaceAll("(prefers-color-scheme: dark)", "(min-width: 0px)");
  }
  res.end(body);
}).listen(port, "127.0.0.1", () => console.log(`preview at http://localhost:${port}${gate ? " (sign-in gate on)" : ""}`));
