// Swarm hand-in gate (Dec 12). The city jobs were rewritten in #182/#183. Workers who claimed before
// that may build the old version, and job 50 was replaced by the River Walk (jobs 54-59). This check
// stops those hand-ins in CI so they never reach the PC session.
import { execFileSync } from "node:child_process";

// Jobs that no longer exist. Their branches always fail.
export const RETIRED = { bayx_mid_park: "job 50 was replaced by the River Walk (jobs 54-59); do not build on its ground" };
// Jobs whose text changed on Dec 12. A hand-in must be built on a main that has the new text.
export const DEC12_TEXT = "1f1a2b1150447c6749c8340cb690033e601ef24a"; // #183 merge, the current job text
export const REWRITTEN = ["city_outskirts", "out_north", "out_south", "out_west", "city_marina",
  "bayx_east_streets", "bayx_north_streets", "out_roads"];
// District jobs must build from the shared theme plan.
export const NEEDS_DISTRICT_PLAN = ["out_north", "out_south", "out_west", "out_northwest", "out_southwest"];

export function jobOf(branch) {
  const m = /^swarm\/([a-z0-9_]+)$/.exec(branch);
  return m ? m[1] : null;
}

export function swarmProblems({ branch, hasDec12Text, scripts }) {
  const job = jobOf(branch);
  if (!job) return [];
  const out = [];
  if (RETIRED[job]) out.push(`${job}: ${RETIRED[job]}.`);
  if (REWRITTEN.includes(job) && !hasDec12Text)
    out.push(`${job}: built on main from before the Dec 12 job text. Merge main, read unreal/Jobs/SWARM.md again, and rebuild to it.`);
  if (NEEDS_DISTRICT_PLAN.includes(job) && scripts.length && !scripts.some((s) => /\bdistrict_plan\b/.test(s.text)))
    out.push(`${job}: district jobs build from district_plan.THEMES and theme_blocks(); no script here uses district_plan.`);
  return out;
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].replace(/\\/g, "/").split("/").pop())) {
  const branch = process.env.GITHUB_HEAD_REF ?? "";
  if (!jobOf(branch)) {
    console.log("swarm jobs: not a swarm hand-in, nothing to check");
  } else {
    const base = process.env.GITHUB_BASE_REF || "main";
    const git = (args) => execFileSync("git", args, { encoding: "utf8" });
    // On pull_request, HEAD is GitHub's synthetic merge with main, which always has the new text.
    // Ask about the worker's own head commit instead.
    const head = process.env.PR_HEAD_SHA || "HEAD";
    let hasDec12Text = true;
    try { git(["merge-base", "--is-ancestor", DEC12_TEXT, head]); } catch { hasDec12Text = false; }
    const scripts = git(["diff", "--name-only", "--diff-filter=AM", `origin/${base}...HEAD`]).split("\n")
      .filter((f) => f.startsWith("unreal/Scripts/") && f.endsWith(".py"))
      .map((f) => ({ file: f, text: git(["show", `HEAD:${f}`]) }));
    const bad = swarmProblems({ branch, hasDec12Text, scripts });
    if (bad.length) {
      for (const b of bad) console.error(`swarm jobs: ${b}`);
      process.exit(1);
    }
    console.log(`swarm jobs: ok (${branch}, ${scripts.length} scripts)`);
  }
}
