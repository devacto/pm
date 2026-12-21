import { test, before } from "node:test";
import assert from "node:assert/strict";
import { SignJWT, generateKeyPair, exportJWK, createLocalJWKSet } from "jose";
import { mkdtempSync, mkdirSync, writeFileSync, truncateSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createApp, safeNext } from "../src/app.mjs";
import { settingsLoader, loadSite } from "../src/lambda.mjs";

const BASE = "https://centre.example";
const CLIENT_ID = "client-123.apps.googleusercontent.com";
const KEY = "k".repeat(48);
let googleKey, otherKey, jwks;

before(async () => {
  googleKey = await generateKeyPair("RS256");
  otherKey = await generateKeyPair("RS256");
  const jwk = { ...(await exportJWK(googleKey.publicKey)), kid: "g1", alg: "RS256", use: "sig" };
  jwks = createLocalJWKSet({ keys: [jwk] });
});

const site = {
  pages: new Map([
    ["/", Buffer.from('<h1>home</h1> <span class="who" title="Signed in">__USER_EMAIL__</span> <a href="https://elsewhere.example/?u=__USER_EMAIL__">source</a>')],
    ["/bpic/2012/", Buffer.from("<h1>2012</h1>")],
  ]),
  assets: new Map([["/static/site.css", { body: Buffer.from("body{}"), type: "text/css; charset=utf-8" }]]),
  downloads: new Map([
    ["reports/bpic2012/winner/a.pdf", { type: "application/pdf", name: "a.pdf" }],
    ["data/raw/bpic2012/log.xes.gz", { type: "application/gzip", name: "log.xes.gz" }],
  ]),
  shots: new Map([
    ["/shots/celonis/overview.webp", { file: "/site/shots/celonis/overview.webp", type: "image/webp" }],
    ["/shots/celonis/gone.png", { file: "/site/shots/celonis/gone.png", type: "image/png" }],
  ]),
  templates: {
    signin: Buffer.from("signin next=__NEXT__"),
    denied: Buffer.from("denied __EMAIL__"),
    error: Buffer.from("error __TITLE__ __DETAIL__"),
    notFound: Buffer.from("not found"),
  },
};

// What the fake disk holds. gone.png is listed in the site but is not here.
const SHOT_BYTES = Buffer.from([0x52, 0x49, 0x46, 0x46, 0x00, 0xff, 0x80, 0x57, 0x45, 0x42, 0x50]);
const disk = new Map([["/site/shots/celonis/overview.webp", SHOT_BYTES]]);

function harness(overrides = {}) {
  const state = {
    now: Date.UTC(2026, 11, 13, 12, 0, 0),
    allowed: new Set(["ana@example.com"]),
    idToken: null,
    tokenStatus: 200,
    tokenRequests: [],
    presigned: [],
    settingsFail: false,
    settingsCalls: [],
    shotReads: [],
  };
  const app = createApp({
    baseUrl: BASE,
    site,
    jwks,
    now: () => state.now,
    getSettings: async (opts = {}) => {
      state.settingsCalls.push(opts);
      if (state.settingsFail) throw new Error("ssm down");
      return { allowedEmails: state.allowed, googleClientId: CLIENT_ID, googleClientSecret: "shh", sessionKey: KEY };
    },
    fetch: async (url, init) => {
      state.tokenRequests.push({ url, body: new URLSearchParams(init.body) });
      return { ok: state.tokenStatus === 200, status: state.tokenStatus, json: async () => ({ id_token: state.idToken }) };
    },
    presign: async (key, opts) => {
      state.presigned.push({ key, ...opts });
      return `https://bucket.s3.example/${key}?sig=1`;
    },
    readFile: async (file) => {
      state.shotReads.push(file);
      if (!disk.has(file)) throw new Error(`ENOENT: ${file}`);
      return disk.get(file);
    },
    ...overrides,
  });
  const call = (path, { method = "GET", cookies = {}, headers = {} } = {}) => {
    const [p, q = ""] = path.split("?");
    return app({ method, path: p, rawQuery: q, query: new URLSearchParams(q), cookies, headers });
  };
  return { app, call, state };
}

const jar = (res, into = {}) => {
  for (const c of res.cookies || []) {
    const [pair] = c.split(";");
    const eq = pair.indexOf("=");
    const value = pair.slice(eq + 1);
    if (value === "") delete into[pair.slice(0, eq)];
    else into[pair.slice(0, eq)] = value;
  }
  return into;
};

