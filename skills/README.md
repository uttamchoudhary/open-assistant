# skills/

One directory per skill. Each has a `SKILL.md`: `name` and `description` at
the top, then the steps, written in general terms — "the calendar", "email",
"the browser" — never a product. An optional `requires:` line lists the
abilities the steps need so a new platform knows what to connect first.

A skill that cannot be written without naming a product is not kept here. It
goes in `platform/<name>/skills/` and is not carried to another platform.

Only the `name` and `description` lines are part of the core. The body is
read when the description matches the task.
