import { test } from "node:test";
import assert from "node:assert/strict";
import { swarmProblems } from "./check-swarm-jobs.mjs";

const plan = [{ file: "unreal/Scripts/out_north.py", text: "import district_plan\n" }];
const bare = [{ file: "unreal/Scripts/out_north.py", text: "import unreal\n" }];

test("non-swarm branches pass", () => {
  assert.deepEqual(swarmProblems({ branch: "bridget/x", hasDec12Text: false, scripts: bare }), []);
});

test("job 50 always fails", () => {
  assert.equal(swarmProblems({ branch: "swarm/bayx_mid_park", hasDec12Text: true, scripts: [] }).length, 1);
});

test("rewritten jobs fail when built before the Dec 12 text", () => {
  assert.equal(swarmProblems({ branch: "swarm/city_outskirts", hasDec12Text: false, scripts: [] }).length, 1);
  assert.deepEqual(swarmProblems({ branch: "swarm/city_outskirts", hasDec12Text: true, scripts: [] }), []);
});

test("district jobs must use district_plan", () => {
  assert.equal(swarmProblems({ branch: "swarm/out_north", hasDec12Text: true, scripts: bare }).length, 1);
  assert.deepEqual(swarmProblems({ branch: "swarm/out_north", hasDec12Text: true, scripts: plan }), []);
  assert.deepEqual(swarmProblems({ branch: "swarm/out_north", hasDec12Text: true, scripts: [] }), []);
});