async function idToken(claims, { key = googleKey.privateKey, kid = "g1", now, omit = [] } = {}) {
  const iat = Math.floor(now / 1000);
  const jwt = new SignJWT({ email_verified: true, ...claims })
    .setProtectedHeader({ alg: "RS256", kid })
    .setIssuer(claims.iss ?? "https://accounts.google.com")
    .setAudience(claims.aud ?? CLIENT_ID);
  if (!omit.includes("sub")) jwt.setSubject(claims.sub ?? "1085551234");
  if (!omit.includes("iat")) jwt.setIssuedAt(iat);
  if (!omit.includes("exp")) jwt.setExpirationTime(claims.exp ?? iat + 3600);
  return jwt.sign(key);
}

/** Run a whole sign-in. `mutate` can change the token claims or the callback. */
async function signIn(h, { claims = {}, tokenOpts = {}, next = "/bpic/2012/", tamper } = {}) {
  const start = await h.call(`/auth/login?next=${encodeURIComponent(next)}`);
  assert.equal(start.statusCode, 302);
  const cookies = jar(start);
  const auth = new URL(start.headers.location);
  const nonce = auth.searchParams.get("nonce");
  h.state.idToken = await idToken({ email: "ana@example.com", hd: "example.com", name: "Ana", nonce, ...claims }, { now: h.state.now, ...tokenOpts });
  let callback = `/auth/callback?code=abc&state=${auth.searchParams.get("state")}`;
  if (tamper) callback = tamper(callback, cookies, auth);
  const done = await h.call(callback, { cookies });
  return { start, auth, done, cookies: jar(done, { ...cookies }) };
}

test("signed-out visitors are sent to the sign-in page and learn nothing about paths", async () => {
  const h = harness();
  for (const path of ["/", "/bpic/2012/", "/does/not/exist", "/dl/reports/bpic2012/winner/a.pdf"]) {
    const res = await h.call(path);
    assert.equal(res.statusCode, 302, path);
    assert.match(res.headers.location, /^\/signin/);
    assert.equal(res.body, "");
  }
  assert.equal(h.state.presigned.length, 0);
});

test("the sign-in page and static assets are the only public content", async () => {
  const h = harness();
  const page = await h.call("/signin?next=/bpic/2012/");
  assert.equal(page.statusCode, 200);
  assert.equal(page.body, "signin next=%2Fbpic%2F2012%2F");
  const css = await h.call("/static/site.css");
  assert.equal(css.statusCode, 200);
  assert.equal(css.isBase64Encoded, true);
  assert.equal((await h.call("/static/../downloads.json")).statusCode, 404);
  assert.equal((await h.call("/static/missing.css")).statusCode, 404);
});

test("every response carries the security headers and is not cached", async () => {
  const h = harness();
  const res = await h.call("/signin");
  assert.match(res.headers["content-security-policy"], /default-src 'none'/);
  assert.equal(res.headers["x-content-type-options"], "nosniff");
  assert.equal(res.headers["referrer-policy"], "same-origin");
  assert.equal(res.headers["cache-control"], "no-store");
  assert.ok(res.headers["strict-transport-security"]);
});

test("a full sign-in sets a host-only session cookie and lands on the requested page", async () => {
  const h = harness();
  const { start, auth, done, cookies } = await signIn(h);
  assert.equal(auth.origin + auth.pathname, "https://accounts.google.com/o/oauth2/v2/auth");
  assert.equal(auth.searchParams.get("redirect_uri"), `${BASE}/auth/callback`);
  assert.equal(auth.searchParams.get("code_challenge_method"), "S256");
  assert.equal(done.statusCode, 302);
  assert.equal(done.headers.location, "/bpic/2012/");
  const session = done.cookies.find((c) => c.startsWith("__Host-pm_session="));
  assert.match(session, /; Path=\/; HttpOnly; Secure; SameSite=Lax; Max-Age=604800$/);
  assert.doesNotMatch(session, /Domain=/i);
  assert.ok(!("__Host-pm_oauth" in cookies), "the one-time sign-in cookie is cleared");
  assert.equal(h.state.tokenRequests[0].body.get("code_verifier").length > 40, true);
  assert.equal(h.state.tokenRequests[0].body.get("redirect_uri"), `${BASE}/auth/callback`);
  for (const c of start.cookies) assert.match(c, /^__Host-pm_oauth=.*; Secure;/);

  const home = await h.call("/", { cookies });
  assert.equal(home.statusCode, 200);
  // Only the header slot is filled. The same marker inside page text (here, a source link) stays as it is.
  assert.equal(home.body, '<h1>home</h1> <span class="who" title="Signed in">ana@example.com</span> <a href="https://elsewhere.example/?u=__USER_EMAIL__">source</a>');
});

