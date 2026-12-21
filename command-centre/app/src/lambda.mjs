// AWS Lambda entry point (Function URL, payload format 2.0). Wires the real AWS and Google
// clients into the app in app.mjs.

import { readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join, relative, resolve, extname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRemoteJWKSet } from "jose";
import { S3Client, GetObjectCommand } from "@aws-sdk/client-s3";
import { getSignedUrl } from "@aws-sdk/s3-request-presigner";
import { SSMClient, GetParametersCommand } from "@aws-sdk/client-ssm";
import { createApp, normaliseEmail } from "./app.mjs";

const SETTINGS_TTL_MS = 60_000;
const DOWNLOAD_LINK_SECONDS = 60;
const PLACEHOLDER = "not-set-yet"; // what deploy.sh writes until team.sh google is run
const TYPES = {
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
  ".png": "image/png",
  ".ico": "image/x-icon",
};
// Screenshots have their own list so that adding a type here never opens it under /static/.
const SHOT_TYPES = {
  ".webp": "image/webp",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
};
// A Function URL answers with at most 6 MB and base64 adds a third, so a larger image could
// never be sent. It is left out when the site loads instead of failing when someone asks for it.
const SHOT_MAX_BYTES = 4 * 1024 * 1024;

function walk(dir) {
  const out = [];
  for (const name of readdirSync(dir)) {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) out.push(...walk(full));
    else out.push(full);
  }
  return out;
}

/**
 * List the screenshots under `dir` by the path a page asks for them with. Only the list is kept:
 * there can be 40 MB of images, so each is read from disk when it is asked for.
 */
function listShots(dir) {
  const shots = new Map();
  // A site built before there were screenshots has no such folder.
  if (!statSync(dir, { throwIfNoEntry: false })?.isDirectory()) return shots;
  for (const file of walk(dir)) {
    const type = SHOT_TYPES[extname(file).toLowerCase()];
    if (!type) continue;
    const path = "/shots/" + relative(dir, file).split("\\").join("/");
    if (statSync(file).size > SHOT_MAX_BYTES) {
      console.warn(`screenshot left out, it is over 4 MB and could not be sent: ${path}`);
      continue;
    }
    shots.set(path, { file: resolve(file), type });
  }
  return shots;
}

/** Load the built site from disk into memory. Requests are answered from these maps, never from a path built out of user input. */
export function loadSite(root) {
  const pages = new Map();
  for (const file of walk(join(root, "pages"))) {
    const rel = "/" + relative(join(root, "pages"), file).split("\\").join("/");
    if (rel.endsWith("/index.html")) pages.set(rel.slice(0, -"index.html".length), readFileSync(file));
  }
  const assets = new Map();
  for (const file of walk(join(root, "static"))) {
    const type = TYPES[extname(file)];
    if (!type) continue;
    assets.set("/static/" + relative(join(root, "static"), file).split("\\").join("/"), { body: readFileSync(file), type });
  }
  const downloads = new Map(Object.entries(JSON.parse(readFileSync(join(root, "downloads.json"), "utf8"))));
  const template = (name) => readFileSync(join(root, "templates", name));
  return {
    pages,
    assets,
    shots: listShots(join(root, "shots")),
    downloads,
    templates: {
      signin: template("signin.html"),
      denied: template("denied.html"),
      error: template("error.html"),
      notFound: template("404.html"),
    },
  };
}

/**
 * Read the allowlist and secrets from SSM Parameter Store, cached for one minute. Throws when
 * they cannot be read or are still the "not-set-yet" placeholder, which closes the site.
 * `fresh: true` skips the cache; the app asks for that before it signs a download link.
 */
export function settingsLoader({ ssm, prefix, now = Date.now }) {
  let cached = null;
  let loadedAt = 0;
  return async function getSettings({ fresh = false } = {}) {
    if (!fresh && cached && now() - loadedAt < SETTINGS_TTL_MS) return cached;
    const names = ["allowed_emails", "google_client_id", "google_client_secret", "session_key"].map((n) => `${prefix}/${n}`);
    const res = await ssm.send(new GetParametersCommand({ Names: names, WithDecryption: true }));
    const value = (name) => {
      const found = (res.Parameters || []).find((p) => p.Name === `${prefix}/${name}`);
      if (!found || !found.Value) throw new Error(`missing setting ${name}`);
      if (found.Value === PLACEHOLDER) throw new Error(`setting ${name} has not been filled in yet`);
      return found.Value;
    };
    const sessionKey = value("session_key");
    if (sessionKey.length < 32) throw new Error("session_key is too short");
    cached = {
      allowedEmails: new Set(value("allowed_emails").split(",").map(normaliseEmail).filter((e) => e.includes("@"))),
      googleClientId: value("google_client_id"),
      googleClientSecret: value("google_client_secret"),
      sessionKey,
    };
    loadedAt = now();
    return cached;
  };
}

function toRequest(event) {
  const cookies = {};
  for (const pair of event.cookies || []) {
    const eq = pair.indexOf("=");
    if (eq > 0) cookies[pair.slice(0, eq).trim()] = pair.slice(eq + 1).trim();
  }
  const headers = {};
  for (const [k, v] of Object.entries(event.headers || {})) headers[k.toLowerCase()] = v;
  return {
    method: event.requestContext?.http?.method || "GET",
    path: event.rawPath || "/",
    rawQuery: event.rawQueryString || "",
    query: new URLSearchParams(event.rawQueryString || ""),
    cookies,
    headers,
  };
}

let app;
function getApp() {
  if (app) return app;
  const here = dirname(fileURLToPath(import.meta.url));
  const bucket = process.env.BUCKET;
  const s3 = new S3Client({});
  app = createApp({
    baseUrl: process.env.PUBLIC_BASE_URL,
    site: loadSite(join(here, "site")),
    getSettings: settingsLoader({ ssm: new SSMClient({}), prefix: process.env.SETTINGS_PREFIX }),
    jwks: createRemoteJWKSet(new URL("https://www.googleapis.com/oauth2/v3/certs")),
    fetch: globalThis.fetch,
    presign: (key, { inline, type, name }) =>
      getSignedUrl(
        s3,
        new GetObjectCommand({
          Bucket: bucket,
          Key: key,
          ResponseContentType: inline ? type : "application/octet-stream",
          ResponseContentDisposition: `${inline ? "inline" : "attachment"}; filename="${name.replace(/[^\w.\- ]/g, "_")}"`,
        }),
        { expiresIn: DOWNLOAD_LINK_SECONDS },
      ),
  });
  return app;
}

export async function handler(event) {
  try {
    return await getApp()(toRequest(event));
  } catch (err) {
    console.error("unhandled error:", err);
    return {
      statusCode: 500,
      headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" },
      body: "Something went wrong.",
    };
  }
}
