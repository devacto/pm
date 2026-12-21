// The whole web app: Google sign-in, session checks, page serving, screenshots and download links.
// Everything it talks to (settings, Google, S3 signing, the disk, the clock) is passed in, so the
// tests run the real request handling against fakes. There is no development bypass here.

import { createHmac, createHash, randomBytes, timingSafeEqual } from "node:crypto";
import { readFile as readFromDisk } from "node:fs/promises";
import { jwtVerify } from "jose";

const SESSION_COOKIE = "__Host-pm_session";
const OAUTH_COOKIE = "__Host-pm_oauth";
const SESSION_SECONDS = 7 * 24 * 3600;
const OAUTH_SECONDS = 10 * 60;
const GOOGLE_ISSUERS = ["https://accounts.google.com", "accounts.google.com"];
const GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth";
const GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token";

const SECURITY_HEADERS = {
  "strict-transport-security": "max-age=31536000",
  "content-security-policy":
    "default-src 'none'; style-src 'self'; font-src 'self'; img-src 'self' data:; " +
    "script-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
  "x-content-type-options": "nosniff",
  "x-frame-options": "DENY",
  // same-origin, not no-referrer: with no-referrer the browser sends "Origin: null" on the
  // sign-out form and the origin check below would refuse it. Other sites still get nothing.
  "referrer-policy": "same-origin",
  "permissions-policy": "camera=(), microphone=(), geolocation=()",
};

// The one place a page shows who is signed in. Page text is HTML-escaped when the site is built,
// so nothing researched can contain this markup, and build.py checks it appears exactly once.
const WHO_SLOT = '<span class="who" title="Signed in">__USER_EMAIL__</span>';

const b64url = (buf) => Buffer.from(buf).toString("base64url");

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

/** Sign `payload` (an object) for one purpose. The purpose keeps a sign-in cookie from being replayed as a session. */
function seal(key, purpose, payload) {
  const body = b64url(JSON.stringify(payload));
  const mac = createHmac("sha256", key).update(`${purpose}.${body}`).digest();
  return `${body}.${b64url(mac)}`;
}

/** Return the payload if the signature and expiry hold, otherwise null. */
function unseal(key, purpose, token, nowSeconds) {
  if (typeof token !== "string" || token.length > 4096) return null;
  const dot = token.indexOf(".");
  if (dot < 1 || dot !== token.lastIndexOf(".")) return null;
  const body = token.slice(0, dot);
  const given = Buffer.from(token.slice(dot + 1), "base64url");
  const expected = createHmac("sha256", key).update(`${purpose}.${body}`).digest();
  if (given.length !== expected.length || !timingSafeEqual(given, expected)) return null;
  let payload;
  try {
    payload = JSON.parse(Buffer.from(body, "base64url").toString("utf8"));
  } catch {
    return null;
  }
  if (!payload || typeof payload.exp !== "number" || payload.exp <= nowSeconds) return null;
  return payload;
}

/** Make a session cookie value. Used by the sign-in callback and by the local preview server. */
export function mintSession(key, { email, name = "" }, nowSeconds) {
  return seal(key, "session.v1", { email, name, exp: nowSeconds + SESSION_SECONDS });
}
export const SESSION_COOKIE_NAME = SESSION_COOKIE;

function sameString(a, b) {
  const x = Buffer.from(String(a));
  const y = Buffer.from(String(b));
  return x.length === y.length && timingSafeEqual(x, y);
}

/** Only allow a local path as the place to land after sign-in. */
export function safeNext(value) {
  if (typeof value !== "string" || value.length > 512) return "/";
  if (!/^\/[A-Za-z0-9\-._~/?=&%]*$/.test(value)) return "/";
  if (value.startsWith("//") || value.includes("\\")) return "/";
  if (value.startsWith("/auth/") || value.startsWith("/signin")) return "/";
  return value;
}

export function normaliseEmail(value) {
  return String(value || "").trim().toLowerCase();
}

/**
 * Is Google the authority for this address? Only for Gmail addresses and Google Workspace
 * accounts (which carry an `hd` claim). A Google account made with some other mailbox can stay
 * "verified" after that mailbox changes hands, so those are refused.
 */
function googleVouchesFor(claims, email) {
  if (/@(gmail|googlemail)\.com$/.test(email)) return true;
  return typeof claims.hd === "string" && claims.hd.length > 0;
}

function cookie(name, value, maxAge) {
  // __Host- cookies must be Secure, have Path=/ and no Domain.
  return `${name}=${value}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${maxAge}`;
}

/**
 * @param {object} deps
 * @param {string} deps.baseUrl       Public https origin of the site. Comes from deployment settings, never from a request.
 * @param {() => Promise<{allowedEmails:Set<string>, googleClientId:string, googleClientSecret:string, sessionKey:string}>} deps.getSettings
 * @param {object} deps.site          { pages: Map<path, Buffer>, assets: Map<path, {body:Buffer,type:string}>, shots: Map<path, {file:string,type:string}>, downloads: Map<key, {type,name}>, templates: {signin, denied, error, notFound} }
 * @param {(key:string, opts:{inline:boolean,type:string,name:string}) => Promise<string>} deps.presign
 * @param {Function} deps.jwks        Key resolver for Google's signing keys (jose).
 * @param {typeof fetch} deps.fetch
 * @param {(file:string) => Promise<Buffer>} [deps.readFile]  Reads one screenshot. Only ever given a `file` from `site.shots`.
 * @param {() => number} [deps.now]   Milliseconds.
 */