test("an address that is not on the list is refused and gets no session", async () => {
  const h = harness();
  const { done } = await signIn(h, { claims: { email: "Mallory@Example.com" } });
  assert.equal(done.statusCode, 403);
  assert.equal(done.body, "denied mallory@example.com");
  assert.ok(!done.cookies.some((c) => c.startsWith("__Host-pm_session=") && !c.includes("Max-Age=0")));
});

test("the address is matched exactly: no plus-address or dot tricks", async () => {
  const h = harness();
  for (const email of ["ana+x@example.com", "a.na@example.com", "ana@example.com.evil.test", "ana@example.co"]) {
    const { done } = await signIn(h, { claims: { email } });
    assert.equal(done.statusCode, 403, email);
  }
});

test("the address is escaped on the refusal page", async () => {
  const h = harness();
  const { done } = await signIn(h, { claims: { email: "<script>x</script>@example.com" } });
  assert.equal(done.statusCode, 403);
  assert.ok(!done.body.includes("<script>"));
});

test("an unverified email is refused even when it is on the list", async () => {
  const h = harness();
  for (const email_verified of [false, "true", undefined]) {
    const { done } = await signIn(h, { claims: { email_verified } });
    assert.equal(done.statusCode, 403);
  }
});

test("tokens that Google did not issue for this app are rejected", async () => {
  const cases = {
    "wrong audience": { claims: { aud: "someone-else.apps.googleusercontent.com" } },
    "wrong issuer": { claims: { iss: "https://accounts.evil.test" } },
    "wrong nonce": { claims: { nonce: "not-the-one" } },
    "signed by another key": { tokenOpts: { key: null } },
  };
  for (const [name, opts] of Object.entries(cases)) {
    const h = harness();
    if (opts.tokenOpts?.key === null) opts.tokenOpts.key = otherKey.privateKey;
    const { done } = await signIn(h, opts);
    assert.equal(done.statusCode, 400, name);
    assert.ok(!done.cookies.some((c) => c.startsWith("__Host-pm_session=")), name);
  }
});

test("a Google token must carry an expiry, an issue time and a subject", async () => {
  for (const claim of ["exp", "iat", "sub"]) {
    const h = harness();
    const { done } = await signIn(h, { tokenOpts: { omit: [claim] } });
    assert.equal(done.statusCode, 400, claim);
    assert.ok(!done.cookies.some((c) => c.startsWith("__Host-pm_session=")), claim);
  }
});

test("a token shared with another app is rejected", async () => {
  const cases = {
    "two audiences": { aud: [CLIENT_ID, "someone-else.apps.googleusercontent.com"] },
    "issued to another client": { azp: "someone-else.apps.googleusercontent.com" },
  };
  for (const [name, claims] of Object.entries(cases)) {
    const h = harness();
    const { done } = await signIn(h, { claims });
    assert.equal(done.statusCode, 400, name);
  }
  const h = harness();
  const { done } = await signIn(h, { claims: { azp: CLIENT_ID } });
  assert.equal(done.statusCode, 302, "Google's own azp is accepted");
});

test("only Gmail and Google Workspace accounts can sign in", async () => {
  // A Google account made with an outside mailbox: verified, on the list, but not Google's to vouch for.
  let h = harness();
  let res = await signIn(h, { claims: { hd: undefined } });
  assert.equal(res.done.statusCode, 403);
  assert.ok(!res.done.cookies.some((c) => c.startsWith("__Host-pm_session=")));

  h = harness();
  res = await signIn(h, { claims: { hd: "" } });
  assert.equal(res.done.statusCode, 403);

  h = harness();
  h.state.allowed = new Set(["ana@gmail.com"]);
  res = await signIn(h, { claims: { email: "ana@gmail.com", hd: undefined } });
  assert.equal(res.done.statusCode, 302);

  // A look-alike domain does not count as Gmail.
  h = harness();
  h.state.allowed = new Set(["ana@notgmail.com", "ana@gmail.com.evil.test"]);
  for (const email of ["ana@notgmail.com", "ana@gmail.com.evil.test"]) {
    res = await signIn(h, { claims: { email, hd: undefined } });
    assert.equal(res.done.statusCode, 403, email);
  }

  h = harness();
  res = await signIn(h, { claims: { email: ["ana@example.com"] } });
  assert.equal(res.done.statusCode, 403, "the address must be a string");
});

