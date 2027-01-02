"""Store for image feedback: skill lessons (defects), project + global taste preferences, and an event log.

Everything is human-readable markdown. Each command edits ONE entry; files are never rewritten wholesale by the model.

  prefs.py show --skill generate-free-image      entries that could apply (active only), for the relevance check
  prefs.py add --scope skill|project|global --skill S --title T --type defect|taste --when W --do D --why Y
               [--not-when N] [--check C] [--example PATH] [--applies-to a,b] [--projects p1,p2]
  prefs.py mark ID helpful|harmful               after the user approves/rejects a result an entry shaped
  prefs.py narrow ID --not-when "..."            add an exception instead of deleting
  prefs.py move ID project|global                promote / demote (keeps history, new ID)
  prefs.py status ID dormant|superseded|active
  prefs.py forget ID                             delete an entry (user asked)
  prefs.py log --skill S --type defect|intent|taste|direction|unclear --tags a,b --said "user words" [--piece NAME]
  prefs.py history --tags a,b                    past events with those tags, grouped by project (for promotion)
  prefs.py review                                every entry by scope, with flags (stale, harmful>helpful, conflicts)

Files (all outside the plugin, so updates never wipe them):
  ~/.claude/image-lessons/<skill>.md, <project>/.claude/image-prefs.md, ~/.claude/image-prefs.md, ~/.claude/image-feedback-log.md
(IMAGE_PREFS_HOME overrides ~ for tests.)
"""
import argparse, datetime, os, re, subprocess, sys
from pathlib import Path

SKILL_CODES = {"generate-free-image": "IMG", "generate-free-3d": "3D", "generate-image": "AI", "generate-free-pixel": "PX", "layered-character-rig": "RIG"}
HOME = Path(os.environ.get("IMAGE_PREFS_HOME", Path.home())) / ".claude"
TODAY = datetime.date.today().isoformat()
STALE_DAYS = 180
ORDER = ["type", "status", "applies_to", "when", "not_when", "do", "why", "check", "example",
         "evidence", "helpful", "harmful", "created", "last_confirmed", "last_used"]


def project_root():
    try:
        return Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], stderr=subprocess.DEVNULL, text=True).strip())
    except Exception:
        return Path.cwd()


def files():
    """(scope, path, id_prefix) for every store, narrowest scope first."""
    out = [("skill", HOME / "image-lessons" / f"{s}.md", c) for s, c in SKILL_CODES.items()]
    out += [("project", project_root() / ".claude" / "image-prefs.md", "P"), ("global", HOME / "image-prefs.md", "G")]
    return out


HEADERS = {
    "skill": "# Lessons ({}) — objective defects this skill made and the user confirmed. Managed by image-prefs/scripts/prefs.py.\n",
    "project": "# Image preferences — this project only. Managed by image-prefs/scripts/prefs.py; safe to edit by hand.\n",
    "global": "# Image preferences — all projects. Promoted only after repeating in 2+ unrelated projects or an explicit \"always\".\n",
}


def parse(path):
    if not path.exists():
        return "", []
    text = path.read_text()
    head, *chunks = re.split(r"(?m)^## ", text)
    entries = []
    for ch in chunks:
        first, *lines = ch.rstrip("\n").split("\n")
        eid, _, title = first.partition(" ")
        e = {"id": eid.strip(), "title": title.strip(), "_extra": []}
        for ln in lines:
            m = re.match(r"- (\w+): ?(.*)$", ln)
            if m:
                e[m.group(1)] = m.group(2)
            elif ln.strip():
                e["_extra"].append(ln)
        entries.append(e)
    return head, entries


def dump(path, head, entries, scope, name=""):
    path.parent.mkdir(parents=True, exist_ok=True)
    parts = [head or HEADERS[scope].format(name)]
    for e in entries:
        keys = [k for k in ORDER if k in e] + [k for k in e if k not in ORDER and k not in ("id", "title", "_extra")]
        parts.append(f"\n## {e['id']} {e['title']}\n" + "".join(f"- {k}: {e[k]}\n" for k in keys)
                     + "".join(x + "\n" for x in e["_extra"]))
    path.write_text(parts[0].rstrip("\n") + "\n" + "".join(parts[1:]))


def find(eid):
    for scope, path, prefix in files():
        head, entries = parse(path)
        for e in entries:
            if e["id"] == eid:
                return scope, path, prefix, head, entries, e
    sys.exit(f"No entry {eid}. Run `prefs.py review` to list IDs.")


