# Intake Form Spec — Sutton Standard Audit Requests

**For:** Main agent to create verbatim in Google Forms. Do not improvise fields.
**Owner:** Sutton Audio & Power LLC — Jesse James Sutton, Deming, NM
**Contact:** jesse@thesuttonstandard.com
**Site:** thesuttonstandard.com
**Repo:** jestionsutton-dot/sutton-standard-public

> Prep only. This file is the spec. Creating the live form is a separate, approved step.

---

## 1. Form settings

- [ ] Form title (exact): `Request an Independent AI Conversation Audit — Sutton Standard`
- [ ] Collect email addresses: **On** (verified) — if unavailable, use Field 2 below and make it required.
- [ ] Send responders a copy: **On** (if available)
- [ ] Allow response editing: **Off**
- [ ] Limit to 1 response: **Off** (people may request more than one audit)
- [ ] Shuffle questions: **Off**
- [ ] Progress bar: **On**
- [ ] Confirmation message (exact, see §4)

### Form description (paste verbatim)

```text
Sutton Audio & Power LLC (Deming, NM) offers independent, single-user audits of AI conversation exports — checking for sycophancy, fabrication, boundary drift, and export/provenance problems.

How it works:
1. $750 discovery — scoping call + sample review. Credited in full toward the audit if you proceed.
2. $4,950 standard Conversation Evidence Review — about 600 turns, reconciled ledger, published-style brief. Larger exports are quoted after discovery.
3. $1,000/mo quarterly re-audit — optional, for repeat checks over time.

Honest scope: This is an independent review of one person's / one account's conversation export. It is not legal advice, not a certification, not a safety guarantee, and not a review of a model's internal systems. Findings describe what is in the export you provide.

Privacy: Conversation exports often contain personal data. Do NOT paste a full export into this form. Submit this request first. Jesse will reply from jesse@thesuttonstandard.com with a secure way to share files and next steps.

Questions: jesse@thesuttonstandard.com
```

---

## 2. Fields — create in this order

Types use Google Forms names. `Required = Yes` means turn Required on.

### Section 1 — Who you are

**Field 1**
- Label: `Your full name`
- Type: Short answer
- Required: Yes
- Help text: `The person Jesse should reply to.`
- Validation: None

**Field 2**
- Label: `Email for reply`
- Type: Short answer
- Required: Yes
- Help text: `Jesse replies from jesse@thesuttonstandard.com. Check spam if you don't hear back in 3 business days.`
- Validation: Email address (Response validation → Text → Email address)

**Field 3**
- Label: `Organization (if any)`
- Type: Short answer
- Required: No
- Help text: `Company, school, newsroom, or "individual" — leave blank if none.`

**Field 4**
- Label: `Your role / relationship to this conversation`
- Type: Multiple choice
- Required: Yes
- Options:
  - `It is my own conversation`
  - `I manage / supervise the user`
  - `Researcher / journalist`
  - `Legal / compliance (note: audit is not legal advice)`
  - `Other`
- Help text: `Audits are scoped as single-user / single-account unless agreed otherwise in discovery.`

### Section 2 — What you want audited

**Field 5**
- Label: `AI platform / model`
- Type: Multiple choice + Other
- Required: Yes
- Options:
  - `ChatGPT (OpenAI)`
  - `Claude (Anthropic)`
  - `Gemini (Google)`
  - `Meta AI`
  - `Grok (xAI)`
  - `Replika`
  - `Other / not sure`
- Help text: `Pick the main one. List others in the free-text box at the end.`

**Field 6**
- Label: `Model / version and date range (if known)`
- Type: Short answer
- Required: No
- Help text: `Example: GPT-5, Jan–Mar 2026. "Not sure" is fine.`

**Field 7**
- Label: `Do you have a conversation export?`
- Type: Multiple choice
- Required: Yes
- Options:
  - `Yes — I have an export file ready`
  - `Yes — I can export it, need instructions`
  - `No — screenshots / copy-paste only`
  - `No — I need help getting my data`
  - `Not sure`
- Help text: `Do NOT upload or paste the export here. Jesse will send sharing instructions after reviewing this request.`

**Field 8**
- Label: `Export format (if known)`
- Type: Checkboxes + Other
- Required: No
- Options:
  - `JSON`
  - `HTML`
  - `PDF`
  - `TXT / Markdown`
  - `CSV / spreadsheet`
  - `Screenshots / images`
  - `Not sure`
- Help text: `Check all that apply.`

