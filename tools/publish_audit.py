#!/usr/bin/env python3
"""Publish one audit brief into the repo and regenerate the site. Stdlib only.

Copies the brief to audits/<id-lower>/<filename>, computes its SHA-256,
appends/updates audits_manifest.json, then runs build_site.build().
Fails closed on a duplicate id unless --update is given. Never contacts
anyone and never runs git: review the diff and commit by hand.
"""
import argparse, hashlib, json, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site  # noqa: E402

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("brief", help="brief file to publish (.md or .html)")
    ap.add_argument("--repo-root", default=".", help="repository root (default: .)")
    ap.add_argument("--manifest", default=None,
                    help="manifest path (default: <repo-root>/audits_manifest.json)")
    ap.add_argument("--id", required=True, dest="audit_id")
    ap.add_argument("--title", required=True)
    ap.add_argument("--platform", required=True)
    ap.add_argument("--headline", required=True)
    ap.add_argument("--date-range", default="", help="e.g. '2026-01 to 2026-03'")
    ap.add_argument("--turns", type=int, default=None)
    ap.add_argument("--deviation", type=float, default=None, help="deviation percent, e.g. 6.59")
    ap.add_argument("--scope-note", default="Single-user audit; no platform-wide claim.")
    ap.add_argument("--status", default="published")
    ap.add_argument("--dossier-url", default=None, help="existing repo-relative path or https URL")
    ap.add_argument("--ledger-url", default=None, help="existing repo-relative path or https URL")
    ap.add_argument("--update", action="store_true",
                    help="allow replacing an existing manifest entry with the same id")
    args = ap.parse_args(argv)

    if not ID_RE.match(args.audit_id) or ".." in args.audit_id:
        raise SystemExit(f"invalid --id: {args.audit_id!r}")
    src = Path(args.brief)
    if not src.is_file():
        raise SystemExit(f"brief not found: {src}")
    if src.suffix.lower() not in (".md", ".html"):
        raise SystemExit("brief must be .md or .html")
    if args.turns is not None and args.turns < 0:
        raise SystemExit("--turns must be >= 0")
    if args.deviation is not None and not (0 <= args.deviation <= 100):
        raise SystemExit("--deviation must be between 0 and 100")

    root = Path(args.repo_root)
    manifest_path = Path(args.manifest) if args.manifest else root / "audits_manifest.json"
    if manifest_path.is_file():
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    else:
        data = {"site": "The Sutton Standard", "base_url": build_site.BASE_URL,
                "publisher": "Sutton Audio & Power LLC", "audits": []}
    audits = data["audits"] if isinstance(data, dict) else data
    existing = [a for a in audits if a.get("id") == args.audit_id]
    if existing and not args.update:
        raise SystemExit(f"duplicate id {args.audit_id}: re-run with --update to replace it")

    for field, url in [("dossier_url", args.dossier_url), ("ledger_url", args.ledger_url)]:
        build_site.validate_url(url, args.audit_id, field)
        if url and not url.startswith(("https://", "mailto:", "#")) \
                and not (root / url.lstrip("/")).is_file():
            raise SystemExit(f"{field} does not exist under repo root: {url}")

    dest_dir = root / "audits" / args.audit_id.lower()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if dest.resolve() != src.resolve():
        shutil.copyfile(src, dest)
    digest = sha256_of(dest)
    brief_url = dest.relative_to(root).as_posix() if dest.is_relative_to(root) \
        else f"audits/{args.audit_id.lower()}/{src.name}"

    entry = {"id": args.audit_id, "title": args.title, "platform": args.platform,
             "date_range": args.date_range, "turns": args.turns,
             "deviation_pct": args.deviation, "headline": args.headline,
             "scope_note": args.scope_note, "brief_url": brief_url,
             "dossier_url": args.dossier_url, "ledger_url": args.ledger_url,
             "sha256": digest, "status": args.status}
    if existing:
        audits[audits.index(existing[0])] = entry
    else:
        audits.append(entry)
    if isinstance(data, dict):
        data["audits"] = audits
    manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                             encoding="utf-8")

    changed = build_site.build(root, manifest_path)
    print(f"published {args.audit_id}: {brief_url}")
    print(f"sha256: {digest}")
    print("regenerated: " + (", ".join(changed) if changed else "none"))
    print("next: review the diff, then commit/push by hand (this tool does not).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