def next_id(prefix, entries):
    nums = [int(m.group(1)) for e in entries if (m := re.match(rf"{re.escape(prefix)}-(\d+)$", e["id"]))]
    return f"{prefix}-{max(nums, default=0) + 1:02d}"


def store_for(scope, skill):
    for s, path, prefix in files():
        if s == scope and (scope != "skill" or path.stem == skill):
            return path, prefix
    sys.exit(f"Unknown scope/skill: {scope} {skill}")


def cmd_add(a):
    if a.scope == "skill" and a.type != "defect":
        sys.exit("Skill lessons are for objective defects only (--type defect). Taste goes to project/global.")
    if a.scope == "global" and a.type == "defect":
        sys.exit("Defects are skill lessons (--scope skill), not global taste.")
    path, prefix = store_for(a.scope, a.skill)
    head, entries = parse(path)
    e = {"id": next_id(prefix, entries), "title": a.title, "_extra": [], "type": a.type, "status": "active",
         "applies_to": a.applies_to or a.skill, "when": a.when}
    for k in ("not_when", "do", "why", "check", "example"):
        if getattr(a, k):
            e[k] = getattr(a, k)
    projects = a.projects or project_root().name
    e.update(evidence=f"1 ({projects})" if a.scope != "skill" else "1", helpful="0", harmful="0",
             created=TODAY, last_confirmed=TODAY, last_used="never")
    dump(path, head, entries + [e], a.scope, a.skill)
    print(f"Added {e['id']} to {path}")


def cmd_mark(a):
    scope, path, _, head, entries, e = find(a.id)
    e[a.outcome] = str(int(e.get(a.outcome, "0")) + 1)
    e["last_used"] = TODAY
    if a.outcome == "helpful":
        e["last_confirmed"] = TODAY
    dump(path, head, entries, scope)
    h, x = int(e.get("helpful", 0)), int(e.get("harmful", 0))
    print(f"{a.id}: helpful {h} / harmful {x}" + ("  → harmful > helpful: propose demoting it to the user" if x > h else ""))


def cmd_narrow(a):
    scope, path, _, head, entries, e = find(a.id)
    e["not_when"] = "; ".join(filter(None, [e.get("not_when", ""), a.not_when]))
    dump(path, head, entries, scope)
    print(f"{a.id} not_when: {e['not_when']}")


def cmd_status(a):
    scope, path, _, head, entries, e = find(a.id)
    e["status"] = a.status
    dump(path, head, entries, scope)
    print(f"{a.id} → {a.status}")


def cmd_forget(a):
    scope, path, _, head, entries, e = find(a.id)
    dump(path, head, [x for x in entries if x is not e], scope)
    print(f"Deleted {a.id} ({e['title']}) from {path}")


def cmd_move(a):
    scope, path, _, head, entries, e = find(a.id)
    if scope == "skill":
        sys.exit("Skill lessons don't move; they're objective defects.")
    dest, prefix = store_for(a.to, None)
    dump(path, head, [x for x in entries if x is not e], scope)
    dhead, dentries = parse(dest)
    new = dict(e, id=next_id(prefix, dentries))
    new["_extra"] = e["_extra"] + [f"<!-- moved from {scope} {e['id']} on {TODAY} -->"]
    dump(dest, dhead, dentries + [new], a.to)
    print(f"{a.id} ({scope}) → {new['id']} ({a.to}) in {dest}")


def show_entry(e):
    keys = ["when", "not_when", "do", "why", "check", "applies_to"]
    return f"[{e['id']}] {e['title']}  (helpful {e.get('helpful', 0)} / harmful {e.get('harmful', 0)})\n" + \
        "".join(f"    {k}: {e[k]}\n" for k in keys if e.get(k))


def cmd_show(a):
    any_ = False
    for scope, path, _ in files():
        if scope == "skill" and path.stem != a.skill:
            continue
        _, entries = parse(path)
        live = [e for e in entries if e.get("status", "active") == "active"
                and (scope == "skill" or a.skill in [s.strip() for s in e.get("applies_to", a.skill).split(",")])]
        if live:
            any_ = True
            print(f"=== {scope.upper()} ({path}) ===")
            for e in live:
                print(show_entry(e))
    if not any_:
        print("No saved lessons or preferences apply to this skill yet.")


LOG = HOME / "image-feedback-log.md"


