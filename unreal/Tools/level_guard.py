"""Level guard for the PC session. Run it before every push of the Floor 1 level, and before any reset or pull.

    python unreal/Tools/level_guard.py                 # check against the baseline, exit 1 on a problem
    python unreal/Tools/level_guard.py --allow rwb,cafx  # prefixes this batch rebuilt on purpose may drop
    python unreal/Tools/level_guard.py --update        # after a good check: write the new baseline

It reads only the files on disk, so it works with the editor closed. Two checks:
1. Actor counts per label prefix (the part of the actor label before the first "_" or digit) against
   unreal/Tools/level_baseline.tsv. A prefix with 10 or more actors that drops by more than 10%, or disappears,
   fails unless it's listed in --allow. This catches a reset or merge that drops whole districts or the office.
4. Every package that a committed asset references is committed too (or sits in a git-ignored download pack).
   An asset that exists only on the PC leaves the level broken on every other checkout and after a reset.
3. With the editor open on the level (or just after), the editor log has no "Failed to compile Material":
   a material that doesn't compile also shows as the checkered grid, even with every file on disk.
2. Every /Game/ package that any asset under unreal/Content references exists on disk, including the
   git-ignored Fab packs. A missing texture or parent material shows as Unreal's checkered grid in the level.
"""
import argparse, collections, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONTENT = os.path.join(ROOT, "unreal", "Content")
ACTORS = os.path.join(CONTENT, "__ExternalActors__", "Maps", "Floor1")
BASELINE = os.path.join(ROOT, "unreal", "Tools", "level_baseline.tsv")
MIN_COUNT, MAX_DROP = 10, 0.10
# Known references that were never on disk and don't show in the level: the map's template, and pack-internal
# leftovers in downloaded packs. Add to this only after checking the level looks right without them.
KNOWN_OK = {
    "/Game/Maps/2kmTemplate",
    "/Game/Megaplant_Library/Tree_European_Beech/Textures",
    "/Game/Megaplant_Library/Tree_Japanese_Medlar/Instances/SK_Leaves003",
    "/Game/RestaurantScene/Cinematics/Seq03",
}
REF = re.compile(rb"/Game/[A-Za-z0-9_\-/. ]+")


def label(data):
    i = data.rfind(b"ActorLabel")
    m = re.search(rb"([\x21-\x7e]{2,})\x00", data[i + 10:i + 80]) if i >= 0 else None
    return m.group(1).decode() if m else "?"


def prefix(lbl):
    return re.split(r"[_\d]", lbl, maxsplit=1)[0] or lbl


def actor_counts():
    counts = collections.Counter()
    for dp, _, fs in os.walk(ACTORS):
        for f in fs:
            if f.endswith(".uasset"):
                with open(os.path.join(dp, f), "rb") as fh:
                    counts[prefix(label(fh.read()))] += 1
    return counts


def package_exists(pkg, names_by_dir):
    rel = pkg[len("/Game/"):]
    base = os.path.join(CONTENT, *rel.split("/"))
    # A folder path (import source, asset folder) is not a package reference.
    if os.path.isdir(base) or os.path.exists(base + ".uasset") or os.path.exists(base + ".umap"):
        return True
    # FName number suffixes: the name table holds SM_X for the package SM_X_2.
    d, n = os.path.split(base)
    return any(re.fullmatch(re.escape(n) + r"_\d+", x) for x in names_by_dir.get(d, ()))


def tracked_files():
    import subprocess
    out = subprocess.run(["git", "ls-files", "-z", "--", "unreal/Content"], cwd=ROOT, capture_output=True).stdout
    return {f.decode("utf-8", "replace") for f in out.split(b"\0") if f}


IGNORED_PACKS = ("Fab/", "RestaurantScene/", "Cinematics/", "Nimikko_Furniture_Chairs_01/", "Megaplant_Library/",
                 "FreePBRLampsPack/", "cafe_table_and_stool/")


