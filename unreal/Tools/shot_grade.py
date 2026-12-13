"""326 shot_grade (job shot_grade_r): grade the fixed camera shots with a vision model.

SWARM.md "Eyes on every batch (325-326, Dec 13)", job 326, word for word:
"Grade every shot from 325 with a cheap vision model against the photoreal bar
and the utopia rule; low scores become cleanup rows"
(prefix grdx_, folder none: this tool makes no change to the level).

What it does:
- Reads the newest shots/<YYYY-MM-DD>/index.json (job 325's output: one entry
  per shot with its district, camera position and the jobs that last built
  there). Local checkout first; otherwise the newest origin/shots/<date>
  branch via `git show` (shots branches are never merged to main).
- Sends each shot JPEG to a cheap vision model with the rubric below, scored
  1 to 10 each: photoreal, utopia, finish. Pass mark: 7 on every score.
- For each shot under the mark it appends one line to
  unreal/Jobs/SHOT_GRADES.md (date, shot file, scores, the two or three things
  the model names, the job prefixes in view) and one new SWARM.md row after
  the highest job number: job id cl_shot_<district>_<n>_<date>,
  prefix cs<n>x_ (n = the new job number, so prefixes stay unique across
  districts), folder City/Cleanup/Shots, What = the model's top problem in
  plain words, needs blank, status open.
- Prints the exact commands that open one PR with both files (--open-pr runs
  them via git/gh instead). Bridget merges it.

The model's key comes from the worker's own environment, never from the repo:
  SHOT_GRADE_PROVIDER  auto|gemini|openai (default auto: Gemini key wins,
                       else OpenAI-compatible)
  GEMINI_API_KEY or GOOGLE_API_KEY     (Google AI Studio / Gemini)
  OPENAI_API_KEY                       (OpenAI or a compatible endpoint)
  OPENAI_BASE_URL                      (optional; e.g. a Luna-compatible URL)
  SHOT_GRADE_MODEL                     (optional override, e.g.
                       gemini-2.0-flash or gpt-4o-mini)

Rubric sent to the model (photoreal = would it pass for a photo of a real,
high-end place: no blocks, boxes, toy shapes, flat or smeared materials,
floating or buried pieces, debug text, empty slabs; utopia = are there places
to hang out in view: bars, lounges, terraces, pools, plazas with seating,
people-scale life; finish = roads, kerbs, planting and edges finished, no bare
dirt, dead ends or gaps).

Plain Python 3, standard library only (urllib): runs anywhere, never in Unreal,
never imports unreal. Exit 0 = every shot passed; 1 = failures were written
up; 2 = could not run (no index, no key, bad response).

Run from anywhere inside the checkout:
    python3 unreal/Tools/shot_grade.py [--date YYYY-MM-DD] [--dry-run]
    python3 unreal/Tools/shot_grade.py --open-pr
"""

import argparse
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import traceback
import urllib.request

DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})$")
SWARM_ROW_RE = re.compile(r"^\| (\d+) \|")

RUBRIC = """\
You are grading one in-game camera still from a stylized-realistic virtual city
built in Unreal Engine. Score it 1 to 10 (integers) on exactly these axes:

- photoreal: would it pass for a photo of a real, high-end place? Deduct for
  blocks, boxes, toy shapes, flat or smeared materials, floating or buried
  pieces, debug text, empty slabs.
- utopia: are there places to hang out in view? Bars, lounges, terraces,
  pools, plazas with seating, people-scale life. A beautiful but empty street
  scores low here.
- finish: roads, kerbs, planting and edges finished; no bare dirt, dead ends,
  gaps, or half-built lots.

Reply with ONLY a JSON object, no other text:
{"photoreal": <1-10>, "utopia": <1-10>, "finish": <1-10>,
 "problems": ["<top problem in plain words>", "<second>", "<third, optional>"]}
List at most three problems, worst first, each naming the visible flaw and
where it is in the frame."""

PASS_MARK = 7


def fail(msg):
    print("shot_grade: error: " + msg, file=sys.stderr)
    return 2