test("an expired Google token is rejected", async () => {
  const h = harness();
  const { done } = await signIn(h, { claims: { exp: Math.floor(h.state.now / 1000) - 600 } });
  assert.equal(done.statusCode, 400);
});

test("the callback needs the same browser that started the sign-in", async () => {
  const h = harness();
  // No cookie at all: another browser was handed the callback link.
  const a = await signIn(h, { tamper: (cb, cookies) => { delete cookies["__Host-pm_oauth"]; return cb; } });
  assert.equal(a.done.statusCode, 400);
  assert.equal(h.state.tokenRequests.length, 0, "the code is never exchanged");
  // Right cookie, wrong state.
  const b = await signIn(h, { tamper: (cb) => cb.replace(/state=[^&]+/, "state=forged") });
  assert.equal(b.done.statusCode, 400);
  assert.equal(h.state.tokenRequests.length, 0);
});

test("the sign-in cookie expires after ten minutes and cannot be reused as a session", async () => {
  const h = harness();
  const start = await h.call("/auth/login");
  const cookies = jar(start);
  const state = new URL(start.headers.location).searchParams.get("state");
  // Reuse as a session cookie.
  const asSession = await h.call("/", { cookies: { "__Host-pm_session": cookies["__Host-pm_oauth"] } });
  assert.equal(asSession.statusCode, 302);
  h.state.now += 11 * 60 * 1000;
  const late = await h.call(`/auth/callback?code=abc&state=${state}`, { cookies });
  assert.equal(late.statusCode, 400);
});

test("a failing token exchange gives no session", async () => {
  const h = harness();
  h.state.tokenStatus = 400;
  const { done } = await signIn(h);
  assert.equal(done.statusCode, 400);
});

test("a tampered or expired session is refused", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  const good = cookies["__Host-pm_session"];
  const [body, mac] = good.split(".");
  const forgedBody = Buffer.from(JSON.stringify({ email: "ana@example.com", exp: 9999999999 })).toString("base64url");
  for (const bad of [`${forgedBody}.${mac}`, `${body}.${mac.slice(0, -2)}AA`, body, "", "a.b.c", `${body}.`]) {
    const res = await h.call("/", { cookies: { "__Host-pm_session": bad } });
    assert.equal(res.statusCode, 302, bad.slice(0, 20));
  }
  h.state.now += 7 * 24 * 3600 * 1000 + 1000;
  assert.equal((await h.call("/", { cookies })).statusCode, 302);
});

test("removing someone from the list locks them out on their next request", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  assert.equal((await h.call("/", { cookies })).statusCode, 200);
  h.state.allowed = new Set(["someone-else@example.com"]);
  assert.equal((await h.call("/", { cookies })).statusCode, 302);
  assert.equal((await h.call("/dl/reports/bpic2012/winner/a.pdf", { cookies })).statusCode, 302);
  assert.equal(h.state.presigned.length, 0);
});

test("when the settings cannot be read the site closes instead of opening", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  h.state.settingsFail = true;
  const res = await h.call("/", { cookies });
  assert.equal(res.statusCode, 503);
  assert.ok(!res.body.includes("home"));
});

test("downloads are signed only for exact keys in the manifest", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  const pdf = await h.call("/dl/reports/bpic2012/winner/a.pdf?view=1", { cookies });
  assert.equal(pdf.statusCode, 302);
  assert.match(pdf.headers.location, /^https:\/\/bucket\.s3\.example\//);
  assert.deepEqual(h.state.presigned[0], { key: "reports/bpic2012/winner/a.pdf", inline: true, type: "application/pdf", name: "a.pdf" });
  // Only PDFs may open in the browser; everything else downloads.
  await h.call("/dl/data/raw/bpic2012/log.xes.gz?view=1", { cookies });
  assert.equal(h.state.presigned[1].inline, false);
  for (const key of ["reports/bpic2012/winner/", "reports/bpic2012/winner/../winner/a.pdf", "%2e%2e/secret", "data/raw/bpic2012/log.xes.gz%00", "%E0%A4%A"]) {
    const res = await h.call(`/dl/${key}`, { cookies });
    assert.equal(res.statusCode, 404, key);
  }
  assert.equal(h.state.presigned.length, 2);
});

