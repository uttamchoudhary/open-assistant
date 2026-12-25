#!/usr/bin/env python3
"""Mechanical checks for this assistant repository. Standard library only.

These enforce the rules the repository runs under — never the truth of its
contents. Truth is the owner's job at review.

    python3 .github/checks.py [repo-dir] [--changed file1 file2 ...] [--base-ref REF]

Exit 0 = pass. Exit 1 = at least one failure (listed). Warnings never fail.

Checks
  C1 layout        the reserved names exist
  C2 secrets       nothing that looks like a password, key or token, anywhere in the tree
  C3 names         no platform/vendor/model/tool name outside platform/, README.md, .github/, and a skill's `requires:` line
  C4 pages         every knowledge page has front matter with title, sources (non-empty), confidence, status, updated
  C5 index         every page is in knowledge/index.md and every index entry exists
  C6 skills        every skills/<name>/ has SKILL.md with name and description
  C7 budget        the core is under the limit stated in AGENTS.md (warning only)
  C8 pull request  when --changed is given: this repository's convention — a change to RULES.md, IDENTITY.md, SCHEDULE.md or knowledge/evals.md travels in its own pull request
  C9 decisions     when --base-ref is given: no line is removed from the decisions log in IDENTITY.md
"""
import os, re, subprocess, sys

FIXED = ["AGENTS.md", "IDENTITY.md", "RULES.md", "SCHEDULE.md", "knowledge",
         "knowledge/index.md", "knowledge/evals.md", "skills", "platform"]

SECRET_PATTERNS = [re.compile(p) for p in (
    r"(?i)\b(?:api[_-]?key|secret|token|password|passwd|pwd)\b\s*[:=]\s*['\"]?[A-Za-z0-9/+_\-]{12,}",
    r"\bAKIA[0-9A-Z]{16}\b",                 # cloud access key id
    r"\bgh[pousr]_[A-Za-z0-9]{30,}\b",        # git host tokens
    r"\bsk-[A-Za-z0-9_\-]{20,}\b",            # model provider keys
    r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b",     # chat tokens
    r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    r"\beyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{10,}\b",  # JWT
)]

# Names that mark text as belonging to one platform, vendor, model or tool.
# Extend this list in a pull request of its own; the owner decides what counts.
FORBIDDEN_NAMES = [
    "hermes", "claude", "anthropic", "openai", "chatgpt", "gpt-4", "gpt-5", "gemini", "copilot",
    "cursor", "composio", "1password", "bitwarden", "mem0", "supermemory", "zep", "pinecone",
    "backblaze", "cloudflare", "aws", "amazon s3", "google drive", "dropbox", "notion", "obsidian",
    "slack", "discord", "telegram", "whatsapp", "gmail", "outlook", "zapier", "n8n", "langchain",
    "crewai", "autogen", "vercel", "github", "gitlab",
]
NAME_RE = re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(n) for n in FORBIDDEN_NAMES) + r")(?![a-z0-9])", re.I)

FRONT_REQUIRED = ["title", "sources", "confidence", "status", "updated"]
CONFIDENCE = {"high", "medium", "low"}
STATUS = {"current", "contested", "superseded"}

SOLO_FILES = {"RULES.md", "IDENTITY.md", "SCHEDULE.md", "knowledge/evals.md"}

class Report:
    def __init__(self): self.fails, self.warns = [], []
    def fail(self, c, where, msg): self.fails.append(f"FAIL  {c}  {where}: {msg}")
    def warn(self, c, where, msg): self.warns.append(f"WARN  {c}  {where}: {msg}")

def read(p):
    with open(p, encoding="utf-8", errors="replace") as f: return f.read()

def walk(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in (".git",)]
        for fn in fns:
            yield os.path.join(dp, fn)

def rel(root, p): return os.path.relpath(p, root).replace(os.sep, "/")

def front_matter(text):
    if not text.startswith("---\n"): return None
    end = text.find("\n---", 4)
    if end < 0: return None
    fm = {}
    for ln in text[4:end].splitlines():
        if ":" in ln and not ln.startswith((" ", "-")):
            k, v = ln.split(":", 1); fm[k.strip()] = v.strip()
    return fm

def c1_layout(root, rep):
    for name in FIXED:
        if not os.path.exists(os.path.join(root, name)):
            rep.fail("C1", name, "reserved name missing")

def c2_secrets(root, rep):
    for p in walk(root):
        r = rel(root, p)
        if r == ".github/checks.py": continue
        text = read(p)
        for i, ln in enumerate(text.splitlines(), 1):
            if any(pat.search(ln) for pat in SECRET_PATTERNS):
                rep.fail("C2", f"{r}:{i}", "looks like a secret value; secrets are referenced by name only")

def c3_names(root, rep):
    for p in walk(root):
        r = rel(root, p)
        if r.startswith(("platform/", ".github/")) or r in ("README.md", "LICENSE"): continue
        if not r.endswith(".md"): continue
        in_skill_fm = r.startswith("skills/") and r.endswith("SKILL.md")
        for i, ln in enumerate(read(p).splitlines(), 1):
            if in_skill_fm and ln.lower().startswith("requires:"): continue
            m = NAME_RE.search(ln)
            if m: rep.fail("C3", f"{r}:{i}", f"names a product ('{m.group(1)}'); only platform/, README.md and a skill's requires: line may")

