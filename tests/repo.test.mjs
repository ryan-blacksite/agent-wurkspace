import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { blobText, trackedBlobs } from "../scripts/git-blobs.mjs";

const blobs = trackedBlobs();
const tracked = blobs.map((b) => b.path);

test("required folders exist", () => {
  for (const d of ["contract", "service", "unreal", "blender", "tests"]) {
    assert.ok(existsSync(d), `${d}/ is missing`);
  }
});

test("every contract/*.json parses", () => {
  for (const b of blobs.filter((x) => /^contract\/.*\.json$/.test(x.path))) {
    assert.doesNotThrow(() => JSON.parse(blobText(b.oid)), b.path);
  }
});

test("no big file is committed outside Git LFS (5 MiB limit)", () => {
  const limit = 5 * 1024 * 1024;
  for (const { path, size } of blobs) {
    assert.ok(size <= limit, `${path} is ${size} bytes. Track it with Git LFS (.gitattributes) or keep it out of the repo.`);
  }
});

test("no packaged build output is committed", () => {
  const bad = tracked.filter((p) => /(^|\/)(Packaged|Binaries|Intermediate|Saved|DerivedDataCache)\//.test(p));
  assert.deepEqual(bad, [], "packaged/generated Unreal output belongs in GitHub Releases, see docs/BUILDS.md");
});