def find_repo_root(start):
    cur = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(cur, "WurkitOffice.uproject")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def run_git(args, cwd):
    try:
        out = subprocess.run(
            ["git"] + args, cwd=cwd, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=60, check=False,
            universal_newlines=True)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip()


def list_local_dates(shots_root):
    found = []
    if os.path.isdir(shots_root):
        for name in os.listdir(shots_root):
            if DATE_RE.match(name) and os.path.isfile(
                    os.path.join(shots_root, name, "index.json")):
                found.append(name)
    return sorted(found)


def load_local_index(shots_root, date):
    path = os.path.join(shots_root, date, "index.json")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return path, data


def load_branch_index(repo_root, date):
    branch = "origin/shots/" + date
    rel = "unreal/Shots/%s/index.json" % date
    blob = run_git(["show", "%s:%s" % (branch, rel)], repo_root)
    if blob is None:
        return None, None
    try:
        data = json.loads(blob)
    except ValueError:
        return None, None
    return branch + ":" + rel, data


def materialize_branch_images(repo_root, date, entries, tmpdir):
    """git-show each shot JPEG from the shots branch into tmpdir. Returns the
    entries that resolved to a real file (entry dicts gain _path)."""
    branch = "origin/shots/" + date
    ok = []
    for e in entries:
        rel = "unreal/Shots/%s/%s" % (date, e["file"])
        try:
            out = subprocess.run(
                ["git", "show", "%s:%s" % (branch, rel)], cwd=repo_root,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120,
                check=False)
        except (OSError, subprocess.SubprocessError):
            print("shot_grade: skip %s (git show failed)" % e["file"])
            continue
        if out.returncode != 0 or not out.stdout:
            print("shot_grade: skip %s (not on %s)" % (e["file"], branch))
            continue
        dest = os.path.join(tmpdir, e["file"].replace("/", "_"))
        with open(dest, "wb") as f:
            f.write(out.stdout)
        e["_path"] = dest
        ok.append(e)
    return ok


def normalize_entries(data):
    if isinstance(data, dict):
        raw = data.get("shots", [])
    elif isinstance(data, list):
        raw = data
    else:
        raise ValueError("index.json must be a list or a {\"shots\": [...]} object")
    entries = []
    for i, item in enumerate(raw, 1):
        if not isinstance(item, dict):
            raise ValueError("shot entry %d is not an object" % i)
        fname = item.get("file") or item.get("shot") or item.get("image")
        if not fname:
            raise ValueError("shot entry %d has no file/shot/image field" % i)
        prefixes = item.get("prefixes") or item.get("jobs") or item.get("built_by") or []
        if isinstance(prefixes, str):
            prefixes = [prefixes]
        entries.append({
            "n": item.get("n", i),
            "file": str(fname),
            "district": str(item.get("district") or "unknown"),
            "camera": str(item.get("camera") or item.get("position") or ""),
            "prefixes": [str(p) for p in prefixes],
        })
    return entries


def extract_json(text):
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in model reply: %r" % text[:200])
    return json.loads(text[start:end + 1])


def clamp_score(value):
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ValueError("score is not a number: %r" % (value,))
    return max(1, min(10, n))


def call_gemini(api_key, model, image_bytes, prompt):
    url = ("https://generativelanguage.googleapis.com/v1beta/models/%s"
           ":generateContent" % model)
    body = {
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": "image/jpeg",
                             "data": base64.b64encode(image_bytes).decode("ascii")}}]}],
        "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "x-goog-api-key": api_key})
    with urllib.request.urlopen(req, timeout=180) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    try:
        text = payload["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError):
        raise ValueError("unexpected Gemini reply: %s" % json.dumps(payload)[:300])
    return text


def call_openai(api_key, base_url, model, image_bytes, prompt):
    url = base_url.rstrip("/") + "/chat/completions"
    body = {
        "model": model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {
                "url": "data:image/jpeg;base64," + base64.b64encode(image_bytes).decode("ascii")}}]}],
    }
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + api_key})
    with urllib.request.urlopen(req, timeout=180) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    try:
        text = payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise ValueError("unexpected chat reply: %s" % json.dumps(payload)[:300])
    return text


