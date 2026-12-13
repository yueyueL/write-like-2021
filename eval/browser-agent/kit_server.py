#!/usr/bin/env python3
"""Local bridge between a browser agent and this repository. Standard library only.

  python3 eval/browser-agent/kit_server.py              # serves http://127.0.0.1:8765
  python3 eval/browser-agent/kit_server.py --port 9000

A browser agent such as Claude in Chrome cannot read or write files on this computer. This server lets it:

  GET  /                  index: instructions, links to every kit file, the save forms
  GET  /file/<path>       a repository file as plain text (skill, references, prompts, eval texts)
  GET  /submit            forms to save results
  POST /submit            kind=csv: append GPTZero rows to eval/results/gptzero.csv
                          kind=text: save a new text under eval/outputs/<new condition>/, eval/heldout/, eval/ab/,
                          or eval/own-writing/{outputs,replies}/<condition>/
  GET  /results           the GPTZero CSV saved so far, with a summary table

Safety: listens on 127.0.0.1 only; checks the Host header; every save needs the session token embedded in
the forms, so other websites cannot post to it; reads only the kit paths, never a folder named private (such as
eval/private/, which is gitignored); writes only CSV rows and .md files in the folders above; never touches the
original benchmark outputs or the own-writing drafts.
"""
import argparse
import csv
import datetime as dt
import html
import io
import os
import re
import secrets
import subprocess
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOKEN = secrets.token_hex(12)
FIELDS = ["date", "condition", "sample", "run", "predicted_class", "ai", "mixed", "human", "ai_paraphrased",
          "confidence", "words", "source", "notes"]
READABLE = ("SKILL.md", "LICENSE", "references/", "prompts/", "scripts/scan.py", "eval/")
PROTECTED = {"blader-humanizer", "aiscientists-academic-humanizer", "matsui-humanizer-academic", "ours-polish",
             "ours-rebuild", "ours-rebuild-specifics"}
SEG = r"[a-z0-9][a-z0-9-]*"
NAME = r"[A-Za-z0-9][A-Za-z0-9._-]*\.md"
WRITABLE = re.compile(r"^eval/(?:outputs/(%s)|heldout/(?:samples|author-notes|ledgers|outputs/%s)|ab/%s"
                      r"|own-writing/(?:outputs|replies)/%s)/%s$" % (SEG, SEG, SEG, SEG, NAME))
HIDDEN = {"__pycache__", "gptzero-raw", "private", "incoming", "cache", "before"}
CSV_PATH = os.path.join(ROOT, "eval", "results", "gptzero.csv")
LOG_PATH = os.path.join(ROOT, "eval", "results", "submissions.log")
MAX_BYTES = 1_000_000

STYLE = "<style>body{font-family:sans-serif;max-width:60em;margin:2em auto;line-height:1.4}textarea{width:100%}" \
        "pre{background:#f4f4f4;padding:1em;overflow:auto}code{background:#f4f4f4}</style>"


def log(line):
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as fh:
        fh.write("%s %s\n" % (dt.datetime.now().isoformat(timespec="seconds"), line))


def safe_read_path(rel):
    rel = urllib.parse.unquote(rel).lstrip("/")
    norm = os.path.normpath(rel).replace(os.sep, "/")
    if norm.startswith("..") or os.path.isabs(norm) or not norm.startswith(READABLE):
        return None
    if HIDDEN.intersection(norm.split("/")):
        return None
    full = os.path.join(ROOT, norm)
    return full if os.path.isfile(full) else None


def kit_files():
    out = []
    for top in READABLE:
        full = os.path.join(ROOT, top)
        if os.path.isfile(full):
            out.append(top)
            continue
        for dirpath, dirnames, filenames in os.walk(full):
            dirnames[:] = sorted(d for d in dirnames if d not in HIDDEN)
            for name in sorted(filenames):
                if name.endswith((".md", ".csv", ".py")):
                    out.append(os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, "/"))
    return out


def page(title, body):
    return ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title>%s</head><body><h1>%s</h1>%s"
            "</body></html>" % (html.escape(title), STYLE, html.escape(title), body)).encode("utf-8")


def forms():
    return """
<h2>Save GPTZero rows</h2>
<p>Paste CSV rows with these 13 columns (a header row is optional):<br><code>%s</code></p>
<form method="post" action="/submit"><input type="hidden" name="token" value="%s"><input type="hidden" name="kind" value="csv">
<textarea name="content" rows="14" placeholder="2026-12-12,samples,01-abstract-se,1,ai,100%%,0%%,0%%,,highly confident,221,web,&quot;first highlighted sentence&quot;"></textarea>
<p><button type="submit" id="save-csv">Save rows</button></p></form>
<h2>Save a text</h2>
<p>Allowed paths: <code>eval/outputs/&lt;new-condition&gt;/NAME.md</code>, <code>eval/heldout/{samples,author-notes,ledgers}/NAME.md</code>,
<code>eval/heldout/outputs/&lt;condition&gt;/NAME.md</code>, <code>eval/ab/&lt;condition&gt;/NAME.md</code>,
<code>eval/own-writing/outputs/&lt;condition&gt;/NAME.md</code>, <code>eval/own-writing/replies/&lt;condition&gt;/NAME.md</code>.
Lowercase condition names with hyphens.</p>
<form method="post" action="/submit"><input type="hidden" name="token" value="%s"><input type="hidden" name="kind" value="text">
<p><input name="path" size="80" placeholder="eval/outputs/claude-web-rebuild/01-abstract-se.md"></p>
<textarea name="content" rows="16" placeholder="The full text, exactly as produced."></textarea>
<p><button type="submit" id="save-text">Save text</button></p></form>""" % (",".join(FIELDS), TOKEN, TOKEN)


