import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const schema = JSON.parse(readFileSync("contract/office-state.schema.json", "utf8"));
const lighting = readFileSync("unreal/Plugins/WurkitLiveFeed/Source/WurkitLiveFeed/Public/WurkitOfficeLighting.h", "utf8");

test("the office light rule covers every contract status (AWK-17)", () => {
  const statuses = schema.$defs.office.properties.status.enum;
  for (const s of statuses.filter((x) => x !== "offline")) {
    assert.ok(lighting.includes(`TEXT("${s}")`), `WurkitOfficeLighting.h has no light level for status "${s}"`);
  }
  assert.match(lighting, /if \(!bLit\)\s*\{\s*return Level;/, "an unlit office must be dark whatever its status");
});

test("the live feed reads the contract's floor endpoint", () => {
  const src = readFileSync("unreal/Plugins/WurkitLiveFeed/Source/WurkitLiveFeed/Private/WurkitLiveFeedSubsystem.cpp", "utf8");
  assert.ok(src.includes('TEXT("/v1/floor")'));
  for (const field of ["agent_id", "status", "lit", "offices", "floors"]) {
    assert.ok(src.includes(`TEXT("${field}")`), `the feed doesn't read "${field}"`);
  }
});