def pick_provider(args):
    provider = (args.provider or os.environ.get("SHOT_GRADE_PROVIDER") or "auto").lower()
    gem_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    oai_key = os.environ.get("OPENAI_API_KEY")
    if provider == "auto":
        if gem_key:
            provider = "gemini"
        elif oai_key:
            provider = "openai"
        else:
            return None, "no key: set GEMINI_API_KEY (or GOOGLE_API_KEY) or OPENAI_API_KEY"
    if provider == "gemini":
        if not gem_key:
            return None, "provider gemini needs GEMINI_API_KEY or GOOGLE_API_KEY"
        model = os.environ.get("SHOT_GRADE_MODEL") or "gemini-2.0-flash"
        return ("gemini", gem_key, model), None
    if provider == "openai":
        if not oai_key:
            return None, "provider openai needs OPENAI_API_KEY"
        base = (os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
        model = os.environ.get("SHOT_GRADE_MODEL") or "gpt-4o-mini"
        return ("openai", oai_key, base, model), None
    return None, "unknown provider %r (want auto|gemini|openai)" % provider


def grade_one(provider, image_path, district, shot_file):
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    prompt = ("District: %s. Shot: %s.\n\n%s" % (district, shot_file, RUBRIC))
    last = None
    for _attempt in range(2):
        try:
            if provider[0] == "gemini":
                _kind, key, model = provider
                text = call_gemini(key, model, image_bytes, prompt)
            else:
                _kind, key, base, model = provider
                text = call_openai(key, base, model, image_bytes, prompt)
            data = extract_json(text)
            scores = {k: clamp_score(data[k]) for k in ("photoreal", "utopia", "finish")}
            problems = [str(p) for p in (data.get("problems") or [])][:3]
            if not problems and any(scores[k] < PASS_MARK for k in scores):
                raise ValueError("model failed the shot but named no problems")
            return scores, problems
        except Exception as e:  # noqa: BLE001 - one retry, then the shot is unscored
            last = e
    raise last


def append_grades_md(grades_path, date, results):
    """One line per under-mark shot: date, file, scores, problems, prefixes.
    Re-runs are idempotent: a (date, file) line already present is skipped."""
    new_file = not os.path.exists(grades_path)
    have = ""
    if not new_file:
        with open(grades_path, "r", encoding="utf-8") as f:
            have = f.read()
    fresh = [r for r in results
             if ("%s | %s |" % (date, r["file"])) not in have]
    skipped = len(results) - len(fresh)
    with open(grades_path, "a", encoding="utf-8") as f:
        if new_file:
            f.write("# Shot grades\n\n")
            f.write("One line per shot under the pass mark (7 on photoreal, "
                    "utopia and finish), written by unreal/Tools/shot_grade.py.\n")
        if fresh:
            f.write("\n## %s\n" % date)
        for r in fresh:
            probs = "; ".join(r["problems"][:3])
            prefs = ", ".join(r["prefixes"]) if r["prefixes"] else "none listed"
            f.write("- %s | %s | photoreal %d, utopia %d, finish %d | %s | prefixes: %s\n"
                    % (date, r["file"], r["scores"]["photoreal"],
                       r["scores"]["utopia"], r["scores"]["finish"], probs, prefs))
    return fresh, skipped


def next_swarm_number(swarm_path):
    top = 0
    with open(swarm_path, "r", encoding="utf-8") as f:
        for line in f:
            m = SWARM_ROW_RE.match(line)
            if m:
                top = max(top, int(m.group(1)))
    if top == 0:
        raise ValueError("no numbered SWARM rows found in %s" % swarm_path)
    return top


def shot_job_id(district, n, date):
    return "cl_shot_%s_%s_%s" % (
        re.sub(r"[^a-z0-9]+", "", district.lower()) or "unknown",
        re.sub(r"[^a-z0-9]+", "", str(n).lower()), date)


def append_swarm_rows(swarm_path, date, failures):
    """New rows after the highest-numbered row (highest number, not file end:
    the table's tail rows are out of numeric order). Re-runs are idempotent:
    a job id already present is skipped."""
    start = next_swarm_number(swarm_path)
    with open(swarm_path, "r", encoding="utf-8") as f:
        text = f.read()
    lines = text.splitlines(keepends=True)
    anchor = None
    for i, line in enumerate(lines):
        m = SWARM_ROW_RE.match(line)
        if m and int(m.group(1)) == start:
            anchor = i
    if anchor is None:
        raise ValueError("SWARM row %d not found" % start)
    new_lines = []
    skipped = 0
    for r in failures:
        job_id = shot_job_id(r["district"], r["n"], date)
        if "`%s`" % job_id in text:
            skipped += 1
            continue
        num = start + len(new_lines) + 1
        what = r["problems"][0][:140] if r["problems"] else "under the pass mark"
        new_lines.append(
            "| %d | `%s` | %s (shot %s) | `cs%dx_` | `City/Cleanup/Shots` |  | open |\n"
            % (num, job_id, what, r["file"], num))
    lines[anchor + 1:anchor + 1] = new_lines
    with open(swarm_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
    if new_lines:
        first = start + 1
        return first, first + len(new_lines) - 1, skipped
    return None, None, skipped


def pr_commands(date, grades_rel, swarm_rel="unreal/Jobs/SWARM.md"):
    branch = "shots/grade-" + date
    title = "Shot grades %s (job 326)" % date
    body = ("Grading of the %s fixed-camera shots: SHOT_GRADES.md lines plus "
            "one cleanup row per shot under the pass mark. No level change."
            % date)
    return [
        "git checkout -b %s" % branch,
        "git add %s %s" % (grades_rel, swarm_rel),
        "git commit -m \"shot_grade: grades %s (job 326)\"" % date,
        "git push origin %s" % branch,
        "gh pr create --title \"%s\" --body \"%s\"" % (title, body),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Grade fixed camera shots (job 326) and file cleanup rows.")
    ap.add_argument("--date", help="shots date YYYY-MM-DD (default: newest)")
    ap.add_argument("--shots-root", help="shots dir (default unreal/Shots under the checkout)")
    ap.add_argument("--index", help="index.json path (skips date/branch lookup)")
    ap.add_argument("--limit", type=int, default=0, help="grade at most N shots (0 = all)")
    ap.add_argument("--provider", choices=["auto", "gemini", "openai"])
    ap.add_argument("--dry-run", action="store_true",
                    help="list what would be graded; no network, no writes")
    ap.add_argument("--swarm-path", help="SWARM.md path (default unreal/Jobs/SWARM.md)")
    ap.add_argument("--grades-path", help="SHOT_GRADES.md path (default unreal/Jobs/SHOT_GRADES.md)")
    ap.add_argument("--open-pr", action="store_true",
                    help="commit both files on a branch and open the PR with gh")
    args = ap.parse_args(argv)

    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = find_repo_root(here) or os.path.abspath(os.path.join(here, "..", ".."))
    unreal_dir = os.path.join(repo_root, "unreal")
    shots_root = args.shots_root or os.path.join(unreal_dir, "Shots")
    swarm_path = args.swarm_path or os.path.join(unreal_dir, "Jobs", "SWARM.md")
    grades_path = args.grades_path or os.path.join(unreal_dir, "Jobs", "SHOT_GRADES.md")

    tmpdir = None
    if args.index:
        with open(args.index, "r", encoding="utf-8") as f:
            index_data = json.load(f)
        index_path, data = args.index, index_data
        date = args.date or datetime.date.today().isoformat()
        local_dir = os.path.dirname(os.path.abspath(args.index))
    else:
        date = args.date
        if not date:
            dates = list_local_dates(shots_root)
            if dates:
                date = dates[-1]
            else:
                branches = run_git(["branch", "-r", "--list", "origin/shots/*"], repo_root)
                names = re.findall(r"origin/shots/(\d{4}-\d{2}-\d{2})", branches or "")
                if not names:
                    return fail("no local %s/<date>/index.json and no origin/shots/* branch "
                                "(job 325 has not handed in yet)" % shots_root)
                date = sorted(names)[-1]
        else:
            if not DATE_RE.match(date):
                return fail("bad --date %r (want YYYY-MM-DD)" % date)
        local_dir = os.path.join(shots_root, date)
        if os.path.isfile(os.path.join(local_dir, "index.json")):
            index_path, data = load_local_index(shots_root, date)
        else:
            index_path, data = load_branch_index(repo_root, date)
            if data is None:
                return fail("no index.json locally at %s and not on origin/shots/%s"
                            % (os.path.join(local_dir, "index.json"), date))
    try:
        entries = normalize_entries(data)
    except ValueError as e:
        return fail("bad index %s: %s" % (index_path, e))
    if args.limit > 0:
        entries = entries[:args.limit]
    print("shot_grade: %d shots from %s (%s)" % (len(entries), date, index_path))
    if not entries:
        print("shot_grade: nothing to grade.")
        return 0

    if args.dry_run:
        for e in entries:
            print("  would grade %s district=%s prefixes=%s"
                  % (e["file"], e["district"], ",".join(e["prefixes"]) or "-"))
        print("dry run: no network, no writes.")
        return 0

    provider, err = pick_provider(args)
    if provider is None:
        return fail(err + "; keys come from your own environment, never the repo")

    # Resolve JPEG bytes: next to a local index, else materialize from branch.
    if args.index or os.path.isfile(os.path.join(local_dir, entries[0]["file"])):
        for e in entries:
            p = os.path.join(local_dir, e["file"])
            if not os.path.isfile(p):
                print("shot_grade: skip %s (missing file %s)" % (e["file"], p))
                continue
            e["_path"] = p
    else:
        tmpdir = tempfile.mkdtemp(prefix="shot_grade_")
        entries = materialize_branch_images(repo_root, date, entries, tmpdir)
    entries = [e for e in entries if e.get("_path")]
    if not entries:
        return fail("no shot JPEGs resolved for %s" % date)

    failures, unscored = [], []
    for e in entries:
        try:
            scores, problems = grade_one(provider, e["_path"], e["district"], e["file"])
        except Exception:  # noqa: BLE001 - one bad shot must not lose the batch
            print("shot_grade: UNSCORED %s" % e["file"])
            traceback.print_exc()
            unscored.append(e["file"])
            continue
        r = {"file": e["file"], "n": e["n"], "district": e["district"],
             "prefixes": e["prefixes"], "scores": scores, "problems": problems}
        under = [k for k in ("photoreal", "utopia", "finish") if scores[k] < PASS_MARK]
        status = "FAIL(%s)" % ",".join(under) if under else "pass"
        print("shot_grade: %s %s P%d/U%d/F%d" % (
            status, e["file"], scores["photoreal"], scores["utopia"], scores["finish"]))
        if under:
            failures.append(r)

    if failures:
        fresh, dup = append_grades_md(grades_path, date, failures)
        first, last, dup_rows = append_swarm_rows(swarm_path, date, failures)
        if fresh:
            print("shot_grade: wrote %d SHOT_GRADES.md lines" % len(fresh))
        if first is not None:
            print("shot_grade: SWARM rows %d-%d" % (first, last))
        if dup or dup_rows:
            print("shot_grade: skipped %d duplicate grade lines, %d duplicate SWARM rows"
                  % (dup, dup_rows))
        if not fresh and first is None:
            print("shot_grade: all failures already recorded; nothing new written.")
    else:
        print("shot_grade: every shot passed; nothing written.")
    if unscored:
        print("shot_grade: unscored (%d): %s" % (len(unscored), ", ".join(unscored)))

    cmds = pr_commands(date, os.path.relpath(grades_path, repo_root))
    if failures and args.open_pr:
        for c in cmds:
            print("+ " + c)
            out = subprocess.run(c, cwd=repo_root, shell=True, timeout=120)
            if out.returncode != 0:
                return fail("command failed: " + c)
    elif failures:
        print("shot_grade: to open the PR with both files:")
        for c in cmds:
            print("  " + c)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
