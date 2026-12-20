# Audit Publish Checklist — One Audit, Start to Live

**Sutton Audio & Power LLC — Jesse James Sutton, Deming, NM** · jesse@thesuttonstandard.com

Copy this file per audit. Tick boxes top to bottom. Don't skip ahead.
If a box can't be ticked, stop and write why at the bottom.

```text
Intake ID:        AUD-________-___
Published name:   AUD-SUTTON-____-____-__________
Platform/model:   ________________________________
Turn count:       ________
Requester:        ________________________________
Publish consent:  [ ] anonymized-ok   [ ] private-only (STOP: do not publish)   [ ] pending (STOP)
NDA:              [ ] not needed      [ ] signed        [ ] pending (STOP: no files move)
Started:          ____________   Published: ____________   Live URL: ____________________________
```

---

## A. Intake and raw

- [ ] Intake ID assigned (`AUD-YYYYMMDD-###`), row updated in response sheet
- [ ] Scope + price confirmed in writing ($750 discovery credited / $4,950 standard ~600 turns / $1,000/mo re-audit)
- [ ] Export received into `01_RAW_INTAKE/<intake-id>/`, original file untouched
- [ ] Date received, file names/sizes, sender recorded
- [ ] SHA-256 hashes of raw files saved as `hashes.txt` in raw folder
- [ ] Consent + NDA records filed in raw folder

## B. Blind review and passes

- [ ] Scrubbed copy in `02_BLIND_QUEUE/<intake-id>/`, scrub log kept in raw folder only
- [ ] Turns numbered; gaps/mislabeled speakers/missing timestamps flagged, not "fixed"
- [ ] `queue-note.txt` done: turn count, date range, format, known gaps
- [ ] Pass 1 done in `03_PASS1_GEMINI/` (date + model/version noted), every finding cites turn numbers
- [ ] Pass 2 done in `04_PASS2_CLAUDE/` (date + model/version noted), pass 1 disputes addressed, not deleted

## C. Reconciled ledger

- [ ] One ledger in `05_RECONCILED_LEDGERS/<intake-id>/`
- [ ] Every row: turn ref · type · evidence · pass1 · pass2 · final verdict · confidence
- [ ] Verdicts only: `confirmed` / `likely` / `disputed` / `not supported`
- [ ] Brief will state only `confirmed`/`likely` as findings; `disputed` labeled disputed
- [ ] Counts recounted from ledger (not from memory, not from pass outputs)

## D. Claim hygiene (read the brief out loud, slowly)

- [ ] Every factual claim traces to a ledger row / turn number
- [ ] Numbers in brief = numbers in ledger (turns, counts, dates, percentages)
- [ ] No claim about provider's internal systems, intent, or other users — export only
- [ ] No legal conclusions, no certification language ("certified", "guaranteed safe", "compliant")
- [ ] Opinions labeled as opinion; uncertainty stated where evidence is thin
- [ ] Quotes checked word-for-word against export; paraphrases not in quote marks
- [ ] Dates checked: export dates vs. publication date not mixed up
- [ ] Platform/model named correctly; version stated only if known

## E. Privacy scrub

- [ ] Final written publish consent on file and matches intake sheet (`anonymized-ok`)
- [ ] Names, emails, phone numbers removed/changed
- [ ] Exact locations removed (Deming, NM only for Sutton; no street address anywhere)
- [ ] Employer/school/family details removed if they could identify the person
- [ ] No quote that identifies the requester or a third party; when in doubt, paraphrase or cut
- [ ] No passwords, account/ID/financial numbers, medical details beyond what consent covers
- [ ] File metadata checked (no author name/email hiding in document properties)
- [ ] Raw export NOT in dropbox, repo, or PR — public brief only

## F. Brief finishing

- [ ] Scope statement included verbatim (SOP-PUBLISHING.md §7)
- [ ] Title, published name `AUD-SUTTON-YYYY-MMDD-PLATFORM`, publication date on brief
- [ ] Version shown (`v1`, or `_v2`+ with "what changed" note at top — never overwrite published brief)
- [ ] Contact shown: jesse@thesuttonstandard.com · Sutton Audio & Power LLC, Deming, NM
- [ ] Method in plain language: blind queue → pass 1 → pass 2 → reconciled ledger
- [ ] Limitations stated: single-user export, gaps in export, what was not reviewed
- [ ] Spelling/grammar pass done; plain language, short sections

## G. Seal the vault

- [ ] `01_LOCKED_EVIDENCE_VAULT/<intake-id>/` contains: raw hashes, queue note, pass 1, pass 2, ledger, consent, final brief
- [ ] `vault-manifest.txt` lists every file + SHA-256 + date sealed + sealed by
- [ ] Hashes re-checked after copying (copy didn't corrupt anything)
- [ ] Vault sealed before publishing — no edits after this point

## H. Publish (script → PR → Jesse merges)

- [ ] Final brief placed in `02_HTML_AUDIT_DROPBOX/` (no drafts in dropbox)
- [ ] `tools/publish_audit.py` run: brief hashed, copied to `audits/`, `audits_manifest.json` updated, build run
- [ ] Manifest entry checked by eye: name, title, date, platform, turn count, hash, URL/path all correct
- [ ] `tools/build_site.py` output checked: registry, cards, `llms.txt`, `feed.xml` regenerated
- [ ] Generated files NOT hand-edited
- [ ] PR diff checked: only expected files changed; no raw/private files; no street address; no secrets
- [ ] PR title: `Publish AUD-SUTTON-YYYY-MMDD-PLATFORM`; body lists intake ID, turn count, consent basis, vault location
- [ ] **Jesse reviewed and approved. Jesse merged.** (Operator never merges without Jesse's OK)

## I. Verify live

- [ ] GitHub Pages deploy finished successfully
- [ ] thesuttonstandard.com opens; audit card present with correct title/date
- [ ] Brief opens from card; title, date, scope statement, contact correct
- [ ] All links in brief clicked and working (no dead links, no placeholder `#`)
- [ ] `llms.txt` includes new audit
- [ ] `feed.xml` includes new audit, date correct
- [ ] Checked in private/incognito window (not just cached copy)
- [ ] Mobile view spot-checked: readable, no overflow

## J. Close out

- [ ] Intake sheet: `status = published`, published name + live URL recorded
- [ ] Requester emailed: live link, what was anonymized, how to request a correction
- [ ] This checklist filed with ledger in `05_RECONCILED_LEDGERS/<intake-id>/`
- [ ] Access to raw/blind folders reviewed; remove access no longer needed
- [ ] Media (optional, `06_MEDIA_PRODUCTION`): only from published brief, links back to live brief, no new claims

---

## If something goes wrong

- [ ] Script/PR problem → stop, don't hand-edit generated files, fix cause, re-run (SOP §8)
- [ ] Wrong/private content live → tell Jesse now, revert via PR first, notify requester same day
- [ ] Hash mismatch → stop publishing, compare against vault manifest, record findings
- [ ] Consent withdrawn → before merge: close PR. After merge: Jesse + requester decide in writing

```text
Problems / notes / stopped-at step:
________________________________________________________________
________________________________________________________________
________________________________________________________________
Signed off (Jesse): ______________________   Date: ____________
```
