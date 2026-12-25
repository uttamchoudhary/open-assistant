# platform/

One directory per platform that has run this canon: `platform/<name>/`. This
is the **only** place in the repository where a platform, a vendor, a model
or a specific tool may be named. It describes the platform, not the
instances running on it — instances are visible as `checkin/*` branches and
are not listed anywhere.

Each directory has a `PLATFORM.md` that says, for that platform:

- which of its tools does each job the rules and skills mention (email, the
  calendar, the browser, running code, writing a note);
- how it loads the canon, and how it runs each entry in `SCHEDULE.md`
  (timer, hook, cron);
- how it fills memory at startup (from "Current truth" only) and rebuilds it
  at the weekly realign;
- the commit of `main` it was last checked against.

Skills that can only be written by naming the platform's own tools live in
`platform/<name>/skills/`. They are not part of Juno and are not carried to
another platform.

The first instance to run on a new platform writes this directory and opens
a pull request for it like any other change. Old directories stay as history
when Juno moves on. Nothing in here may be the only copy of a fact, a rule,
a cadence or a decision.

No platform has run Juno yet; this directory holds only this file.