def uncommitted_refs():
    """Packages referenced by committed assets that exist on disk but aren't committed."""
    tracked = tracked_files()
    rel = lambda pkg, ext: "unreal/Content/" + pkg[len("/Game/"):] + ext
    out = {}
    for f in sorted(tracked):
        path = os.path.join(ROOT, f)
        if not f.endswith((".uasset", ".umap")) or not os.path.exists(path):
            continue
        with open(path, "rb") as fh:
            data = fh.read()
        if data.startswith(b"version https://git-lfs"):
            continue
        for m in set(REF.findall(data)):
            pkg = m.decode().split(".")[0].rstrip("/ ")
            if pkg in out or pkg in KNOWN_OK or pkg[len("/Game/"):].startswith(IGNORED_PACKS):
                continue
            for ext in (".uasset", ".umap"):
                if os.path.exists(os.path.join(ROOT, rel(pkg, ext))) and rel(pkg, ext) not in tracked:
                    out[pkg] = f
    return out


def missing_refs():
    names_by_dir, files = collections.defaultdict(set), []
    for dp, _, fs in os.walk(CONTENT):
        for f in fs:
            if f.endswith((".uasset", ".umap")):
                names_by_dir[dp].add(os.path.splitext(f)[0])
                files.append(os.path.join(dp, f))
    missing = {}
    for path in files:
        with open(path, "rb") as fh:
            data = fh.read()
        for m in set(REF.findall(data)):
            pkg = m.decode().split(".")[0].rstrip("/ ")
            if pkg.count("/") < 2 or pkg in missing or pkg in KNOWN_OK:
                continue
            if not package_exists(pkg, names_by_dir):
                missing[pkg] = os.path.relpath(path, CONTENT)
    return missing


LOG = os.path.join(ROOT, "unreal", "Saved", "Logs", "WurkitOffice.log")


OFFICE_FOLDERS = ("/Game/Materials/Floor", "/Game/Tower", "/Game/Lobby", "/Game/Reception", "/Game/Floors89",
                  "/Game/FurnitureHQ", "/Game/Furniture/", "/Game/Branding", "/Game/Interact")


def failed_materials():
    if not os.path.exists(LOG):
        return []
    out = set()
    for line in open(LOG, encoding="utf-8", errors="replace"):
        # Also a material missing a usage flag (Map Check): checkered outside the editor until it's re-saved.
        if "Failed to compile Material" in line or "was missing the usage flag" in line:
            m = re.search(r"(/Game/[\w/]+)|Content[\\/]([\w\\/]+)\.uasset", line)
            mat = m and (m.group(1) or "/Game/" + m.group(2).replace("\\", "/"))
            # Office and tower materials are out of every batch's reach; a missing usage flag there is old, not the batch's.
            if mat and not ("usage flag" in line and mat.startswith(OFFICE_FOLDERS)):
                out.add(mat)
    return sorted(out)


def read_baseline():
    if not os.path.exists(BASELINE):
        return {}
    out = {}
    for line in open(BASELINE, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            k, n = line.rstrip("\n").split("\t")
            out[k] = int(n)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow", default="", help="comma-separated prefixes that may drop (rebuilt on purpose)")
    ap.add_argument("--update", action="store_true", help="write the baseline after a clean check")
    a = ap.parse_args()
    allow = {p for p in a.allow.split(",") if p}
    counts, base = actor_counts(), read_baseline()
    problems = []
    for k, n in sorted(base.items()):
        now = counts.get(k, 0)
        if n >= MIN_COUNT and now < n * (1 - MAX_DROP) and k not in allow:
            problems.append("actors: %s dropped from %d to %d" % (k, n, now))
    miss = missing_refs()
    for pkg, by in sorted(miss.items())[:60]:
        problems.append("missing: %s (used by %s)" % (pkg, by))
    unc = uncommitted_refs()
    for pkg, by in sorted(unc.items())[:60]:
        problems.append("not committed: %s (used by %s)" % (pkg, by))
    for mat in failed_materials():
        problems.append("material fails to compile or lacks a usage flag (checkered): %s" % mat)
    print("level guard: %d actors, %d prefixes, %d missing packages" % (sum(counts.values()), len(counts), len(miss)))
    if problems:
        print("\n".join("  " + p for p in problems))
        print("level guard: FAIL. Don't push or save over this; restore what's missing first.")
        return 1
    if a.update:
        with open(BASELINE, "w", encoding="utf-8", newline="\n") as f:
            f.write("# actor count per label prefix in the Floor 1 level; written by level_guard.py --update\n")
            for k, n in sorted(counts.items()):
                f.write("%s\t%d\n" % (k, n))
        print("level guard: baseline updated")
    print("level guard: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
