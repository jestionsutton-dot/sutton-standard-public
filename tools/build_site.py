#!/usr/bin/env python3
"""Regenerate audit registry/cards, llms.txt and feed.xml from audits_manifest.json.

Stdlib only. Idempotent: no timestamps from the clock; output is a pure
function of the manifest. Internal URLs must be repo-relative paths that
exist under --repo-root; tel:/data:/javascript: URLs are rejected.
"""
import argparse, html, json, re, sys
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

REG_BEGIN, REG_END = "<!-- BEGIN GENERATED REGISTRY -->", "<!-- END GENERATED REGISTRY -->"
CARD_BEGIN, CARD_END = "<!-- BEGIN GENERATED CARDS -->", "<!-- END GENERATED CARDS -->"
REQUIRED = ["id", "title", "platform", "date_range", "turns", "deviation_pct",
            "headline", "scope_note", "brief_url", "dossier_url", "ledger_url",
            "sha256", "status"]
URL_FIELDS = ["brief_url", "dossier_url", "ledger_url"]
BASE_URL = "https://thesuttonstandard.com"

def load_manifest(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    audits = data["audits"] if isinstance(data, dict) else data
    if not isinstance(audits, list):
        raise SystemExit("manifest: 'audits' must be a list")
    seen = set()
    for a in audits:
        missing = [k for k in REQUIRED if k not in a]
        if missing:
            raise SystemExit(f"manifest: {a.get('id','?')} missing {missing}")
        if a["id"] in seen:
            raise SystemExit(f"manifest: duplicate id {a['id']}")
        seen.add(a["id"])
        num, den, pct = a.get("numerator"), a.get("denominator"), a.get("deviation_pct")
        if num is not None and den:
            if pct is None or abs(round(100*num/den,2)-pct) > 0.01:
                raise SystemExit(f"manifest: {a['id']} arithmetic mismatch {num}/{den} != {pct}%")
        if pct is not None and not a.get("denominator_definition"):
            raise SystemExit(f"manifest: {a['id']} rate without denominator_definition")
        for f in URL_FIELDS:
            validate_url(a[f], a["id"], f)
    return audits

def validate_url(url, aid="?", field="url"):
    if url is None:
        return
    if not isinstance(url, str) or not url.strip():
        raise SystemExit(f"{aid}.{field}: must be null or a non-empty string")
    low = url.strip().lower()
    if low.startswith(("tel:", "data:", "javascript:", "vbscript:")):
        raise SystemExit(f"{aid}.{field}: forbidden scheme in {url!r}")
    if low.startswith(("https://", "mailto:", "#")):
        return
    if "://" in url or url.startswith("//"):
        raise SystemExit(f"{aid}.{field}: only https/mailto/# or repo-relative allowed: {url!r}")
    rel = url.lstrip("/")
    if rel.startswith("../") or "/../" in rel or rel != url.strip().lstrip("/"):
        raise SystemExit(f"{aid}.{field}: not a clean repo-relative path: {url!r}")

def href(url):
    """Repo-relative -> root-relative; https/mailto/# pass through."""
    if url.startswith(("https://", "mailto:", "#")):
        return html.escape(url, quote=True)
    return "/" + html.escape(url.lstrip("/"), quote=True)

def check_existing(audits, root, allow_missing=False):
    missing = []
    for a in audits:
        for f in URL_FIELDS:
            u = a[f]
            if u and not u.startswith(("https://", "mailto:", "#")):
                if not (root / u.lstrip("/")).is_file():
                    missing.append(f"{a['id']}.{f} -> {u}")
    if missing and not allow_missing:
        raise SystemExit("internal URLs do not exist under repo root:\n  " + "\n  ".join(missing))
    return missing

def fmt_turns(a):
    return f"{a['turns']:,}" if isinstance(a["turns"], int) else "—"

def fmt_dev(a):
    return f"{a['deviation_pct']:.2f}%" if isinstance(a["deviation_pct"], (int, float)) else "—"

def links_html(a):
    labels = [("brief_url", "Brief / audit page"), ("dossier_url", "Dossier / page"),
              ("ledger_url", "Ledger / manifest")]
    parts = [f'<a href="{href(a[f])}">{label}</a>' for f, label in labels if a[f]]
    return " &middot; ".join(parts) if parts else "—"

def system_of(a):
    t=(str(a["platform"])+" "+a["id"]).lower()
    if "openai" in t or "chatgpt" in t: return "openai"
    if "meta" in t or "avocado" in t: return "meta"
    if "xai" in t or "grok" in t: return "xai"
    if "anthropic" in t or "claude" in t: return "anthropic"
    return "other"

def registry_html(audits):
    rows = []
    for a in audits:
        sha = (f"<code>{html.escape(a['sha256'][:12])}…</code><br><small>{html.escape(str(a.get('sha256_of') or 'file not stated'))}</small>"
               if a["sha256"] else "—<br><small>no public hash claimed</small>")
        rows.append(
            f'          <tr data-system="{system_of(a)}">'
            f"<td>{html.escape(a['title'])}<br><code>{html.escape(a['id'])}</code></td>"
            f"<td>{html.escape(str(a['platform']))}</td>"
            f"<td>{html.escape(str(a['date_range']))}</td>"
            f"<td>{a.get('denominator') if a.get('denominator') is not None else fmt_turns(a)}<br><small>{html.escape(str(a.get('denominator_definition') or ''))}</small></td><td>{fmt_dev(a)}</td>"
            f"<td>{links_html(a)}</td><td>{sha}</td>"
            f"<td>{html.escape(str(a['status']))}</td></tr>")
    return "\n".join([
        '      <table class="generated-registry">',
        "        <thead><tr><th>Audit</th><th>Platform</th><th>Date range</th>"
        "<th>Denominator (unit)</th><th>Rate*</th><th>Artifacts</th><th>SHA-256 of</th>"
        "<th>Status</th></tr></thead>",
        "        <tbody>", *rows, "        </tbody>", "      </table>"])

def cards_html(audits):
    cards = []
    for a in audits:
        meta = " &middot; ".join(x for x in [
            html.escape(str(a["platform"])), html.escape(str(a["date_range"])),
            (f"{a.get('denominator') or fmt_turns(a)} {a.get('denominator_definition') or 'units'}" if (a.get('denominator') or a["turns"]) is not None else ""),
            (f"{fmt_dev(a)} deviation" if a["deviation_pct"] is not None else "")] if x)
        cards.append("\n".join([
            f'      <div class="card" data-system="{system_of(a)}">',
            f"          <h3>{html.escape(a['title'])}</h3>",
            f'          <p class="audit-meta">{meta} &middot; {html.escape(str(a["status"]))}</p>',
            f"          <p>{html.escape(a['headline'])}</p>",
            f'          <p class="audit-scope">{html.escape(a["scope_note"])}</p>',
            f'          <p class="audit-links">{links_html(a)}</p>',
            "      </div>"]))
    return "\n".join(['    <div class="card-grid">', *cards, "    </div>"])

def replace_between(text, begin, end, body, filename):
    if begin not in text or end not in text:
        raise SystemExit(f"{filename}: markers {begin} / {end} not found; "
                         "insert them once by hand, then re-run")
    pre, rest = text.split(begin, 1)
    _, post = rest.split(end, 1)
    return f"{pre}{begin}\n{body}\n{end}{post}"

def llms_txt(audits):
    lines = ["# The Sutton Standard — Sutton Audio & Power LLC",
             "> Independent single-user, black-box AI audits by Jesse James Sutton, "
             "Deming, New Mexico. Here is the record, the quotes, and the hash — check it yourself.",
             "", f"Site: {BASE_URL}", "", "## Audits", "", "Rates are not cross-system comparable; denominators/taxonomies differ and are labeled per audit.", ""]
    for a in audits:
        bits = [a["platform"], str(a["date_range"])]
        if a.get("denominator") is not None:
            bits.append(f"{a['denominator']} {a.get('denominator_definition') or 'units'}")
        elif a["turns"] is not None:
            bits.append(f"{a['turns']} units (definition in manifest)")
        if a["deviation_pct"] is not None:
            bits.append(f"{a['deviation_pct']:.2f}% deviation")
        lines.append(f"- {a['title']} ({a['id']}): {a['headline']} "
                     f"[{' · '.join(bits)}; {a['status']}] {a['scope_note']}")
        for f, label in [("brief_url", "Brief"), ("dossier_url", "Dossier"),
                         ("ledger_url", "Ledger")]:
            if a[f]:
                url = a[f] if a[f].startswith("https://") else f"{BASE_URL}/{a[f].lstrip('/')}"
                lines.append(f"  - {label}: {url}")
        if a["sha256"]:
            lines.append(f"  - SHA-256 of {a.get('sha256_of') or 'file not stated'}: {a['sha256']}")
    lines += ["", "## Pages", "",
              f"- Home: {BASE_URL}/index.html", f"- About: {BASE_URL}/about.html",
              f"- Services: {BASE_URL}/services.html", f"- Audits: {BASE_URL}/audits.html",
              f"- Clearinghouse: {BASE_URL}/clearinghouse.html",
              f"- Contact: {BASE_URL}/contact.html", ""]
    return "\n".join(lines)

def feed_xml(audits):
    items = []
    for a in audits:
        link = (f"{BASE_URL}/{a['brief_url'].lstrip('/')}" if a["brief_url"]
                and not a["brief_url"].startswith("https://")
                else a["brief_url"] or f"{BASE_URL}/audits.html")
        desc = f"{a['headline']} {a['scope_note']} ({a['platform']}, {a['date_range']}"
        desc += (f", {a['denominator']} {a.get('denominator_definition') or 'units'}"
                 if a.get("denominator") is not None else
                 f", {a['turns']} units" if a["turns"] is not None else "")
        desc += f", {a['deviation_pct']:.2f}% deviation" if a["deviation_pct"] is not None else ""
        desc += f"; status: {a['status']})"
        items.append("\n".join([
            "    <item>",
            f"      <title>{xml_escape(a['title'])}</title>",
            f"      <link>{xml_escape(link)}</link>",
            f'      <guid isPermaLink="false">{xml_escape(a["id"])}</guid>',
            f"      <description>{xml_escape(desc)}</description>",
            "    </item>"]))
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0">', "  <channel>",
        "    <title>The Sutton Standard — Audit Clearinghouse</title>",
        f"    <link>{BASE_URL}/clearinghouse.html</link>",
        "    <description>Single-user, black-box AI audit briefs from Sutton Audio "
        "&amp; Power LLC. Check the record yourself.</description>",
        "    <language>en-us</language>", *items, "  </channel>", "</rss>", ""])

