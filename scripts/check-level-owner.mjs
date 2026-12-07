// One owner for the Floor 1 level (Ryan, Dec 7): only the PC Claude session edits the level file, its
// World Partition actors and its materials. It pushes from branches named bridget/pc-*. Every other
// agent sends level changes as editor Python scripts in unreal/Scripts/, which the PC session runs.
import { execFileSync } from "node:child_process";

export const LEVEL_PATHS = [
  "unreal/Content/Maps/",
  "unreal/Content/__ExternalActors__/",
  "unreal/Content/__ExternalObjects__/",
  "unreal/Content/Materials/",
];
export const OWNER_BRANCH = /^bridget\/pc-/;

export function levelViolations(branch, files) {
  if (OWNER_BRANCH.test(branch)) return [];
  return files.filter((f) => LEVEL_PATHS.some((p) => f.startsWith(p)));
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].replace(/\\/g, "/").split("/").pop())) {
  const branch = process.env.GITHUB_HEAD_REF ?? "";
  if (!branch) {
    console.log("level owner: not a pull request, nothing to check");
  } else {
    const base = process.env.GITHUB_BASE_REF || "main";
    const files = execFileSync("git", ["diff", "--name-only", `origin/${base}...HEAD`], { encoding: "utf8" })
      .split("\n").filter(Boolean);
    const bad = levelViolations(branch, files);
    if (bad.length) {
      console.error(`level owner: ${branch} changes the Floor 1 level, which only the PC session (bridget/pc-* branches) may edit.`);
      console.error("Send the change as a Python script in unreal/Scripts/ instead. Files:");
      for (const f of bad.slice(0, 20)) console.error(`  ${f}`);
      process.exit(1);
    }
    console.log(`level owner: ok (${files.length} files, none in the level)`);
  }
}
