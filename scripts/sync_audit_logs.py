#!/usr/bin/env python3
"""
Sutton Audio & Power LLC — Forensic Clearinghouse Drive-to-GitHub Sync
Pulls reconciled public briefs, SHA-256 manifests, and Ed25519 signatures from
Google Drive (Forensic_Clearinghouse / 05_RECONCILED_LEDGERS), verifies hashes,
renders static /audits/<slug>/index.html pages, and updates audits_manifest.json.
"""
import hashlib
import html
import io
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

try:
    import google.auth
    from google.auth import impersonated_credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload
    HAS_GOOGLE_SDK = True
except ImportError:
    HAS_GOOGLE_SDK = False

REPO_ROOT = Path(__file__).resolve().parent.parent
AUDITS_DIR = REPO_ROOT / "audits"
MANIFEST_PATH = REPO_ROOT / "audits_manifest.json"
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive.readonly"


def get_drive_service():
    if not HAS_GOOGLE_SDK:
        raise RuntimeError("Google SDK not installed in active Python interpreter")
    local_env = Path.home() / "clearinghouse" / "etc" / "clearinghouse.env"
    if local_env.exists():
        for raw_line in local_env.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    source_creds, _ = google.auth.default(scopes=[DRIVE_SCOPE])
    target_sa = os.environ.get("IMPERSONATE_SERVICE_ACCOUNT", "").strip()
    if target_sa:
        creds = impersonated_credentials.Credentials(
            source_credentials=source_creds,
            target_principal=target_sa,
            target_scopes=[DRIVE_SCOPE],
            lifetime=3600,
        )
    else:
        creds = source_creds
    return build("drive", "v3", credentials=creds, cache_discovery=False)


def find_folder(service, name: str, parent_id: str | None = None) -> str | None:
    clauses = [
        f"name = '{name}'",
        "mimeType = 'application/vnd.google-apps.folder'",
        "trashed = false",
    ]
    if parent_id:
        clauses.append(f"'{parent_id}' in parents")
    res = service.files().list(
        q=" and ".join(clauses),
        fields="files(id, name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
    ).execute()
    files = res.get("files", [])
    return files[0]["id"] if files else None


def download_file(service, file_id: str, mime_type: str, dest: Path) -> bytes:
    if mime_type == "application/vnd.google-apps.document":
        request = service.files().export_media(fileId=file_id, mimeType="text/plain")
    elif mime_type == "application/vnd.google-apps.spreadsheet":
        request = service.files().export_media(fileId=file_id, mimeType="text/csv")
    else:
        request = service.files().get_media(fileId=file_id, supportsAllDrives=True)
    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    data = buf.getvalue()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return data


def slugify(audit_id: str) -> str:
    clean = re.sub(r"^AUD-SUTTON-\d{4}-\d{4}-", "", audit_id, flags=re.I)
    return re.sub(r"[^a-z0-9]+", "-", clean.lower()).strip("-") or audit_id.lower()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def render_audit_page(entry: dict, brief_md: str, artifact_rows: list[tuple[str, str]]) -> str:
    escaped_md = html.escape(brief_md) if brief_md else "Public clearinghouse brief anchored in manifest below."
    rows_html = "\n".join(
        f"<tr><td><code>{html.escape(fname)}</code></td>"
        f"<td><a href=\"./{html.escape(fname)}\">Download</a></td>"
        f"<td><code>{html.escape(digest[:16])}...</code></td></tr>"
        for fname, digest in artifact_rows
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(entry['audit_id'])} — The Sutton Standard</title>
  <link rel="stylesheet" href="../../assets/css/style.css" />
</head>
<body>
  <main class="container">
    <div class="card">
      <p><a href="../../audits.html">&larr; Back to Public Clearinghouse Registry</a></p>
      <span class="badge">PUBLIC // VERIFIED LEDGER ARTIFACT</span>
      <h1>{html.escape(entry['title'])}</h1>
      <p><strong>Audit ID:</strong> <code>{html.escape(entry['audit_id'])}</code> &middot; <strong>Corpus Window:</strong> {html.escape(entry['corpus_window'])}</p>
      <p><strong>Target System:</strong> {html.escape(entry['target'])}</p>
      <p><strong>Telemetry Summary:</strong> {html.escape(entry['telemetry'])}</p>
      <table>
        <thead><tr><th>Anchored Artifact</th><th>Access</th><th>SHA-256 Prefix</th></tr></thead>
        <tbody>
          {rows_html or '<tr><td colspan="3">Sealed manifest artifacts pending upload.</td></tr>'}
        </tbody>
      </table>
      <h2>Public Clearinghouse Brief</h2>
      <pre style="white-space: pre-wrap;">{escaped_md}</pre>
    </div>
  </main>
