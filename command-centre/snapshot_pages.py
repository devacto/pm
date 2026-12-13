"""Save our own copy of every web page the research relies on.

    python3 -I command-centre/snapshot_pages.py            # fetch what is missing
    python3 -I command-centre/snapshot_pages.py --refresh  # fetch everything again

For each year it fetches the challenge page and each dataset's record page from catalog/bpic.json,
and every URL listed under `sources` in command-centre/content/bpic<year>.json, and stores the raw response under
command-centre/archive/bpic<year>/. Pages are saved as HTML only, without their images.

The URLs come from research over pages we do not control, so the fetcher only talks to public
internet addresses: http or https on the standard ports, no credentials in the URL, and every
connection (including each redirect) is made to an address that was checked to be public. A
source that redirects to this machine or to a private network is refused and nothing is saved.

The saved files are untrusted data. The site only ever offers them as downloads.
Exit status is 1 when a year has no saved copy of its challenge page.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import ipaddress
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ARCHIVE = HERE / "archive"
MAX_BYTES = 40 * 1024 * 1024
MAX_REDIRECTS = 5
USER_AGENT = "Mozilla/5.0 (compatible; page-archiver/1.0)"
EXT = {"text/html": ".html", "application/pdf": ".pdf", "text/plain": ".txt", "application/xhtml+xml": ".html"}
REQUIRED_LABEL = "Challenge page"


class Refused(ValueError):
    """The URL points somewhere the archiver must not go."""


def check_url(url: str) -> urllib.parse.SplitResult:
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https"):
        raise Refused(f"refused: {parts.scheme or 'no'} scheme")
    if parts.username is not None or parts.password is not None:
        raise Refused("refused: credentials in the URL")
    if not parts.hostname:
        raise Refused("refused: no host")
    try:
        port = parts.port
    except ValueError as err:
        raise Refused("refused: bad port") from err
    if port not in (None, 80, 443):
        raise Refused(f"refused: port {port}")
    return parts


def public_address(host: str, port: int) -> str:
    """Resolve `host` and return one address, but only if every address it has is public."""
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror as err:
        raise urllib.error.URLError(f"cannot resolve {host}: {err}") from err
    addresses = []
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if not ip.is_global or ip.is_multicast:
            raise Refused(f"refused: {host} resolves to a non-public address")
        addresses.append(str(ip))
    if not addresses:
        raise urllib.error.URLError(f"cannot resolve {host}")
    return addresses[0]


class PublicHTTPConnection(http.client.HTTPConnection):
    """Connects to the address that was checked, so a second DNS answer cannot change the target."""

    def connect(self) -> None:
        self.sock = socket.create_connection((public_address(self.host, self.port), self.port), self.timeout)


class PublicHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, *args, context: ssl.SSLContext, **kwargs) -> None:
        super().__init__(*args, context=context, **kwargs)
        self._tls = context

    def connect(self) -> None:
        raw = socket.create_connection((public_address(self.host, self.port), self.port), self.timeout)
        self.sock = self._tls.wrap_socket(raw, server_hostname=self.host)


class PublicHTTPHandler(urllib.request.HTTPHandler):
    def http_open(self, req):
        return self.do_open(PublicHTTPConnection, req)


class PublicHTTPSHandler(urllib.request.HTTPSHandler):
    def __init__(self) -> None:
        super().__init__()
        self._tls = ssl.create_default_context()

    def https_open(self, req):
        return self.do_open(PublicHTTPSConnection, req, context=self._tls)


class CheckedRedirects(urllib.request.HTTPRedirectHandler):
    max_redirections = MAX_REDIRECTS

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def make_opener() -> urllib.request.OpenerDirector:
    # Built by hand so there is no file:, ftp: or proxy handler to be redirected into.
    opener = urllib.request.OpenerDirector()
    for handler in (PublicHTTPHandler(), PublicHTTPSHandler(), CheckedRedirects(),
                    urllib.request.HTTPDefaultErrorHandler(), urllib.request.HTTPErrorProcessor()):
        opener.add_handler(handler)
    return opener


def raw_wayback(url: str) -> str:
    """Ask the Wayback Machine for the page as captured, without its toolbar."""
    return re.sub(r"(web\.archive\.org/web/\d{14})/", r"\1id_/", url, count=1)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "page"


def fetch(opener: urllib.request.OpenerDirector, url: str) -> tuple[bytes, str]:
    target = raw_wayback(url)
    check_url(target)
    req = urllib.request.Request(target, headers={"User-Agent": USER_AGENT})
    with opener.open(req, timeout=60) as res:
        body = res.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("larger than 40 MB")
        return body, res.headers.get_content_type()


def wanted() -> list[dict]:
    catalog = json.loads((REPO / "catalog" / "bpic.json").read_text())
    rows = []
    for year in catalog["years"]:
        y = year["year"]
        seen = set()

        def add(label: str, url: str | None) -> None:
            if isinstance(url, str) and url.startswith(("http://", "https://")) and url not in seen:
                seen.add(url)
                rows.append({"year": y, "label": label, "url": url})

        add(REQUIRED_LABEL, year.get("challenge_page"))
        for d in year.get("datasets", []):
            doi = (d.get("doi_new_form") or d.get("doi") or "").split(" ")[0]
            if doi.startswith("10."):  # the dataset's record page, so its description and licence survive too
                add(f"Dataset record: {d.get('name') or doi}", f"https://doi.org/{doi}")
        content = HERE / "content" / f"bpic{y}.json"
        if content.exists():
            c = json.loads(content.read_text())
            add(f"{REQUIRED_LABEL} (as researched)", (c.get("challenge") or {}).get("source_url"))
            for s in c.get("sources") or []:
                add(s.get("label") or "Source", s.get("url"))
    return rows


def held(row: dict | None) -> bool:
    return bool(row) and row.get("status") == "saved" and (REPO / row["file"]).is_file()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()

    manifest_path = ARCHIVE / "MANIFEST.json"
    old = {}
    if manifest_path.exists():
        old = {(r.get("year"), r["url"]): r for r in json.loads(manifest_path.read_text())}

    opener = make_opener()
    out = []
    for i, row in enumerate(wanted(), 1):
        prev = old.get((row["year"], row["url"]))
        if held(prev) and not args.refresh:
            out.append({**prev, "label": row["label"]})
            continue
        try:
            body, ctype = fetch(opener, row["url"])
            if ctype not in EXT and body[:5] == b"%PDF-":
                ctype = "application/pdf"
            ext = EXT.get(ctype, ".bin")
            folder = ARCHIVE / f"bpic{row['year']}"
            folder.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256(body).hexdigest()
            path = folder / f"{slug(row['label'])}-{digest[:8]}{ext}"
            path.write_bytes(body)
            out.append({**row, "status": "saved", "file": path.relative_to(REPO).as_posix(),
                        "size_bytes": len(body), "sha256": digest, "retrieved": date.today().isoformat()})
            print(f"[{i}] saved  {row['year']} {row['label'][:50]}")
        except (urllib.error.URLError, http.client.HTTPException, ValueError, TimeoutError, OSError) as err:
            print(f"[{i}] FAILED {row['year']} {row['url'][:70]}: {err}", file=sys.stderr)
            if held(prev) and not isinstance(err, Refused):
                # A refresh that fails keeps the copy we already have.
                out.append({**prev, "label": row["label"]})
            else:
                out.append({**row, "status": "error", "error": str(err)[:200], "retrieved": date.today().isoformat()})
        time.sleep(1.0)

    # Write the list in one step, then drop saved pages that nothing in it points at any more.
    ARCHIVE.mkdir(exist_ok=True)
    tmp = manifest_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(out, indent=1) + "\n")
    os.replace(tmp, manifest_path)
    keep = {r["file"] for r in out if r["status"] == "saved"}
    for path in ARCHIVE.glob("bpic*/*"):
        if path.is_file() and path.relative_to(REPO).as_posix() not in keep:
            path.unlink()

    saved = sum(1 for r in out if r["status"] == "saved")
    print(f"{saved} of {len(out)} pages held in {ARCHIVE.relative_to(REPO)}")
    years = sorted({r["year"] for r in out})
    without = [y for y in years
               if not any(r["year"] == y and r["status"] == "saved" and r["label"].startswith(REQUIRED_LABEL) for r in out)]
    for y in without:
        print(f"no saved challenge page for {y}", file=sys.stderr)
    return 1 if without else 0


if __name__ == "__main__":
    sys.exit(main())
