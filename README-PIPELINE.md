# Audit Publishing Pipeline — thesuttonstandard.com

Prep only. Nothing here pushes to GitHub or contacts anyone; a human reviews
the diff and commits. Python 3 standard library only — no installs.

## Files (repo-relative)

| Path | What it is |
|---|---|
| `audits_manifest.json` | Single source of truth: one entry per audit |
| `tools/build_site.py` | Regenerates registry, cards, `llms.txt`, `feed.xml` |
| `tools/publish_audit.py` | Adds one brief + manifest entry, then rebuilds |
| `llms.txt`, `feed.xml` | Fully generated — do not hand-edit |

## Manifest schema (per audit)

`id`, `title`, `platform`, `date_range`, `turns` (int or null),
`deviation_pct` (number or null), `headline`, `scope_note`,
`brief_url`, `dossier_url`, `ledger_url`, `sha256`, `status`.

Rules: URLs are repo-relative paths (e.g. `audits/grok-219/index.html`) that
must exist in the repo, or `null` when no such file exists. `https://`,
`mailto:` and `#` links are allowed; `tel:`, `data:` and `javascript:` are
rejected (deploy validation fails them). No street address anywhere.

## One-time setup in the repo

Insert the marker pairs once, where the generated content should live:

- `audits.html`: `<!-- BEGIN GENERATED REGISTRY -->` … `<!-- END GENERATED REGISTRY -->`
- `clearinghouse.html`: `<!-- BEGIN GENERATED CARDS -->` … `<!-- END GENERATED CARDS -->`

Copy `audits_manifest.json` to the repo root and `tools/` into the repo.
Generated HTML uses no inline scripts and no external resources, so it is
compatible with the pages' `default-src 'self'` CSP.

## Everyday use

Publish a new brief (fails closed if the id already exists):

```bash
python3 tools/publish_audit.py path/to/brief.md \
  --repo-root . \
  --id AUD-SUTTON-2026-12-20-EXAMPLE \
  --title "Example Audit" --platform "Example AI" \
  --date-range "2026-11 to 2026-12" --turns 100 --deviation 5.00 \
  --headline "5 of 100 turns (5.00%) showed …" \
  --scope-note "Single-user audit; no platform-wide claim."
# add --update to replace an existing entry with the same id
```

This copies the brief to `audits/<id-lower>/<filename>`, computes its
SHA-256 into the manifest, and regenerates the site.

Regenerate only (after hand-editing the manifest):

```bash
python3 tools/build_site.py --repo-root .
```

Generation is idempotent — running it twice produces no diff the second
time. It refuses to link internal paths that do not exist under the repo
root (`--allow-missing` exists for local testing only; never deploy with it).

## Before deploying

1. `git diff` — read every generated change.
2. Confirm every internal `href`/`src` resolves to a file in the repo;
   no `tel:` or `data:` links.
3. Commit and push by hand. The tools never run git.
