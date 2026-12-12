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
  // Floors 8/9 kit pieces come from the cloud Blender, which can't reach LFS, so they are plain Git (.gitattributes) with a 20 MiB cap each.
  const kitLimit = 20 * 1024 * 1024;
  for (const { path, size } of blobs) {
    const cap = /^kit\/f89\/.*\.glb$/.test(path) ? kitLimit : limit;
    assert.ok(size <= cap, `${path} is ${size} bytes. Track it with Git LFS (.gitattributes) or keep it out of the repo.`);
  }
});

test("no packaged build output is committed", () => {
  const bad = tracked.filter((p) => /(^|\/)(Packaged|Binaries|Intermediate|Saved|DerivedDataCache)\//.test(p));
  assert.deepEqual(bad, [], "packaged/generated Unreal output belongs in GitHub Releases, see docs/BUILDS.md");
});
