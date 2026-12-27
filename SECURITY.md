# Security Policy

## Reporting a vulnerability

Email jesse@thesuttonstandard.com with what you found, where, and how to
reproduce it. Please do not include other people's personal data, client
records, or credentials in a report. If you believe a credential is exposed,
name the file and commit, not the credential value.

We will acknowledge reports we can verify and fix confirmed issues in the
open where possible. This is a small operation; there is no bug-bounty
program and no guaranteed response time.

## Scope

- thesuttonstandard.com and shop.thesuttonstandard.com
- The public repository jestionsutton-dot/sutton-standard-public

Out of scope: third-party platforms we publish audits about, denial-of-service
testing, spam, and social engineering.

## Handling

- Secrets found in this repository are treated as compromised and rotated;
  history removal alone is not treated as remediation.
- Client audit records are not published except as an engagement agreement
  allows. Do not send us client files or downloads.