def c4_pages(root, rep):
    kd = os.path.join(root, "knowledge")
    pages = []
    for fn in sorted(os.listdir(kd)):
        p = os.path.join(kd, fn)
        if not fn.endswith(".md") or fn in ("index.md", "evals.md"): continue
        pages.append(fn)
        fm = front_matter(read(p))
        if fm is None: rep.fail("C4", f"knowledge/{fn}", "no front matter"); continue
        for k in FRONT_REQUIRED:
            if k not in fm or not fm[k]: rep.fail("C4", f"knowledge/{fn}", f"front matter missing '{k}'")
        if fm.get("sources", "").strip() in ("", "[]"): rep.fail("C4", f"knowledge/{fn}", "sources is empty — a claim without a source is not merged")
        if fm.get("confidence") and fm["confidence"] not in CONFIDENCE: rep.fail("C4", f"knowledge/{fn}", f"confidence '{fm['confidence']}' not in {sorted(CONFIDENCE)}")
        if fm.get("status") and fm["status"] not in STATUS: rep.fail("C4", f"knowledge/{fn}", f"status '{fm['status']}' not in {sorted(STATUS)}")
        if fm.get("updated") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fm["updated"]): rep.fail("C4", f"knowledge/{fn}", "updated is not YYYY-MM-DD")
    return pages

def c5_index(root, rep, pages):
    idx = read(os.path.join(root, "knowledge", "index.md"))
    listed = set(re.findall(r"`([A-Za-z0-9_\-]+\.md)`", idx))
    for pg in pages:
        if pg not in listed: rep.fail("C5", f"knowledge/{pg}", "page is not in knowledge/index.md")
    for name in listed:
        if not os.path.exists(os.path.join(root, "knowledge", name)): rep.fail("C5", "knowledge/index.md", f"lists '{name}' which does not exist")

def c6_skills(root, rep):
    sd = os.path.join(root, "skills")
    for d in sorted(os.listdir(sd)):
        p = os.path.join(sd, d)
        if not os.path.isdir(p): continue
        sk = os.path.join(p, "SKILL.md")
        if not os.path.exists(sk): rep.fail("C6", f"skills/{d}", "no SKILL.md"); continue
        fm = front_matter(read(sk)) or {}
        for k in ("name", "description"):
            if not fm.get(k): rep.fail("C6", f"skills/{d}/SKILL.md", f"front matter missing '{k}'")

def c7_budget(root, rep):
    agents = read(os.path.join(root, "AGENTS.md"))
    m = re.search(r"under\s+([\d,]+)\s+characters", agents)
    limit = int(m.group(1).replace(",", "")) if m else 24000
    total = len(agents) + len(read(os.path.join(root, "RULES.md"))) + len(read(os.path.join(root, "knowledge", "index.md")))
    idn = read(os.path.join(root, "IDENTITY.md")); total += len(idn.split("## Voice")[0])
    sd = os.path.join(root, "skills")
    for d in os.listdir(sd):
        sk = os.path.join(sd, d, "SKILL.md")
        if os.path.exists(sk):
            total += sum(len(l) for l in read(sk).splitlines() if l.startswith(("name:", "description:")))
    if total > limit: rep.warn("C7", "core", f"{total} characters exceeds the {limit} limit in AGENTS.md — reorganize, do not read less")
    return total, limit

def c8_pull_request(changed, rep):
    touched = SOLO_FILES & set(changed)
    others = [f for f in changed if f not in SOLO_FILES]
    if len(touched) > 1:
        rep.fail("C8", ", ".join(sorted(touched)), "by this repository's convention each of these goes in its own pull request")
    if touched and others:
        rep.fail("C8", ", ".join(sorted(touched)), f"goes in its own pull request by this repository's convention; this one also changes {len(others)} other file(s): {', '.join(others[:5])}{'…' if len(others) > 5 else ''}")

def c9_decisions(root, base_ref, rep):
    try:
        old = subprocess.run(["git", "show", f"{base_ref}:IDENTITY.md"], cwd=root, capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        rep.warn("C9", "IDENTITY.md", f"could not read {base_ref}:IDENTITY.md; skipped"); return
    def log_lines(t):
        part = t.split("## Decisions log", 1)
        return [l for l in part[1].splitlines() if l.startswith("- ")] if len(part) > 1 else []
    missing = [l for l in log_lines(old) if l not in log_lines(read(os.path.join(root, "IDENTITY.md")))]
    for l in missing: rep.fail("C9", "IDENTITY.md", f"decisions log line removed or edited (append-only): {l[:80]}")

def main(argv):
    root = os.getcwd(); changed = None; base_ref = None
    args = argv[1:]
    if args and not args[0].startswith("--"): root = os.path.abspath(args.pop(0))
    if "--changed" in args:
        i = args.index("--changed"); j = next((k for k in range(i + 1, len(args)) if args[k].startswith("--")), len(args))
        changed = args[i + 1:j]
    if "--base-ref" in args: base_ref = args[args.index("--base-ref") + 1]
    rep = Report()
    c1_layout(root, rep)
    if rep.fails: print("\n".join(rep.fails)); return 1
    c2_secrets(root, rep); c3_names(root, rep)
    pages = c4_pages(root, rep); c5_index(root, rep, pages); c6_skills(root, rep)
    total, limit = c7_budget(root, rep)
    first_pr = False
    if base_ref:
        # the base has no assistant yet (none of the solo files exist there): this is the pull request that creates it
        probes = [subprocess.run(["git", "cat-file", "-e", f"{base_ref}:{f}"], cwd=root, capture_output=True).returncode for f in sorted(SOLO_FILES)]
        first_pr = all(rc != 0 for rc in probes)
    if changed is not None:
        if first_pr: print("NOTE  C8  skipped: the base branch has none of the solo files, so this is the first pull request that creates the assistant")
        else: c8_pull_request(changed, rep)
    if base_ref and not first_pr: c9_decisions(root, base_ref, rep)
    for l in rep.fails + rep.warns: print(l)
    print(f"{len(pages)} pages · core {total}/{limit} chars · {len(rep.fails)} failures · {len(rep.warns)} warnings")
    return 1 if rep.fails else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