export function createApp({ baseUrl, getSettings, site, presign, jwks, fetch: fetchFn, readFile = readFromDisk, now = Date.now }) {
  if (!/^https:\/\/[a-z0-9.-]+(:\d+)?$/.test(baseUrl)) {
    throw new Error("baseUrl must be an https origin without a path");
  }
  const redirectUri = `${baseUrl}/auth/callback`;
  const seconds = () => Math.floor(now() / 1000);

  const respond = (statusCode, headers = {}, body = "", cookies = []) => ({
    statusCode,
    headers: { ...SECURITY_HEADERS, "cache-control": "no-store", ...headers },
    cookies,
    body,
  });
  const html = (statusCode, body, cookies = []) =>
    respond(statusCode, { "content-type": "text/html; charset=utf-8" }, body, cookies);
  const redirect = (location, cookies = []) => respond(302, { location }, "", cookies);
  const fill = (template, values) =>
    template.toString("utf8").replace(/__([A-Z_]+)__/g, (m, k) => (k in values ? escapeHtml(values[k]) : m));
  const errorPage = (statusCode, title, detail, cookies = []) =>
    html(statusCode, fill(site.templates.error, { TITLE: title, DETAIL: detail }), cookies);

  function readSession(req, settings) {
    const session = unseal(settings.sessionKey, "session.v1", req.cookies[SESSION_COOKIE], seconds());
    if (!session || typeof session.email !== "string") return null;
    // Checked on every request, so removing someone from the list locks them out at once.
    if (!settings.allowedEmails.has(session.email)) return null;
    return session;
  }

  function startSignIn(req, settings) {
    const state = b64url(randomBytes(32));
    const nonce = b64url(randomBytes(32));
    const verifier = b64url(randomBytes(32));
    const challenge = b64url(createHash("sha256").update(verifier).digest());
    const sealed = seal(settings.sessionKey, "oauth.v1", {
      state, nonce, verifier, next: safeNext(req.query.get("next")), exp: seconds() + OAUTH_SECONDS,
    });
    const url = new URL(GOOGLE_AUTH_URL);
    url.search = new URLSearchParams({
      response_type: "code",
      client_id: settings.googleClientId,
      redirect_uri: redirectUri,
      scope: "openid email profile",
      state,
      nonce,
      code_challenge: challenge,
      code_challenge_method: "S256",
      prompt: "select_account",
    }).toString();
    return redirect(url.toString(), [cookie(OAUTH_COOKIE, sealed, OAUTH_SECONDS)]);
  }

  async function finishSignIn(req, settings) {
    const clear = cookie(OAUTH_COOKIE, "", 0);
    const pending = unseal(settings.sessionKey, "oauth.v1", req.cookies[OAUTH_COOKIE], seconds());
    const state = req.query.get("state");
    const code = req.query.get("code");
    if (!pending || !state || !sameString(pending.state, state)) {
      return errorPage(400, "That sign-in link has expired", "Start again from the sign-in page.", [clear]);
    }
    if (req.query.get("error") || !code) {
      return errorPage(400, "Google did not complete the sign-in", "Start again from the sign-in page.", [clear]);
    }

    let claims;
    try {
      const res = await fetchFn(GOOGLE_TOKEN_URL, {
        method: "POST",
        headers: { "content-type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({
          grant_type: "authorization_code",
          code,
          client_id: settings.googleClientId,
          client_secret: settings.googleClientSecret,
          redirect_uri: redirectUri,
          code_verifier: pending.verifier,
        }).toString(),
      });
      if (!res.ok) throw new Error(`token endpoint answered ${res.status}`);
      const tokens = await res.json();
      const verified = await jwtVerify(String(tokens.id_token), jwks, {
        issuer: GOOGLE_ISSUERS,
        audience: settings.googleClientId,
        algorithms: ["RS256"],
        currentDate: new Date(now()),
        requiredClaims: ["exp", "iat", "sub", "aud"],
      });
      claims = verified.payload;
      // This app has one client ID, so the token must be for it alone.
      if (Array.isArray(claims.aud) && claims.aud.length !== 1) throw new Error("token has more than one audience");
      if (claims.azp !== undefined && claims.azp !== settings.googleClientId) throw new Error("token was issued to another client");
      if (typeof claims.sub !== "string" || !claims.sub) throw new Error("token has no subject");
      if (typeof claims.nonce !== "string" || !sameString(claims.nonce, pending.nonce)) {
        throw new Error("nonce mismatch");
      }
    } catch (err) {
      console.warn("sign-in rejected:", err.message);
      return errorPage(400, "Google sign-in could not be verified", "Start again from the sign-in page.", [clear]);
    }

    const email = typeof claims.email === "string" ? normaliseEmail(claims.email) : "";
    if (claims.email_verified !== true || !email || !googleVouchesFor(claims, email) || !settings.allowedEmails.has(email)) {
      console.warn("sign-in refused for an address that is not on the list");
      return html(403, fill(site.templates.denied, { EMAIL: email || "that account" }), [clear]);
    }

    const session = mintSession(
      settings.sessionKey,
      { email, name: typeof claims.name === "string" ? claims.name.slice(0, 80) : "" },
      seconds(),
    );
    return redirect(pending.next, [clear, cookie(SESSION_COOKIE, session, SESSION_SECONDS)]);
  }

  async function download(req, key) {
    const entry = site.downloads.get(key);
    if (!entry) return html(404, site.templates.notFound.toString("utf8"));
    const inline = req.query.get("view") === "1" && entry.type === "application/pdf";
    const url = await presign(key, { inline, type: entry.type, name: entry.name });
    return redirect(url);
  }

  async function shot(path) {
    // The request path is only a key into the list made when the site was loaded. It is never
    // turned into a file name, so "..", encoded or not, can only miss.
    const entry = site.shots.get(path);
    if (!entry) return html(404, site.templates.notFound.toString("utf8"));
    let bytes;
    try {
      bytes = await readFile(entry.file);
    } catch (err) {
      console.error("screenshot could not be read:", path, err.message);
      return html(404, site.templates.notFound.toString("utf8"));
    }
    return {
      // private: a screenshot may be kept by the browser of the person who was allowed to see it,
      // but never by a cache shared between people.
      ...respond(200, { "content-type": entry.type, "cache-control": "private, max-age=3600" }),
      body: bytes.toString("base64"),
      isBase64Encoded: true,
    };
  }

  return async function handle(req) {
    const { method, path } = req;

    // Stylesheet, fonts and icons carry nothing private and the sign-in page needs them.
    if (path.startsWith("/static/")) {
      const asset = method === "GET" ? site.assets.get(path) : null;
      if (!asset) return respond(404, { "content-type": "text/plain; charset=utf-8" }, "Not found");
      return {
        ...respond(200, { "content-type": asset.type, "cache-control": "public, max-age=3600" }),
        body: asset.body.toString("base64"),
        isBase64Encoded: true,
      };
    }

    let settings;
    try {
      settings = await getSettings();
    } catch (err) {
      // Fail closed: without the list of allowed people nobody gets in.
      console.error("settings unavailable:", err.message);
      return respond(503, { "content-type": "text/plain; charset=utf-8" }, "The site is temporarily unavailable.");
    }
    const session = readSession(req, settings);

    if (path === "/auth/logout") {
      if (method !== "POST" || req.headers.origin !== baseUrl) return errorPage(405, "Use the sign-out button", "");
      return redirect("/signin", [cookie(SESSION_COOKIE, "", 0)]);
    }
    if (method !== "GET") return errorPage(405, "That action is not supported", "");

    if (path === "/signin") {
      if (session) return redirect("/");
      const next = safeNext(req.query.get("next"));
      return html(200, fill(site.templates.signin, { NEXT: encodeURIComponent(next) }));
    }
    if (path === "/auth/login") return session ? redirect(safeNext(req.query.get("next"))) : startSignIn(req, settings);
    if (path === "/auth/callback") return finishSignIn(req, settings);

    // Everything below is private. A signed-out visitor learns nothing about which paths exist.
    if (!session) {
      const wanted = safeNext(path + (req.rawQuery ? `?${req.rawQuery}` : ""));
      return redirect(wanted === "/" ? "/signin" : `/signin?next=${encodeURIComponent(wanted)}`);
    }

    if (path.startsWith("/dl/")) {
      // A download link works for a minute after it is made, so read the team list again, without
      // the one-minute cache, before making one. Only signed-in requests get this far, so
      // strangers cannot make the site hammer the settings store.
      try {
        if (!readSession(req, await getSettings({ fresh: true }))) return redirect("/signin");
      } catch (err) {
        console.error("settings unavailable:", err.message);
        return respond(503, { "content-type": "text/plain; charset=utf-8" }, "The site is temporarily unavailable.");
      }
      let key;
      try {
        key = decodeURIComponent(path.slice(4));
      } catch {
        key = "";
      }
      return download(req, key);
    }

    // Screenshots are research like the pages they sit on, so they are served down here, after
    // the session check, and not from /static/.
    if (path.startsWith("/shots/")) return shot(path);

    const page = site.pages.get(path) || site.pages.get(`${path}/`);
    if (!page) return html(404, site.templates.notFound.toString("utf8"));
    if (!site.pages.has(path)) return redirect(`${path}/`);
    const who = WHO_SLOT.replace("__USER_EMAIL__", () => escapeHtml(session.email));
    return html(200, page.toString("utf8").replace(WHO_SLOT, () => who));
  };
}