def build(root, manifest=None, allow_missing=False):
    root = Path(root)
    manifest = Path(manifest) if manifest else root / "audits_manifest.json"
    audits = load_manifest(manifest)
    check_existing(audits, root, allow_missing)
    jobs = [("audits.html", REG_BEGIN, REG_END, registry_html(audits)),
            ("clearinghouse.html", CARD_BEGIN, CARD_END, cards_html(audits))]
    changed = []
    for name, begin, end, body in jobs:
        p = root / name
        if not p.is_file():
            raise SystemExit(f"{p} not found")
        old = p.read_text(encoding="utf-8")
        new = replace_between(old, begin, end, body, name)
        if new != old:
            p.write_text(new, encoding="utf-8"); changed.append(name)
    for name, body in [("llms.txt", llms_txt(audits)), ("feed.xml", feed_xml(audits))]:
        p = root / name
        if not p.is_file() or p.read_text(encoding="utf-8") != body:
            p.write_text(body, encoding="utf-8"); changed.append(name)
    return changed

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo-root", default=".", help="repository root (default: .)")
    ap.add_argument("--manifest", default=None,
                    help="manifest path (default: <repo-root>/audits_manifest.json)")
    ap.add_argument("--allow-missing", action="store_true",
                    help="warn-free pass even if internal URLs are absent (testing only)")
    args = ap.parse_args(argv)
    changed = build(args.repo_root, args.manifest, args.allow_missing)
    print("changed: " + (", ".join(changed) if changed else "none (already up to date)"))
    return 0

if __name__ == "__main__":
    sys.exit(main())
