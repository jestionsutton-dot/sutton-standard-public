# Workflow hardening — manual apply required

The Muse GitHub App integration returned `403 Resource not accessible by
integration` when writing `.github/workflows/*.yml` on 2026-12-27 (both
`push_files` tree creation and single-file update). The app lacks the
`workflows` permission. Everything else in this PR was pushed normally.

To finish: grant the GitHub App **Workflows: Read and write** for this
repository, then re-run the workflow changes; or replace the three workflow
files with the exact contents below in the GitHub web editor on this branch
(`fix/security-hardening-2026-12-27`), then delete this file before merge.

What changes:
- `deploy.yml`: Pages artifact scoped to an allowlist staged into `_site/`
  (root HTML, CNAME, .nojekyll, robots/sitemap/llms/feed, audits_manifest,
  assets/, audits/, notes/, docs/index + docs/manuscript/index,
  .well-known/security.txt). Repo code, env examples, internal docs and
  tooling are no longer published to the live domain. Staging fails closed
  if a forbidden file (.py/.env/.db/.sql/.ts/.pem/.key, vault_registry.db,
  docker-compose, package/requirements files) enters the artifact.
- All actions SHA-pinned to the commits their current major tags pointed to
  on 2026-12-27 (verified via GitHub tag refs): checkout v7
  3d3c42e5aac5ba805825da76410c181273ba90b1, setup-python v7
  6d4fd22b20465ccc0f7354476588e8df7c9ca0e0, configure-pages v5
  983d7736d9b0ae728b81ab479565c72886d7745b, upload-pages-artifact v3
  56afc609e74202658d3ffba0e8f6dda462b719fa, deploy-pages v4
  d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e, google-github-actions/auth v2
  c200f3691d83b41bf9bbd8638997a462592937ed.
- `persist-credentials: false` on read-only checkouts (deploy, verify).
  Sync checkout keeps its token: it pushes the manifest.

Not changed: sync workflow still uses `secrets.GH_PAT` and unpinned pip
installs. Scope/replace that token and pin pip versions as a separate,
Jesse-approved step.

## `.github/workflows/deploy.yml` (full replacement)

```yaml
name: Deploy Clearinghouse to GitHub Pages

on:
  push:
    branches: [ main ]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  validate-and-deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Repository
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false

      - name: Set Up Python for Link & Asset Validation
        uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7
        with:
          python-version: "3.11"

      - name: Verify Internal Links & Required Public Artifacts
        run: |
          python3 - << 'PYEOF'
          import os, re, glob
          required = [
              "index.html", "about.html", "services.html", "audits.html",
              "clearinghouse.html", "contact.html", "assets/css/style.css", "CNAME"
          ]
          missing = [f for f in required if not os.path.isfile(f)]
          if missing:
              raise SystemExit(f"Missing required site files: {missing}")
          errors = []
          for html_file in glob.glob("*.html") + glob.glob("docs/*.html"):
              text = open(html_file, encoding="utf-8").read()
              for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
                  if ref.startswith(("http://", "https://", "mailto:", "#")):
                      continue
                  clean = ref.split("#")[0].split("?")[0].lstrip("/")
                  if clean and not os.path.exists(clean):
                      errors.append(f"{html_file} -> broken local ref: {ref}")
          if errors:
              raise SystemExit("Broken local links detected:\n" + "\n".join(errors))
          print("All required files and local links verified.")
          PYEOF

      - name: Stage Site Files Only
        run: |
          python3 - << 'PYEOF'
          import glob, os, shutil
          # Allowlist only: anything not listed here is NOT published to Pages,
          # even if it is committed to main. Repo code, env examples, internal
          # docs, and tooling stay in git, off the live domain.
          root_files = [
              "CNAME", ".nojekyll", "robots.txt", "sitemap.xml", "llms.txt",
              "feed.xml", "audits_manifest.json",
          ]
          root_globs = ["*.html"]
          tree_dirs = ["assets", "audits", "notes"]
          tree_files = ["docs/index.html", "docs/manuscript/index.html",
                        ".well-known/security.txt"]
          forbidden_suffixes = (".py", ".env", ".db", ".sqlite", ".sql",
                                ".ts", ".pem", ".key")
          forbidden_names = {"vault_registry.db", ".env", "docker-compose.yml",
                             "package.json", "package-lock.json",
                             "requirements.txt", "schema.sql"}
          staged = []
          def stage(path):
              if not os.path.isfile(path):
                  raise SystemExit(f"Allowlisted site file missing: {path}")
              dest = os.path.join("_site", path)
              os.makedirs(os.path.dirname(dest) or "_site", exist_ok=True)
              shutil.copy2(path, dest)
              staged.append(path)
          if os.path.exists("_site"):
              shutil.rmtree("_site")
          os.makedirs("_site")
          for f in root_files + tree_files:
              stage(f)
          for pattern in root_globs:
              for f in sorted(glob.glob(pattern)):
                  stage(f)
          for d in tree_dirs:
              for dirpath, _dirnames, filenames in os.walk(d):
                  for name in sorted(filenames):
                      stage(os.path.join(dirpath, name))
          bad = [p for p in staged
                 if os.path.basename(p) in forbidden_names
                 or p.lower().endswith(forbidden_suffixes)]
          if bad:
              raise SystemExit(f"Forbidden files in Pages artifact: {bad}")
          print(f"Staged {len(staged)} site files into _site/")
          PYEOF

      - name: Setup Pages
        uses: actions/configure-pages@983d7736d9b0ae728b81ab479565c72886d7745b # v5

      - name: Upload Artifact
        uses: actions/upload-pages-artifact@56afc609e74202658d3ffba0e8f6dda462b719fa # v3
        with:
          path: "_site"

      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e # v4
```

## `.github/workflows/verify.yml` (full replacement)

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
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          persist-credentials: false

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
          if os.path.exists("vault_registry.db"):
              sys.exit("vault_registry.db must not be published")
          with open("audits_manifest.json", encoding="utf-8") as fh:
              json.load(fh)
          for f in required:
              digest = hashlib.sha256(open(f, "rb").read()).hexdigest()
              print(f"{digest}  {f}")
          print("Required public files present; manifest parses as JSON.")
          PY
```

## `.github/workflows/sync_drive_audits.yml` (full replacement)

```yaml
name: Sync Reconciled Drive Audits to Clearinghouse

on:
#  schedule:
#    - cron: "*/30 * * * *"
  workflow_dispatch:

permissions:
  contents: write
  id-token: write

jobs:
  sync-clearinghouse-drive:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Clearinghouse Repository
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          token: ${{ secrets.GH_PAT }}

      - name: Set Up Python 3.11
        uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7
        with:
          python-version: "3.11"

      - name: Install Google Drive Client Dependencies
        run: |
          python -m pip install --upgrade pip
          pip install google-auth google-api-python-client

      - name: Authenticate to Google Cloud via Workload Identity Federation
        id: auth
        uses: google-github-actions/auth@c200f3691d83b41bf9bbd8638997a462592937ed # v2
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
