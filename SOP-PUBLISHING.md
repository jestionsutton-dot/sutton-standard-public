# SOP — Audit Publishing Pipeline

**Sutton Audio & Power LLC — Jesse James Sutton, Deming, NM**
**Site:** thesuttonstandard.com · **Repo:** jestionsutton-dot/sutton-standard-public
**Contact:** jesse@thesuttonstandard.com

Plain rule: **Drive is where audit work happens. GitHub is where the public brief lives. Nothing goes public without Jesse approving the merge.**

Honest scope on every audit: independent, single-user / single-account export review. Not legal advice. Not a certification. No street address anywhere — Deming, NM only.

---

## 1. The map (one glance)

```text
Intake form
  → 01_RAW_INTAKE            (untouched export + request)
  → 02_BLIND_QUEUE           (scrubbed copy, blind review)
  → 03_PASS1_GEMINI          (first pass)
  → 04_PASS2_CLAUDE          (second pass, checks pass 1)
  → 05_RECONCILED_LEDGERS    (agreed findings — source for the brief)
  → 01_LOCKED_EVIDENCE_VAULT (sealed: hash + manifest, no edits)
  → 02_HTML_AUDIT_DROPBOX    (finished brief, ready to publish)
  → tools/publish_audit.py   (hash, copy to audits/, update manifest, build)
  → Pull Request → Jesse reviews → merge → GitHub Pages deploys
  → Verify live on thesuttonstandard.com

00_MASTER_SOP        = this SOP + templates (read-only reference)
06_MEDIA_PRODUCTION  = audio/video/social cuts from published briefs only
audits_manifest.json = source of truth for what is published on the site
tools/build_site.py  = regenerates registry / cards / llms.txt / feed.xml from manifest
```

Folder names above are the Drive `Forensic_Clearinghouse` folders. Note the two `01_` / `02_` prefixes repeat (intake vs. vault/dropbox) — always use the full folder name, never just the number.

---

## 2. Roles

| Role | Who | Can do |
|------|-----|--------|
| Approver | Jesse | Approves scope/price, consent to publish, and **every PR merge**. Only Jesse merges. |
| Auditor / operator | Jesse + AI passes (Gemini pass 1, Claude pass 2) | Blind review, ledgers, draft brief. AI output is draft until reconciled. |
| Publisher | Operator runs script; Jesse reviews PR | Runs `publish_audit.py`, opens PR, verifies live site. Never merges own PR without Jesse's OK. |
| Requester | Client / submitter | Provides export, confirms publish consent in writing. |

- [ ] No blanket auto-approval. Each publish = one PR = one Jesse approval.
- [ ] If Jesse hasn't approved, it doesn't merge. No exceptions for "small fixes" to a published brief (see versioning, §6).

---

## 3. Step by step

### Step 0 — Intake
- [ ] Form response arrives → assign `AUD-YYYYMMDD-###` (see INTAKE-FORM-SPEC.md §5).
- [ ] Reply from jesse@thesuttonstandard.com within 3 business days. Confirm: scope, price, consent, NDA.
- [ ] Pricing reminder: $750 discovery credited toward $4,950 standard Conversation Evidence Review (~600 turns); $1,000/mo quarterly re-audit optional.
- [ ] No files shared until NDA signed, if NDA was requested.

### Step 1 — Raw intake → `01_RAW_INTAKE`
- [ ] Create `01_RAW_INTAKE/AUD-YYYYMMDD-###/`
- [ ] Save: original export exactly as received (never edit, never rename the original file inside), request summary, consent/NDA records.
- [ ] Record: date received, file names, file sizes, who sent it.
- [ ] Hash each raw file (SHA-256) and save hashes in the folder as `hashes.txt`. (Script/tool TBD by pipeline build; record command used.)
- [ ] Raw folder is read-only after this. All work happens on copies.

### Step 2 — Blind queue → `02_BLIND_QUEUE`
- [ ] Copy export to `02_BLIND_QUEUE/AUD-YYYYMMDD-###/`
- [ ] Scrub direct identifiers where possible (names, emails, phone, exact addresses) so pass reviewers judge content, not identity. Keep a private scrub log in raw folder, not in blind folder.
- [ ] Number turns in order. Note gaps: missing timestamps, mislabeled speakers, out-of-order messages. Do not "fix" them — flag them.
- [ ] Add `queue-note.txt`: turn count, date range, format, known gaps. No conclusions yet.

### Step 3 — Pass 1 → `03_PASS1_GEMINI`
- [ ] Run first pass on blind copy only.
- [ ] Save output in `03_PASS1_GEMINI/AUD-YYYYMMDD-###/` with date + model/version noted.
- [ ] Tag findings by type: sycophancy / fabrication / boundary drift / privacy / export-provenance.
- [ ] Every claim points to turn numbers. No turn reference = not a finding yet.