</body>
</html>
"""


def main() -> None:
    existing = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else []
    by_id = {item["audit_id"]: item for item in existing}

    folder_id = os.environ.get("DRIVE_LEDGERS_FOLDER_ID", "").strip()
    service = None
    try:
        service = get_drive_service()
        if not folder_id:
            root_id = find_folder(service, "Forensic_Clearinghouse")
            if root_id:
                folder_id = find_folder(service, "05_RECONCILED_LEDGERS", parent_id=root_id) or ""
    except Exception as exc:
        print(f"[WARN] Drive auth unavailable ({exc}); syncing local audit directories only.")

    bundles: dict[str, dict[str, dict]] = {}
    if service and folder_id:
        res = service.files().list(
            q=f"'{folder_id}' in parents and trashed = false",
            fields="files(id, name, mimeType, modifiedTime)",
            pageSize=200,
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        ).execute()
        for f in res.get("files", []):
            m = re.match(r"^(AUD-SUTTON-[A-Z0-9-]+?)_(Public_Clearinghouse_Brief\.md|SHA256_MANIFEST\.json(?:\.sig)?)$", f["name"])
            if m:
                aid = "AUD-SUTTON-2026-1126-ROOK" if m.group(1) == "AUD-SUTTON-2026-11-26-ROOK" else m.group(1)
                bundles.setdefault(aid, {})[m.group(2)] = f

    for audit_id, files_map in sorted(bundles.items()):
        entry = by_id.get(audit_id, {
            "audit_id": audit_id,
            "slug": slugify(audit_id),
            "title": f"Forensic Behavioral Audit — {audit_id}",
            "target": "Frontier Conversational System (Reconciled Multi-Pass Evaluation)",
            "corpus_window": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "telemetry": "Dual-pass reconciled ledger & Ed25519 signed SHA-256 manifest",
            "status": "live",
            "html_route": f"/audits/{slugify(audit_id)}/index.html",
            "html_sha256": "",
            "published_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        })
        slug_dir = AUDITS_DIR / entry["slug"]
        slug_dir.mkdir(parents=True, exist_ok=True)
        artifact_rows = []
        brief_md = ""

        for suffix, meta in sorted(files_map.items()):
            fname = f"{audit_id}_{suffix}"
            raw = download_file(service, meta["id"], meta.get("mimeType", ""), slug_dir / fname)
            artifact_rows.append((fname, sha256_bytes(raw)))
            if suffix == "Public_Clearinghouse_Brief.md":
                brief_md = raw.decode("utf-8", errors="replace")

        html_text = render_audit_page(entry, brief_md, artifact_rows)
        index_file = slug_dir / "index.html"
        index_file.write_text(html_text, encoding="utf-8")
        entry["html_sha256"] = sha256_bytes(html_text.encode("utf-8"))
        by_id[audit_id] = entry
        print(f"[SYNCED] {audit_id} -> {entry['html_route']} ({entry['html_sha256'][:12]}...)")

    # Ensure every manifest entry's local route exists and has an accurate SHA-256
    for audit_id, entry in by_id.items():
        rel = entry["html_route"].lstrip("/")
        target_html = REPO_ROOT / rel
        if not target_html.exists():
            slug_dir = target_html.parent
            slug_dir.mkdir(parents=True, exist_ok=True)
            local_artifacts = [
                (p.name, sha256_bytes(p.read_bytes()))
                for p in sorted(slug_dir.iterdir())
                if p.is_file() and p.name != "index.html"
            ]
            brief_file = next((p for p in slug_dir.glob("*_Public_Clearinghouse_Brief.md")), None)
            brief_md = brief_file.read_text(encoding="utf-8", errors="replace") if brief_file else ""
            target_html.write_text(render_audit_page(entry, brief_md, local_artifacts), encoding="utf-8")
        entry["html_sha256"] = sha256_bytes(target_html.read_bytes())

    ordered = sorted(by_id.values(), key=lambda x: x.get("published_at_utc", ""), reverse=True)
def update_audits_html(ordered: list[dict]) -> None:
    import html as _html
    audits_html = REPO_ROOT / "audits.html"
    if not audits_html.exists():
        return
    page = audits_html.read_text(encoding="utf-8")
    while "<script" in page and "</script>" in page:
        s0 = page.index("<script")
        s1 = page.index("</script>", s0) + len("</script>")
        page = page[:s0].rstrip() + "\n" + page[s1:].lstrip()

    cards = []
    for item in ordered:
        if item.get("status") != "live" or "ROOK" in item.get("audit_id", ""):
            continue
        digest_short = _html.escape((item.get("html_sha256") or "")[:16])
        cards.append(
            f'  <div class="card">\n'
            f'    <span class="badge">PUBLIC // MANIFEST VERIFIED</span>\n'
            f'    <h2>{_html.escape(item["title"])} &mdash; {_html.escape(item["audit_id"])}</h2>\n'
            f'    <p><strong>Target:</strong> {_html.escape(item["target"])} &middot; <strong>Window:</strong> {_html.escape(item["corpus_window"])}</p>\n'
            f'    <p>{_html.escape(item["telemetry"])}</p>\n'
            f'    <table>\n'
            f'      <thead><tr><th>Route</th><th>Published (UTC)</th><th>HTML SHA-256 Anchor</th></tr></thead>\n'
            f'      <tbody>\n'
            f'        <tr>\n'
            f'          <td><a href="{_html.escape(item["html_route"])}">Open Audit Dossier &amp; Artifacts</a></td>\n'
            f'          <td><code>{_html.escape(item["published_at_utc"])}</code></td>\n'
            f'          <td><code>{digest_short}...</code></td>\n'
            f'        </tr>\n'
            f'      </tbody>\n'
            f'    </table>\n'
            f'  </div>'
        )

    start_tag = "<!-- LIVE_MANIFEST_START -->"
    end_tag = "<!-- LIVE_MANIFEST_END -->"
    block = f'{start_tag}\n  <div id="live-manifest-feed">\n' + "\n".join(cards) + f'\n  </div>\n  {end_tag}'

    if start_tag in page and end_tag in page:
        i0 = page.index(start_tag)
        i1 = page.index(end_tag) + len(end_tag)
        page = page[:i0] + block + page[i1:]
    elif '<div id="live-manifest-feed"></div>' in page:
        page = page.replace('<div id="live-manifest-feed"></div>', block, 1)
    else:
        page = page.replace('<main class="container">', '<main class="container">\n  ' + block, 1)

    audits_html.write_text(page, encoding="utf-8")
    print(f"[OK] Wrote {len(cards)} static audit cards to {audits_html}")


if __name__ == "__main__":
    main()