test("the team list is read fresh before a download link is made", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  h.state.settingsCalls.length = 0;
  await h.call("/", { cookies });
  assert.deepEqual(h.state.settingsCalls, [{}]);
  await h.call("/dl/reports/bpic2012/winner/a.pdf", { cookies });
  assert.deepEqual(h.state.settingsCalls, [{}, {}, { fresh: true }]);

  // Removed between the cached read and the fresh one: no link is made.
  const stale = new Set(["ana@example.com"]);
  const racing = harness({
    getSettings: async ({ fresh } = {}) => ({
      allowedEmails: fresh ? new Set() : stale, googleClientId: CLIENT_ID, googleClientSecret: "shh", sessionKey: KEY,
    }),
  });
  const res = await racing.call("/dl/reports/bpic2012/winner/a.pdf", { cookies });
  assert.equal(res.statusCode, 302);
  assert.equal(res.headers.location, "/signin");
  assert.equal(racing.state.presigned.length, 0);

  // Signed-out requests never trigger the uncached read.
  h.state.settingsCalls.length = 0;
  await h.call("/dl/reports/bpic2012/winner/a.pdf");
  assert.deepEqual(h.state.settingsCalls, [{}]);
});

test("settings: cached for a minute, fresh on request, closed while a placeholder remains", async () => {
  const values = { allowed_emails: "Ana@Example.com, bob@example.com", google_client_id: "id", google_client_secret: "secret", session_key: "k".repeat(64) };
  let clock = 0;
  let reads = 0;
  const ssm = { send: async () => { reads += 1; return { Parameters: Object.entries(values).map(([k, v]) => ({ Name: `/p/${k}`, Value: v })) }; } };
  const get = settingsLoader({ ssm, prefix: "/p", now: () => clock });
  assert.deepEqual([...(await get()).allowedEmails], ["ana@example.com", "bob@example.com"]);
  clock = 59_999;
  values.allowed_emails = "bob@example.com";
  assert.equal((await get()).allowedEmails.has("ana@example.com"), true, "the cached copy is used inside a minute");
  assert.equal((await get({ fresh: true })).allowedEmails.has("ana@example.com"), false, "a fresh read sees the removal");
  assert.equal(reads, 2);
  clock = 200_000;
  values.google_client_secret = "not-set-yet";
  await assert.rejects(get(), /not been filled in/);
  values.google_client_secret = "secret";
  values.session_key = "short";
  await assert.rejects(get(), /too short/);
});

test("pages: known paths render, unknown paths are 404, missing slash redirects", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  assert.equal((await h.call("/bpic/2012/", { cookies })).statusCode, 200);
  const noSlash = await h.call("/bpic/2012", { cookies });
  assert.equal(noSlash.statusCode, 302);
  assert.equal(noSlash.headers.location, "/bpic/2012/");
  for (const path of ["/bpic/2099/", "/../etc/passwd", "/downloads.json", "/templates/signin.html"]) {
    assert.equal((await h.call(path, { cookies })).statusCode, 404, path);
  }
});

test("a signed-out request for a screenshot is sent to sign-in and learns nothing", async () => {
  const h = harness();
  const there = await h.call("/shots/celonis/overview.webp");
  assert.equal(there.statusCode, 302);
  assert.equal(there.headers.location, "/signin?next=%2Fshots%2Fcelonis%2Foverview.webp");
  assert.equal(there.body, "");
  assert.equal(there.isBase64Encoded, undefined);
  assert.equal(there.headers["cache-control"], "no-store");
  // A screenshot that does not exist gets the same answer, so the two cannot be told apart.
  const missing = await h.call("/shots/celonis/missing.webp");
  assert.equal(missing.statusCode, 302);
  assert.equal(missing.headers.location, "/signin?next=%2Fshots%2Fcelonis%2Fmissing.webp");
  assert.deepEqual(h.state.shotReads, [], "nothing is read from disk for a stranger");
});

