#!/usr/bin/env python3
"""Check every source link in public/index.html (S_SG and S_MY).

Prints a Markdown report. Exit code 1 if any link looks dead
(HTTP 404/410, DNS failure, or a redirect to a site's home page).
Sites that block bots (403, 429, 999, timeouts) are listed as
"could not check" and do not fail the run.

Usage: python3 scripts/freshness/check_links.py [public/index.html] [--out report.md]
"""
import re, sys, socket, ssl, urllib.request, urllib.error
from urllib.parse import urlparse

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

def sources(html):
    out = []
    for cc in ("SG", "MY"):
        m = re.search(r"const S_%s=\{(.*?)\n\};" % cc, html, re.S)
        if not m:
            continue
        for key, label, url in re.findall(r'(\w+):\["([^"]*)","([^"]+)"\]', m.group(1)):
            out.append((cc, key, label, url))
    return out

def used_by(html, cc, key):
    m = re.search(r"const D_%s=\[(.*?)\n\];" % cc, html, re.S)
    if not m:
        return []
    brands = []
    for line in m.group(1).splitlines():
        s = re.search(r's:\[([^\]]*)\]', line)
        b = re.search(r'b:"([^"]+)"', line)
        if s and b and ('"%s"' % key) in s.group(1):
            brands.append(b.group(1))
    return brands

def check(url):
    """Return (status, detail): status is ok / dead / unknown."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            final = r.geturl()
            code = r.status
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return "dead", "HTTP %d" % e.code
        return "unknown", "HTTP %d (site may block bots)" % e.code
    except urllib.error.URLError as e:
        if isinstance(e.reason, socket.gaierror):
            return "dead", "domain not found"
        return "unknown", str(e.reason)[:80]
    except (socket.timeout, TimeoutError, ssl.SSLError, ConnectionError) as e:
        return "unknown", type(e).__name__
    p0, p1 = urlparse(url), urlparse(final)
    if p1.path in ("", "/") and p0.path not in ("", "/"):
        return "dead", "redirects to home page " + final
    if final.rstrip("/") != url.rstrip("/"):
        return "ok", "HTTP %d, redirects to %s" % (code, final)
    return "ok", "HTTP %d" % code

def main():
    args = [a for a in sys.argv[1:]]
    out = None
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; del args[i:i + 2]
    path = args[0] if args else "public/index.html"
    html = open(path, encoding="utf-8").read()
    rows, dead = [], 0
    for cc, key, label, url in sources(html):
        st, detail = check(url)
        dead += st == "dead"
        rows.append((st, cc, key, label, url, detail, used_by(html, cc, key)))
    icon = {"ok": "OK", "dead": "DEAD", "unknown": "?"}
    lines = ["# Source link check", "",
             "%d links checked: %d dead, %d could not be checked." % (
                 len(rows), dead, sum(r[0] == "unknown" for r in rows)), "",
             "| | Country | Source | Detail | Used by |", "|---|---|---|---|---|"]
    for st, cc, key, label, url, detail, brands in sorted(rows, key=lambda r: (r[0] != "dead", r[0] != "unknown")):
        b = ", ".join(brands[:6]) + (" +%d more" % (len(brands) - 6) if len(brands) > 6 else "")
        lines.append("| %s | %s | [%s](%s) (`%s`) | %s | %s |" % (icon[st], cc, label, url, key, detail, b or "-"))
    report = "\n".join(lines) + "\n"
    print(report)
    if out:
        open(out, "w", encoding="utf-8").write(report)
    sys.exit(1 if dead else 0)

if __name__ == "__main__":
    main()