def summary():
    if not os.path.exists(CSV_PATH):
        return "(no results yet)"
    res = subprocess.run([sys.executable, os.path.join(ROOT, "eval", "report.py"), CSV_PATH],
                         capture_output=True, text=True)
    return res.stdout or res.stderr or "(no rows yet)"


def parse_csv(content):
    """Rows and errors for pasted GPTZero CSV; a header row is skipped. Writes nothing."""
    reader = csv.reader(io.StringIO(content.strip()))
    rows, errors = [], []
    for i, row in enumerate(reader, 1):
        if not row or all(not c.strip() for c in row):
            continue
        if [c.strip() for c in row[:3]] == FIELDS[:3]:
            continue  # header row
        if len(row) != len(FIELDS):
            errors.append("line %d has %d fields, expected %d" % (i, len(row), len(FIELDS)))
            continue
        if not row[1].strip() or not row[2].strip():
            errors.append("line %d: condition and sample are required" % i)
            continue
        rows.append([c.strip() for c in row])
    return rows, errors


def save_csv(content):
    rows, errors = parse_csv(content)
    if errors:
        return False, "Nothing saved. Fix these lines and resubmit all rows:\n" + "\n".join(errors)
    if not rows:
        return False, "No rows found."
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    new_file = not os.path.exists(CSV_PATH) or os.path.getsize(CSV_PATH) == 0
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new_file:
            w.writerow(FIELDS)
        w.writerows(rows)
    log("csv +%d rows (%s)" % (len(rows), ", ".join(sorted({r[1] for r in rows}))))
    return True, "Saved %d rows to eval/results/gptzero.csv." % len(rows)


def check_path(path):
    """None if a text may be saved at this path, otherwise the reason it may not. Writes nothing."""
    path = (path or "").strip().lstrip("/")
    m = WRITABLE.match(path)
    if not m or ".." in path:
        return "Path not allowed: %s" % path
    if m.group(1) and m.group(1) in PROTECTED:
        return "eval/outputs/%s holds the original benchmark; use a new condition name." % m.group(1)
    return None


def save_text(path, content):
    path = (path or "").strip().lstrip("/")
    problem = check_path(path)
    if problem:
        return False, problem
    full = os.path.join(ROOT, path)
    existed = os.path.exists(full)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        fh.write(content.replace("\r\n", "\n").strip() + "\n")
    log("text %s %s (%d words)" % ("overwrote" if existed else "saved", path, len(content.split())))
    return True, "%s %s (%d words)." % ("Overwrote" if existed else "Saved", path, len(content.split()))


class Handler(BaseHTTPRequestHandler):
    def _host_ok(self):
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, b"forbidden")
        url = urllib.parse.urlparse(self.path)
        if url.path == "/":
            links = "".join("<li><a href='/file/%s'>%s</a></li>" % (urllib.parse.quote(f), html.escape(f))
                            for f in kit_files())
            body = ("<p>Write Like 2021 test kit. Start with <a href='/file/eval/browser-agent/START-HERE.md'>"
                    "START-HERE.md</a>, then <a href='/file/eval/browser-agent/TASKS-CHROME.md'>TASKS-CHROME.md</a> "
                    "(Claude in Chrome). "
                    "Save results on <a href='/submit'>/submit</a>; see what is saved on <a href='/results'>/results</a>.</p>"
                    "<h2>Files</h2><ul>%s</ul>" % links)
            return self._send(200, page("Write Like 2021 test kit", body))
        if url.path.startswith("/file/"):
            full = safe_read_path(url.path[len("/file/"):])
            if not full:
                return self._send(404, b"not found", "text/plain")
            with open(full, "rb") as fh:
                return self._send(200, fh.read(), "text/plain; charset=utf-8")
        if url.path == "/submit":
            return self._send(200, page("Save results", forms()))
        if url.path == "/results":
            rows = open(CSV_PATH, encoding="utf-8").read() if os.path.exists(CSV_PATH) else ""
            body = "<h2>Summary</h2><pre>%s</pre><h2>eval/results/gptzero.csv</h2><pre>%s</pre>" % (
                html.escape(summary()), html.escape(rows))
            return self._send(200, page("Saved results", body))
        return self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if not self._host_ok() or self.path != "/submit":
            return self._send(403, b"forbidden")
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BYTES:
            return self._send(413, page("Too large", "<p>Submit at most 1 MB at a time.</p>"))
        data = urllib.parse.parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)
        get = lambda k: (data.get(k) or [""])[0]
        if not secrets.compare_digest(get("token"), TOKEN):
            return self._send(403, page("Forbidden", "<p>Missing or wrong token. Reload /submit and try again.</p>"))
        if get("kind") == "csv":
            ok, msg = save_csv(get("content"))
        elif get("kind") == "text":
            ok, msg = save_text(get("path"), get("content"))
        else:
            ok, msg = False, "Unknown kind."
        body = "<p id='result'><b>%s</b></p><pre>%s</pre>%s" % ("OK" if ok else "NOT SAVED", html.escape(msg), forms())
        return self._send(200 if ok else 400, page("Save results", body))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print("Write Like 2021 kit server: http://127.0.0.1:%d  (Ctrl+C to stop)" % args.port, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
