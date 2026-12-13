# Workflow fix — apply manually (GitHub App lacks workflows permission)

Prepared 2026-12-13. **Draft only — do not merge until Jesse approves.**
The Muse GitHub App returned 403 on `.github/workflows/*` edits
("refusing to allow a GitHub App to create or update workflow ... without
`workflows` permission"), so this PR carries the exact replacement contents
for Jesse to paste in the GitHub web UI, or for a future session with
workflow permission.

## Why
- `verify.yml` ("Continuous Zero-Trust Ledger Audit") hard-fails because
  `vault_registry.db` is absent. That DB was deliberately deleted in PR #1
  security cleanup. Do NOT restore it. Replacement below checks required
  public files, asserts the DB stays unpublished, parses
  `audits_manifest.json`, and prints SHA-256 hashes identifying those
  specific files only.
- `sync_drive_audits.yml` runs every 30 minutes but needs GCP Workload
  Identity Federation secrets configured. Replacement pauses the schedule
  (manual dispatch kept) until WIF is configured and a manual run succeeds.

## Replace `.github/workflows/verify.yml` with
```yaml
name: Published Files Check

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  published-files:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Repository
        uses: actions/checkout@v7

      - name: Check required public files and manifest
        run: |
          python3 - << 'PY'
          import hashlib, json, os, sys
          required = [
              "index.html", "about.html", "services.html", "audits.html",
              "clearinghouse.html", "contact.html", "node-001.html",
              "sanctuary.html", "CNAME", "audits_manifest.json",
          ]
          missing = [f for f in required if not os.path.isfile(f)]
          if missing:
              sys.exit(f"Missing required public files: {missing}")
          # vault_registry.db was deliberately removed in PR #1 (security
          # cleanup). It must not return to the public repo.
          if os.path.exists("vault_registry.db"):
              sys.exit("vault_registry.db must not be published")
          with open("audits_manifest.json", encoding="utf-8") as fh:
              json.load(fh)
          for f in required:
              digest = hashlib.sha256(open(f, "rb").read()).hexdigest()
              print(f"{digest}  {f}")
          print("Required public files present; manifest parses as JSON.")
          print("Hashes above identify these specific files only.")
          PY
```

## Replace `.github/workflows/sync_drive_audits.yml` with
```yaml
name: Sync Reconciled Drive Audits to Clearinghouse

# Schedule paused 2026-12-13: this workflow needs Google Cloud Workload
# Identity Federation secrets configured before it can succeed. Running it
# every 30 minutes without that configuration only produced failures.
# Re-enable the schedule only after WIF is genuinely configured and a
# manual run has succeeded. Manual dispatch remains available.

on:
  workflow_dispatch:

permissions:
  contents: write
  id-token: write

jobs:
  sync-clearinghouse-drive:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Clearinghouse Repository
        uses: actions/checkout@v7
        with:
          token: ${{ secrets.GH_PAT || secrets.GITHUB_TOKEN }}

      - name: Set Up Python 3.11
        uses: actions/setup-python@v7
        with:
          python-version: "3.11"

      - name: Install Google Drive Client Dependencies
        run: |
          python -m pip install --upgrade pip
          pip install google-auth google-api-python-client

      - name: Authenticate to Google Cloud via Workload Identity Federation
        id: auth
        uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: ${{ secrets.GCP_WIF_PROVIDER }}
          service_account: ${{ secrets.GCP_SA_EMAIL }}

      - name: Sync Reconciled Audits from Google Drive
        env:
          IMPERSONATE_SERVICE_ACCOUNT: ${{ secrets.IMPERSONATE_SERVICE_ACCOUNT }}
          DRIVE_LEDGERS_FOLDER_ID: ${{ secrets.DRIVE_LEDGERS_FOLDER_ID }}
        run: python scripts/sync_audit_logs.py

      - name: Commit & Push Updated Manifest and Audit Routes
        run: |
          git config user.name "sutton-clearinghouse-bot"
          git config user.email "actions@thesuttonstandard.com"
          git add audits_manifest.json audits/
          if git diff --cached --quiet; then
            echo "No new reconciled audits detected on Google Drive."
          else
            git commit -m "chore(clearinghouse): sync reconciled audit manifests from Drive"
            git push
          fi
```

After applying both in the UI, close this PR without merging (or merge the
doc as a record, Jesse's call) and confirm the next push shows
"Published Files Check" green.