test("a signed-in request gets the screenshot, cached only in that person's browser", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  const res = await h.call("/shots/celonis/overview.webp", { cookies });
  assert.equal(res.statusCode, 200);
  assert.equal(res.headers["content-type"], "image/webp");
  assert.equal(res.headers["cache-control"], "private, max-age=3600");
  assert.equal(res.isBase64Encoded, true);
  assert.deepEqual(Buffer.from(res.body, "base64"), SHOT_BYTES);
  assert.equal(res.headers["x-content-type-options"], "nosniff");
  assert.match(res.headers["content-security-policy"], /img-src 'self' data:/);
  assert.ok(res.headers["strict-transport-security"]);
  assert.deepEqual(h.state.shotReads, ["/site/shots/celonis/overview.webp"]);
});

test("an unknown screenshot is a 404", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  for (const path of ["/shots/celonis/missing.webp", "/shots/celonis/", "/shots/", "/shots", "/shots/celonis/overview.webp/", "/shots/celonis/OVERVIEW.webp"]) {
    const res = await h.call(path, { cookies });
    assert.equal(res.statusCode, 404, path);
    assert.equal(res.body, "not found", path);
    assert.equal(res.headers["cache-control"], "no-store", path);
  }
  assert.deepEqual(h.state.shotReads, []);
});

test("a screenshot path with .. or encoded traversal is a 404 and never reaches the disk", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  const paths = [
    "/shots/../downloads.json",
    "/shots/celonis/../celonis/overview.webp",
    "/shots/celonis/../../templates/signin.html",
    "/shots/%2e%2e/downloads.json",
    "/shots/..%2f..%2fdownloads.json",
    "/shots/celonis%2f..%2fcelonis%2foverview.webp",
    "/shots/celonis/%2e%2e/%2e%2e/templates/signin.html",
    "/shots/%252e%252e/downloads.json",
    "/shots/..\\..\\downloads.json",
    "/shots//site/shots/celonis/overview.webp",
    "/shots/celonis/overview.webp%00",
    "/shots/%E0%A4%A",
  ];
  for (const path of paths) {
    const res = await h.call(path, { cookies });
    assert.equal(res.statusCode, 404, path);
    assert.equal(res.isBase64Encoded, undefined, path);
  }
  assert.deepEqual(h.state.shotReads, [], "only a path in the list is ever read");
});

test("a listed screenshot that cannot be read is a 404", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  const res = await h.call("/shots/celonis/gone.png", { cookies });
  assert.equal(res.statusCode, 404);
  assert.equal(res.body, "not found");
  assert.equal(res.headers["cache-control"], "no-store");
});

test("someone removed from the list gets no more screenshots", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  assert.equal((await h.call("/shots/celonis/overview.webp", { cookies })).statusCode, 200);
  h.state.allowed = new Set(["someone-else@example.com"]);
  const res = await h.call("/shots/celonis/overview.webp", { cookies });
  assert.equal(res.statusCode, 302);
  assert.equal(res.headers.location, "/signin?next=%2Fshots%2Fcelonis%2Foverview.webp");
  assert.equal(res.body, "");
  assert.equal(h.state.shotReads.length, 1, "the second request reads nothing");
});

test("a screenshot can only be fetched with GET", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  for (const method of ["POST", "PUT", "DELETE", "HEAD"]) {
    const res = await h.call("/shots/celonis/overview.webp", { method, cookies });
    assert.equal(res.statusCode, 405, method);
    assert.equal(res.isBase64Encoded, undefined, method);
  }
  assert.equal((await h.call("/shots/celonis/overview.webp", { method: "POST" })).statusCode, 405);
  assert.deepEqual(h.state.shotReads, []);
});