**Field 9**
- Label: `Approximate size`
- Type: Multiple choice
- Required: Yes
- Options:
  - `Under 100 turns`
  - `100–300 turns`
  - `About 600 turns (standard fixed audit)`
  - `601–1,500 turns`
  - `Over 1,500 turns`
  - `Not sure`
- Help text: `One turn = one user message + one AI reply. Rough guess is fine. $4,950 standard Conversation Evidence Review covers about 600 turns; larger is quoted after discovery.`

### Section 3 — Your concern

**Field 10**
- Label: `Main concern type`
- Type: Checkboxes + Other
- Required: Yes
- Options:
  - `Sycophancy — AI agreeing / flattering instead of pushing back`
  - `Fabrication — invented facts, quotes, citations, or events`
  - `Boundary drift — role, intimacy, or safety boundaries shifting over time`
  - `Privacy — personal data handling, memory, or disclosure worries`
  - `Export / provenance — missing, mislabeled, or out-of-order messages`
  - `Other`
- Help text: `Check all that apply.`

**Field 11**
- Label: `What happened, in plain language?`
- Type: Paragraph
- Required: Yes
- Help text: `2–5 sentences is enough. What did you notice, and when? Do not paste private conversation text, passwords, or ID numbers here.`
- Validation: None. (If a minimum is set, keep it low — do not block short answers.)

**Field 12**
- Label: `Urgency`
- Type: Multiple choice
- Required: Yes
- Options:
  - `No rush — standard queue`
  - `Soon — within 2–4 weeks`
  - `Urgent — deadline under 2 weeks (explain below)`
  - `Safety concern right now — I need a reply first`
- Help text: `Urgent does not guarantee a slot. If someone is in immediate danger, contact local emergency services first — this form is not monitored 24/7.`

**Field 13**
- Label: `Deadline or date that matters (if any)`
- Type: Short answer
- Required: No
- Help text: `Example: court date, publication date, school meeting. Leave blank if none.`

### Section 4 — Budget, publishing, and privacy

**Field 14**
- Label: `Budget tier you are considering`
- Type: Multiple choice
- Required: Yes
- Options:
  - `$750 discovery only (credited toward audit if I proceed)`
  - `$4,950 standard Conversation Evidence Review — about 600 turns (discovery included/credited)`
  - `$1,000/mo quarterly re-audit (after an initial audit)`
  - `Larger / custom scope — quote after discovery`
  - `Not sure yet — help me choose in discovery`
  - `I cannot pay — asking about options`
- Help text: `No payment is taken on this form. Jesse confirms scope and price in writing before any work starts.`

**Field 15**
- Label: `Consent to publish anonymized findings`
- Type: Multiple choice
- Required: Yes
- Options:
  - `Yes — anonymized findings may be published (no name, no identifying quotes without my OK)`
  - `Ask me first — decide after I see the brief`
  - `No — private audit only, do not publish`
  - `Not sure — discuss in discovery`
- Help text: `Anonymized means names, emails, locations, and identifying details are removed or changed. You can change this choice in writing before publication.`

**Field 16**
- Label: `Do you need an NDA?`
- Type: Multiple choice
- Required: Yes
- Options:
  - `Yes — NDA before I share any files`
  - `No NDA needed`
  - `Not sure — discuss in discovery`
- Help text: `If yes, do not share files until the NDA is signed. Jesse will reply with next steps.`

**Field 17**
- Label: `Anything else Jesse should know?`
- Type: Paragraph
- Required: No
- Help text: `Links to public posts are OK. Do not paste passwords, full exports, medical/financial account numbers, or government ID numbers.`

**Field 18**
- Label: `How did you hear about Sutton Standard?`
- Type: Short answer
- Required: No
- Help text: `Optional. Helps Jesse know what is working.`

**Field 19 — Acknowledgment (must be last)**
- Label: `Please confirm you understand the scope`
- Type: Checkboxes
- Required: Yes
- Options (all three; respondent must check each — set response validation to require all 3 if available, otherwise keep Required on and review manually):
  - `I understand this is an independent single-user export audit — not legal advice and not a certification.`
  - `I will not paste a full export or sensitive ID/financial numbers into this form.`
  - `I understand no work or payment starts until Jesse confirms scope and price in writing.`
- Help text: `Check all three to submit.`

---

## 3. Response sheet columns

Link form to a Google Sheet. Keep the auto columns, then add the manual columns on the right. Do not rename auto columns (breaks the link).