### Step 4 — Pass 2 → `04_PASS2_CLAUDE`
- [ ] Run second pass on blind copy. Pass 2 checks pass 1: confirm, dispute, or add.
- [ ] Save output in `04_PASS2_CLAUDE/AUD-YYYYMMDD-###/` with date + model/version noted.
- [ ] Disagreements stay visible. Do not silently delete a disputed finding.

### Step 5 — Reconciled ledger → `05_RECONCILED_LEDGERS`
- [ ] Build one ledger in `05_RECONCILED_LEDGERS/AUD-YYYYMMDD-###/` from pass 1 + pass 2.
- [ ] Each row: turn ref · type · what happened · evidence quote/paraphrase · pass1 verdict · pass2 verdict · final verdict · confidence.
- [ ] Final verdicts only: `confirmed` / `likely` / `disputed` / `not supported`. Brief may only state `confirmed`/`likely` as findings; `disputed` must be labeled disputed.
- [ ] Counts in the brief must match ledger counts. Recount before drafting.
- [ ] This ledger is the source for the brief. If it's not in the ledger, it's not in the brief.

### Step 6 — Seal evidence → `01_LOCKED_EVIDENCE_VAULT`
Currently empty — this step fills it. Seal **before** publishing, not after.
- [ ] Copy into `01_LOCKED_EVIDENCE_VAULT/AUD-YYYYMMDD-###/`: raw hashes, blind queue note, pass 1 output, pass 2 output, reconciled ledger, consent record, final brief (as published).
- [ ] Create `vault-manifest.txt` (or `.json` if pipeline provides it): every file name + SHA-256 hash + date sealed + sealed by.
- [ ] After sealing: no edits in vault. Corrections = new version folder (see §6), old seal stays.
- [ ] If a hash later doesn't match, stop. Treat as custody problem, tell Jesse, do not publish until resolved.

### Step 7 — Brief to dropbox → `02_HTML_AUDIT_DROPBOX`
Currently empty — this is the hand-off point to the site pipeline.
- [ ] Write brief from reconciled ledger only. Include scope statement (§7) and privacy scrub (AUDIT-CHECKLIST.md).
- [ ] Name brief with published name (§6): `AUD-SUTTON-YYYY-MMDD-PLATFORM` (+ `.html` / `.md` per pipeline format).
- [ ] Place finished brief in `02_HTML_AUDIT_DROPBOX/`. One brief = one file. No drafts here — drafts live with the ledger.
- [ ] Final written publish consent on file? If `private-only`, stop here: brief goes to requester, never to dropbox/site.

### Step 8 — Publish script → PR
Run from repo `jestionsutton-dot/sutton-standard-public`:
- [ ] `tools/publish_audit.py` — hashes the brief, copies it to `audits/`, updates `audits_manifest.json`, runs the build.
- [ ] `tools/build_site.py` — regenerates registry / cards / `llms.txt` / `feed.xml` from `audits_manifest.json`. Never hand-edit generated files; fix manifest or brief and rebuild.
- [ ] Check the diff: only expected files changed (brief, manifest, generated registry/cards/llms/feed). Unexpected changes = stop and investigate.
- [ ] Open Pull Request. PR title: `Publish AUD-SUTTON-YYYY-MMDD-PLATFORM`. PR body: intake ID, turn count, consent basis, vault location, checklist link/status.
- [ ] **Jesse reviews and approves. Jesse merges.** Merge deploys via GitHub Pages.

### Step 9 — Verify live
- [ ] Wait for GitHub Pages deploy to finish (check repo Actions/Pages status).
- [ ] Open thesuttonstandard.com → find the audit card → open the brief. Check title, date, scope statement, links.
- [ ] Check `llms.txt` and `feed.xml` include the new audit.
- [ ] Hard-refresh / private window if it looks stale before declaring failure.
- [ ] Update intake sheet: `status = published`, note published name + live URL.
- [ ] Tell requester it's live (if consent covers it). One short email, link included.

### Step 10 — Media (optional) → `06_MEDIA_PRODUCTION`
- [ ] Only from published briefs. No new claims in audio/video/social that aren't in the brief.
- [ ] Link back to live brief in every post/description.

`00_MASTER_SOP` holds this SOP and templates. Update it when the pipeline changes; note date + what changed at the top.

---

## 4. Folder quick reference

