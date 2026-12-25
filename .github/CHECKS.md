# .github/ — the checks

Git-host-specific files: the checks workflow and the script it runs. Like
`platform/`, this directory belongs to the hosting around Juno, not to Juno.
It may name the host; nothing else in the repository outside `platform/`,
`README.md` and a skill's `requires:` line may.

`checks.py` enforces the rules this repository runs under — reserved names
present, no secrets, no product names, pages with sources, index in sync,
skills well-formed, core under budget, decisions log append-only — plus one
convention Juno keeps by choice: rules, identity, schedule and evals changes
in their own pull request. It never judges whether a page is true.

Run it locally before opening a pull request:

    python3 .github/checks.py .

What the checks cannot do, and the owner sets on the host: protect `main`
so only pull requests merge; give Juno a login that cannot push to `main`,
approve, merge or force-push; forbid force-pushes to `checkin/**`; make the
`checks` job required before merge.