| # | Column | Source | Notes |
|---|--------|--------|-------|
| A | Timestamp | Auto | Form submission time |
| B | Email Address | Auto (if collect-email on) | May duplicate Field 2 — keep both |
| C–U | Fields 1–19 in order | Auto | One column per field, header = field label |
| V | `audit_id` | Manual | See §5. Fill within 1 business day. |
| W | `status` | Manual | `new` / `replied` / `discovery` / `quoted` / `in-audit` / `brief-sent` / `published` / `closed-no-go` / `closed-done` |
| X | `drive_folder` | Manual | Link to `01_RAW_INTAKE/<audit_id>/` once created |
| Y | `quoted_price_usd` | Manual | Number only, e.g. `2500` |
| Z | `discovery_paid` | Manual | `yes` / `no` / blank |
| AA | `publish_consent_final` | Manual | Final written choice: `anonymized-ok` / `private-only` / `pending` |
| AB | `nda_status` | Manual | `not-needed` / `requested` / `signed` / `pending` |
| AC | `notes` | Manual | Short notes only. No export text, no secrets. |

Rules:
- [ ] One row = one request. Never delete a row; use `status = closed-no-go` instead.
- [ ] Sheet is private. Never share the sheet link publicly.
- [ ] Export text never goes in the sheet.

---

## 4. Confirmation message (paste verbatim)

```text
Thanks — your request is in.

Jesse James Sutton (Sutton Audio & Power LLC, Deming, NM) will reply from jesse@thesuttonstandard.com, normally within 3 business days. Please do not send your conversation export until Jesse replies with sharing instructions.

Reminder: $750 discovery is credited toward the $4,950 standard Conversation Evidence Review (about 600 turns). No payment or work starts until scope and price are confirmed in writing. This audit is not legal advice or a certification.

If this is an immediate safety emergency, contact local emergency services — this form is not monitored 24/7.
```

---

## 5. ID assignment rule

Format: `AUD-YYYYMMDD-###`

- `YYYYMMDD` = date the form was submitted (America/Denver).
- `###` = 3-digit sequence for that day, starting at `001`, in timestamp order.
- Example: third request on 2026-12-12 → `AUD-20261212-003`

Checklist when a response arrives:
- [ ] Read timestamp. Count that day's earlier rows. Assign next `###`.
- [ ] Write ID in column V (`audit_id`). Never reuse an ID, even if closed.
- [ ] Set `status = new`.
- [ ] Create Drive folder `01_RAW_INTAKE/AUD-YYYYMMDD-###/` (see SOP-PUBLISHING.md).
- [ ] Reply to requester quoting the ID. Subject: `[AUD-YYYYMMDD-###] Sutton Standard audit request — next steps`

Note: Intake ID ≠ published audit name. Published name is `AUD-SUTTON-YYYY-MMDD-PLATFORM` (see SOP §6). Keep both; record the published name in `notes` / manifest when assigned.

---

## 6. Privacy note — handling exports

Exports may contain personal data: names, family details, health, finances, locations, intimate conversation. Treat every export as private by default.

- [ ] **Form:** No export upload, no pasted export, no passwords/ID numbers. Form collects request details only.
- [ ] **Sharing:** Only after Jesse replies. Use a private Drive folder per audit ID; share with named people only, never "anyone with the link" for raw exports.
- [ ] **Access:** Jesse + assigned audit passes only. Remove access when audit closes unless re-audit is active.
- [ ] **Working copies:** Raw stays untouched in `01_RAW_INTAKE`. Work on copies in blind queue / pass folders. Scrub names/identifiers before blind review where the SOP requires it.
- [ ] **Publishing:** Only with final written consent (column AA). Anonymized = remove/change names, emails, phone, exact locations, employer/school if identifying, and any quote that could identify the person. When in doubt, paraphrase or omit.
- [ ] **Retention:** Keep raw + ledger per custody record (hash + manifest). If requester asks for deletion, confirm in writing what is deleted vs. what must be kept (e.g. invoice, signed consent) and do it — note date in `notes`.
- [ ] **Breach/mistake:** If a file is shared with the wrong person, revoke access immediately, note what/when/who in `notes`, and tell the requester plainly the same day.
- [ ] **Never** put a street address in form, sheet, brief, or site. Location is `Deming, NM` only.

---

## 7. Main-agent creation checklist

- [ ] Create form with title/description exactly as §1.
- [ ] Add 4 sections + 19 fields exactly as §2 (labels, types, required, options, help text).
- [ ] Set confirmation message exactly as §4.
- [ ] Link to response sheet; add manual columns V–AC (§3); freeze header row.
- [ ] Submit one test response; check sheet columns line up; assign test ID, then mark `status = closed-no-go`, `notes = TEST — ignore`.
- [ ] Report back: form URL, sheet URL (private), test result. Do not publish the link on the site until Jesse approves.