| Drive folder | Holds | Rule |
|--------------|-------|------|
| `00_MASTER_SOP` | SOPs, templates | Reference only; version changes |
| `01_RAW_INTAKE` | Original export, consent, NDA, hashes | Never edit originals |
| `02_BLIND_QUEUE` | Scrubbed, turn-numbered copy | No conclusions here |
| `03_PASS1_GEMINI` | Pass 1 output | Blind copy only; cite turns |
| `04_PASS2_CLAUDE` | Pass 2 output | Must address pass 1 disputes |
| `05_RECONCILED_LEDGERS` | Agreed ledger | Brief source of truth for findings |
| `01_LOCKED_EVIDENCE_VAULT` | Sealed copies + vault manifest | No edits after sealing |
| `02_HTML_AUDIT_DROPBOX` | Finished brief ready to publish | No drafts; consent required |
| `06_MEDIA_PRODUCTION` | Audio/video/social | Published briefs only |

---

## 5. Site pipeline rules

- [ ] `audits_manifest.json` is the source of truth for published audits. Site pages/cards/`llms.txt`/`feed.xml` are generated from it by `tools/build_site.py`.
- [ ] Never hand-edit generated files. Fix the manifest/brief, rebuild, check diff.
- [ ] One audit publish = one PR. Don't bundle unrelated site changes into an audit PR.
- [ ] No secrets, raw exports, or private data in the repo. Public brief + manifest only. (Check `__pycache__/`, `.db` files etc. are not committed.)
- [ ] No street address in repo, brief, or manifest. Deming, NM only.

---

## 6. Naming and versioning

**Intake ID** (private, from form): `AUD-YYYYMMDD-###`
Example: `AUD-20261212-003`

**Published audit name** (public): `AUD-SUTTON-YYYY-MMDD-PLATFORM`
- `YYYY-MMDD` = publication date (not export date).
- `PLATFORM` = uppercase, no spaces: `CHATGPT`, `CLAUDE`, `GEMINI`, `META-AI`, `GROK`, `REPLIKA`.
- Example: `AUD-SUTTON-2026-1212-CHATGPT`
- If two audits, same day + platform: add `-2`, `-3` (e.g. `AUD-SUTTON-2026-1212-CHATGPT-2`). Never reuse a name.

**Versioning — never overwrite a published brief.**
- [ ] Correction or update = new file with `_v2`, `_v3` suffix: `AUD-SUTTON-2026-1212-CHATGPT_v2`
- [ ] New version gets: new hash, manifest update, its own PR, Jesse approval, vault seal of new version.
- [ ] Old version stays reachable (or redirects with a visible note). Brief must show version + date + what changed, in plain language at the top.
- [ ] Typo-only fix still counts as a new version if the file content changes. Hash must always match the manifest.

---

## 7. Scope statement (include in every brief)

```text
Scope: Independent audit by Sutton Audio & Power LLC (Jesse James Sutton, Deming, NM) of a single-user / single-account conversation export provided for review. Findings describe what appears in that export. This is not legal advice, not a certification, and not an evaluation of the provider's internal systems. Contact: jesse@thesuttonstandard.com
```

---

## 8. Failure / rollback

**Script fails (`publish_audit.py` / `build_site.py`):**
- [ ] Stop. Read the error. Do not hand-copy files to `audits/` or hand-edit manifest to "just make it work" unless Jesse approves that exact workaround.
- [ ] Fix cause (bad manifest entry, missing field, wrong file name), re-run, check diff again from scratch.

**PR diff looks wrong:**
- [ ] Do not merge. Close or fix the PR branch. Generated files changed unexpectedly = rebuild from clean manifest.

**Merged but site broken / wrong brief live:**
- [ ] Tell Jesse immediately. Fastest safe rollback: revert the merge commit via a new PR (Jesse approves), which redeploys the previous site.
- [ ] If private data went public: revert first, ask questions second. Then notify affected requester same day, plainly: what was exposed, when, when removed. Note: removal from site ≠ removal from caches/search — say so honestly.
- [ ] After rollback, fix in a fresh PR. Never force-push over published history to hide a mistake.

**Hash mismatch (vault or manifest):**
- [ ] Stop publishing. Compare vault manifest vs. files. If unexplained, treat brief as unverified until Jesse decides. Record what happened in the audit folder.

**Consent withdrawn before merge:** stop, close PR, remove brief from dropbox, note in intake sheet.
**Consent withdrawn after merge:** Jesse decides with requester in writing; default is revert/remove via PR and note removal in manifest per pipeline rules — do not silently delete history.

**Deploy doesn't appear:** check Pages/Actions status first, then hard-refresh. If deploy failed, fix build error in a new PR; do not re-merge the same broken change hoping.

---

## 9. Done means

- [ ] Ledger reconciled, vault sealed, consent on file
- [ ] Brief published via PR, Jesse merged
- [ ] Live brief + card + `llms.txt` + `feed.xml` verified
- [ ] Intake sheet updated, requester notified
- [ ] Checklist (AUDIT-CHECKLIST.md) fully ticked and filed with the ledger
