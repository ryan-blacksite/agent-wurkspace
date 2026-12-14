"""Merge gate for swarm hand-ins: the 7 rules at the top of unreal/Jobs/SWARM.md, checked on a PR or branch.

    python tools/check_pr.py 1234                  # a PR number (needs gh)
    python tools/check_pr.py --branch swarm/my_job # a branch, diffed against origin/main

Exit 0 and "PASS" when the hand-in may merge; exit 1 with one line per broken rule otherwise. It runs locally,
so it works whether or not GitHub Actions runs. The PC's apply gate (unreal/Tools/batch_runner.py) checks the
same things again when the script runs, so a script that slips past here still can't change the level.
"""
import argparse, json, re, subprocess, sys

PROTECTED = ["/Game/Tower", "/Game/Lobby", "/Game/Reception", "/Game/Floors89", "/Game/FurnitureHQ",
             "/Game/Furniture/", "/Game/Branding", "/Game/Interact", "/Game/Maps", "/Game/Minimap"]
FORBIDDEN = ["save_current_level", "save_asset", "save_package", "save_directory", "save_dirty_packages",
             "save_packages", "delete_asset", "delete_directory", "rename_asset", "consolidate_assets", "os.remove",
             "os.unlink", "shutil", "subprocess"]
CREATE = re.compile(r"create_asset|duplicate_asset|AssetImportTask|import_asset_tasks|destination_path|package_path")
TOUCH_OTHERS = re.compile(r"destroy_actor|destroy_actors|set_actor_hidden|set_hidden|set_actor_location|"
                          r"set_actor_transform|set_material|attach_to_actor|set_editor_property")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8").stdout


def job_of(branch):
    m = re.fullmatch(r"swarm/([a-z0-9_]+)", branch)
    return m.group(1) if m else None


def allowed_scripts(job):
    names = {job}
    for p in ("pass_", "fix_"):
        if job.startswith(p):
            names |= {job[len(p):], "fix_" + job[len(p):]}
    return {"unreal/Scripts/%s.py" % n for n in names}


def check_script(job, text):
    out = []
    for p in PROTECTED:
        if p in text:
            out.append("rule 4: references protected path %s" % p)
    for f in FORBIDDEN:
        if re.search(r"\b" + re.escape(f) + r"\b", text):
            out.append("rule 6: calls %s" % f)
    if re.search(r"get_all_level_actors|get_all_actors_of_class|get_all_actors", text) and TOUCH_OTHERS.search(text) \
            and "startswith(" not in text:
        out.append("rule 3: loops over level actors and changes them with no startswith(PREFIX) check")
    # Rule 5: every folder the script creates assets in must be /Game/Jobs/<job>/.
    own = "/Game/Jobs/%s" % job
    assigns = dict(re.findall(r"^\s*([A-Za-z_]\w*)\s*=\s*[\"'](/Game/[^\"']+)[\"']", text, re.M))
    for line in text.splitlines():
        if not CREATE.search(line):
            continue
        paths = re.findall(r"[\"'](/Game/[^\"']+)[\"']", line)
        paths += [v for k, v in assigns.items() if re.search(r"\b%s\b" % re.escape(k), line)]
        for p in paths:
            if not (p == own or p.startswith(own + "/")):
                out.append("rule 5: creates assets in %s (only %s/ is allowed)" % (p, own))
    return sorted(set(out))


def problems(branch, files, read):
    """files: [(status, path)]; read(path) returns the file's text on the branch."""
    job = job_of(branch)
    if not job:
        return ["not a swarm/<job> branch: %s" % branch]
    out, scripts = [], allowed_scripts(job)
    for st, path in files:
        if st[0] in "DR":
            out.append("rule 2: deletes or renames %s" % path)
        elif path in scripts:
            out.extend(check_script(job, read(path)))
        elif path.startswith("unreal/Content/Jobs/%s/" % job):
            if st[0] != "A":
                out.append("rule 1: changes an existing asset %s (job assets may only be added)" % path)
        else:
            out.append("rule 1: file outside the hand-in: %s" % path)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pr", nargs="?")
    ap.add_argument("--branch")
    a = ap.parse_args()
    if a.pr:
        info = json.loads(subprocess.run(["gh", "pr", "view", a.pr, "--json", "headRefName,headRefOid"],
                                         capture_output=True, text=True).stdout)
        branch, ref = info["headRefName"], info["headRefOid"]
        git("fetch", "-q", "origin", "main", ref)
    else:
        branch, ref = a.branch, "origin/" + a.branch
        git("fetch", "-q", "origin", "main", a.branch)
    diff = git("diff", "--name-status", "--no-renames", "origin/main..." + ref)
    files = [(l.split("\t")[0], l.split("\t")[-1]) for l in diff.splitlines() if l.strip()]
    probs = problems(branch, files, lambda p: git("show", "%s:%s" % (ref, p)))
    if probs:
        print("REJECT %s" % branch)
        print("\n".join("  " + p for p in probs))
        return 1
    print("PASS %s (%d files)" % (branch, len(files)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
