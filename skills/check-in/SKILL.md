---
name: check-in
description: Turn this instance's proposals into pull requests for Sam, then realign with main.
requires: [read and write this repository's branches, open a pull request]
---

# Check-in

This is the "Weekly — Monday morning" entry of `SCHEDULE.md`, spelled out.
It is also run once before this instance is stopped or moved.

1. Read every proposal on this instance's `checkin/<instance>` branch.
   Ignore other `checkin/*` branches; they are other instances' business.
2. Combine duplicates. For each proposal, find the file it changes and
   compare with `main`:
   - Agrees or extends → edit the page, bump `updated`, add the source.
   - Contradicts → set the page's `status: contested`, keep both claims with
     their sources, do not overwrite.
   - Touches `RULES.md`, `IDENTITY.md`, `SCHEDULE.md` or `knowledge/evals.md`
     → its own pull request, quoting Sam's words.
   - Sensitive → category and pointer only, everywhere.
3. Open the pull requests from branches named
   `checkin/<instance>/<date>-rules-<n>`, `checkin/<instance>/<date>-facts`,
   `checkin/<instance>/<date>-evals`. Each description: what changed, why,
   confidence, and what was deliberately not proposed.
4. Before pushing any branch, scan the diff for anything that looks like a
   password, key or token. A match blocks the push; tell Sam.
5. Never merge. After Sam merges or closes, mark the proposals resolved by
   appending a line — never by rewriting.
6. Realign: re-read `main`; rebuild memory from "Current truth" and the
   pages; drop anything Sam rejected.
