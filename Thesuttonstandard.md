# The Sutton Standard — Automated Clearinghouse Sync Architecture

## Pipeline Flow
1. **Google Drive (`Forensic_Clearinghouse/05_RECONCILED_LEDGERS`):** Reconciled audit artifacts (`*_Public_Clearinghouse_Brief.md`, `*_SHA256_MANIFEST.json`, `*_SHA256_MANIFEST.json.sig`) land via `clearinghouse_bridge.py` or Workspace MCP.
2. **GitHub Actions (`.github/workflows/sync_drive_audits.yml`):** Polls Drive every 30 minutes (or on manual `workflow_dispatch`) using keyless OIDC Workload Identity Federation (`google-github-actions/auth@v2`).
3. **Sync Engine (`scripts/sync_audit_logs.py`):** Downloads new artifacts, verifies SHA-256 digests, builds `/audits/<slug>/index.html`, and updates `audits_manifest.json`.
4. **GitHub Pages (`deploy.yml` & `verify.yml`):** Pushing updated `audits_manifest.json` and `/audits/<slug>/index.html` triggers link validation, `verify_oracle.py` ledger checks, and live publication to `https://thesuttonstandard.com/audits.html`.

## Required GitHub Repository Secrets
Configure these under **Settings > Secrets and variables > Actions** in `jestionsutton-dot/sutton-standard-public`:
- `GCP_WIF_PROVIDER`: `projects/246423279239/locations/global/workloadIdentityPools/<POOL_ID>/providers/<PROVIDER_ID>`
- `GCP_SA_EMAIL`: Service account email in project `sutton-forensic-clearinghouse`
- `IMPERSONATE_SERVICE_ACCOUNT`: *(Optional)* Target Drive reader service account if chaining impersonation
- `DRIVE_LEDGERS_FOLDER_ID`: *(Optional)* Direct Drive folder ID for `05_RECONCILED_LEDGERS`
- `GH_PAT`: Personal Access Token (`repo` + `workflow` scopes) so commits pushed by `sync_drive_audits.yml` automatically trigger `deploy.yml`
