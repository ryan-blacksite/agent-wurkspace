// Helpers that read the committed (index) blobs, so results are the same on CI (pointers) and on a dev machine with LFS files checked out.
import { execFileSync } from "node:child_process";

export function trackedBlobs() {
  const out = execFileSync("git", ["ls-files", "-s", "-z"], { encoding: "utf8", maxBuffer: 256 * 1024 * 1024 });
  return out
    .split("\0")
    .filter(Boolean)
    .map((line) => {
      const m = /^(\d+) ([0-9a-f]+) \d+\t(.*)$/s.exec(line);
      const oid = m[2];
      const size = Number(execFileSync("git", ["cat-file", "-s", oid], { encoding: "utf8" }));
      return { path: m[3], oid, size };
    })
    .filter((b) => b.size >= 0);
}

export function blobText(oid) {
  return execFileSync("git", ["cat-file", "blob", oid], { encoding: "utf8", maxBuffer: 256 * 1024 * 1024 });
}