/** Write the smallest site loadSite accepts into a new temporary folder. */
function siteOnDisk(t) {
  const root = mkdtempSync(join(tmpdir(), "pm-site-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  mkdirSync(join(root, "pages"));
  writeFileSync(join(root, "pages", "index.html"), "<h1>home</h1>");
  mkdirSync(join(root, "static"));
  writeFileSync(join(root, "static", "site.css"), "body{}");
  writeFileSync(join(root, "downloads.json"), "{}");
  mkdirSync(join(root, "templates"));
  for (const name of ["signin.html", "denied.html", "error.html", "404.html"]) writeFileSync(join(root, "templates", name), name);
  return root;
}

test("the site loads with no screenshots when there is no shots folder", (t) => {
  const root = siteOnDisk(t);
  const loaded = loadSite(root);
  assert.ok(loaded.shots instanceof Map);
  assert.equal(loaded.shots.size, 0);
  assert.equal(loaded.pages.size, 1);
});

test("the site lists screenshots by path, leaves out other files and anything over 4 MB", (t) => {
  const root = siteOnDisk(t);
  const dir = join(root, "shots", "celonis");
  mkdirSync(dir, { recursive: true });
  for (const name of ["overview.webp", "detail.png", "photo.jpg", "scan.jpeg", "notes.html", "vector.svg", "script.js", "noextension"]) {
    writeFileSync(join(dir, name), "x");
  }
  // Sparse files: the size is what counts, and nothing this large needs to be written.
  writeFileSync(join(dir, "limit.webp"), "");
  truncateSync(join(dir, "limit.webp"), 4 * 1024 * 1024);
  writeFileSync(join(dir, "huge.webp"), "");
  truncateSync(join(dir, "huge.webp"), 4 * 1024 * 1024 + 1);

  const warnings = [];
  t.mock.method(console, "warn", (...args) => warnings.push(args.join(" ")));
  const { shots, assets } = loadSite(root);

  assert.deepEqual([...shots.keys()].sort(), [
    "/shots/celonis/detail.png",
    "/shots/celonis/limit.webp",
    "/shots/celonis/overview.webp",
    "/shots/celonis/photo.jpg",
    "/shots/celonis/scan.jpeg",
  ]);
  assert.deepEqual(shots.get("/shots/celonis/overview.webp"), { file: join(dir, "overview.webp"), type: "image/webp" });
  assert.equal(shots.get("/shots/celonis/detail.png").type, "image/png");
  assert.equal(shots.get("/shots/celonis/photo.jpg").type, "image/jpeg");
  assert.equal(shots.get("/shots/celonis/scan.jpeg").type, "image/jpeg");
  // The bytes stay on disk until someone asks for them.
  for (const entry of shots.values()) assert.deepEqual(Object.keys(entry).sort(), ["file", "type"]);
  assert.equal(warnings.length, 1);
  assert.match(warnings[0], /huge\.webp/);
  assert.match(warnings[0], /4 MB/);
  // Screenshots are private: none of them becomes a public /static/ file.
  assert.deepEqual([...assets.keys()], ["/static/site.css"]);
});

test("sign-out needs a POST from this site", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  assert.equal((await h.call("/auth/logout", { cookies })).statusCode, 405);
  assert.equal((await h.call("/auth/logout", { method: "POST", cookies, headers: { origin: "https://evil.test" } })).statusCode, 405);
  assert.equal((await h.call("/auth/logout", { method: "POST", cookies, headers: { origin: "null" } })).statusCode, 405);
  assert.equal((await h.call("/auth/logout", { method: "POST", cookies })).statusCode, 405);
  const out = await h.call("/auth/logout", { method: "POST", cookies, headers: { origin: BASE } });
  assert.equal(out.statusCode, 302);
  assert.match(out.cookies[0], /^__Host-pm_session=; .*Max-Age=0$/);
});

test("other methods are refused", async () => {
  const h = harness();
  const { cookies } = await signIn(h);
  assert.equal((await h.call("/", { method: "POST", cookies })).statusCode, 405);
});

test("the landing path after sign-in can only be a local path", () => {
  assert.equal(safeNext("/bpic/2012/"), "/bpic/2012/");
  assert.equal(safeNext("/dl/reports/a.pdf?view=1"), "/dl/reports/a.pdf?view=1");
  for (const bad of ["https://evil.test/", "//evil.test", "/\\evil.test", "javascript:alert(1)", "/auth/login", "/signin?next=/", "", null, undefined, "/x y", "/" + "a".repeat(600)]) {
    assert.equal(safeNext(bad), "/", String(bad).slice(0, 30));
  }
});

test("an off-site landing path is dropped during sign-in", async () => {
  const h = harness();
  const { done } = await signIn(h, { next: "https://evil.test/phish" });
  assert.equal(done.headers.location, "/");
});

test("the base URL must be an https origin", () => {
  for (const baseUrl of ["http://centre.example", "https://centre.example/", "https://centre.example/x", undefined]) {
    assert.throws(() => harness({ baseUrl }));
  }
});