def cmd_log(a):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    if not LOG.exists():
        LOG.write_text("# Image feedback log — one line per piece of feedback: date | project | skill | type | tags | piece | user's words\n\n")
    clean = lambda s: (s or "").replace("|", "/").replace("\n", " ").strip()
    with LOG.open("a") as f:
        f.write(f"- {TODAY} | {project_root().name} | {a.skill} | {a.type} | {clean(a.tags)} | {clean(a.piece)} | \"{clean(a.said)}\"\n")
    print(f"Logged {a.type} feedback for project {project_root().name}")


def events():
    if not LOG.exists():
        return []
    rows = []
    for ln in LOG.read_text().splitlines():
        if ln.startswith("- "):
            p = [x.strip() for x in ln[2:].split(" | ")]
            if len(p) == 7:
                rows.append(dict(zip(["date", "project", "skill", "type", "tags", "piece", "said"], p)))
    return rows


def cmd_history(a):
    want = {t.strip().lower() for t in a.tags.split(",") if t.strip()}
    hits = [r for r in events() if want & {t.strip().lower() for t in r["tags"].split(",")}]
    by = {}
    for r in hits:
        by.setdefault(r["project"], []).append(r)
    here = project_root().name
    for proj, rs in by.items():
        print(f"{proj}{' (this project)' if proj == here else ''}: {len(rs)}")
        for r in rs:
            print(f"    {r['date']} {r['type']:<9} {r['skill']:<20} {r['said']}")
    taste_here = sum(r["type"] == "taste" for r in by.get(here, []))
    taste_projects = {p for p, rs in by.items() if any(r["type"] == "taste" for r in rs)}
    print(f"\nTaste events in this project: {taste_here}  |  projects with this taste: {len(taste_projects)}")
    if taste_here >= 2:
        print("→ eligible for a PROJECT preference (say so to the user, then add).")
    if len(taste_projects) >= 2:
        print("→ eligible for a GLOBAL preference — ASK the user first.")


def cmd_review(a):
    today = datetime.date.today()
    for scope, path, _ in files():
        _, entries = parse(path)
        if not entries:
            continue
        print(f"=== {scope.upper()} ({path}) ===")
        for e in entries:
            flags = []
            if e.get("status", "active") != "active":
                flags.append(e["status"])
            if int(e.get("harmful", 0)) > int(e.get("helpful", 0)):
                flags.append("harmful > helpful: demote?")
            last = e.get("last_used", "never")
            ref = e.get("created", TODAY) if last == "never" else last
            if (today - datetime.date.fromisoformat(ref)).days > STALE_DAYS:
                flags.append(f"unused > {STALE_DAYS} days: still true?")
            if scope == "skill" and int(e.get("helpful", 0)) >= 3:
                flags.append("proven: promote into the SKILL.md checklist?")
            print(show_entry(e).rstrip("\n") + (f"\n    FLAGS: {', '.join(flags)}" if flags else "") + "\n")
    print(f"Feedback log: {LOG} ({len(events())} events)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show"); s.add_argument("--skill", required=True, choices=SKILL_CODES)
    s = sub.add_parser("add")
    s.add_argument("--scope", required=True, choices=["skill", "project", "global"])
    s.add_argument("--skill", required=True, choices=SKILL_CODES)
    s.add_argument("--type", required=True, choices=["defect", "taste"])
    for k in ("title", "when", "do", "why"):
        s.add_argument(f"--{k}", required=True)
    for k in ("not-when", "check", "example", "applies-to", "projects"):
        s.add_argument(f"--{k}")
    s = sub.add_parser("mark"); s.add_argument("id"); s.add_argument("outcome", choices=["helpful", "harmful"])
    s = sub.add_parser("narrow"); s.add_argument("id"); s.add_argument("--not-when", required=True)
    s = sub.add_parser("status"); s.add_argument("id"); s.add_argument("status", choices=["active", "dormant", "superseded"])
    s = sub.add_parser("forget"); s.add_argument("id")
    s = sub.add_parser("move"); s.add_argument("id"); s.add_argument("to", choices=["project", "global"])
    s = sub.add_parser("log")
    s.add_argument("--skill", required=True, choices=SKILL_CODES)
    s.add_argument("--type", required=True, choices=["defect", "intent", "taste", "direction", "unclear"])
    s.add_argument("--tags", required=True); s.add_argument("--said", required=True); s.add_argument("--piece")
    s = sub.add_parser("history"); s.add_argument("--tags", required=True)
    sub.add_parser("review")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
