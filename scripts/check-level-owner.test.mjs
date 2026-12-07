import { test } from "node:test";
import assert from "node:assert/strict";
import { levelViolations } from "./check-level-owner.mjs";

test("only bridget/pc-* branches may change the level, its actors or materials", () => {
  const files = ["unreal/Content/Maps/Floor1.umap", "unreal/Content/__ExternalActors__/Maps/Floor1/0/03/X.uasset",
    "unreal/Content/Materials/M_Glass.uasset", "unreal/Scripts/dress_offices.py", "layout/floor1.json"];
  assert.deepEqual(levelViolations("max/floor2-layout", files), files.slice(0, 3));
  assert.deepEqual(levelViolations("bridget/dress-offices", files), files.slice(0, 3));
  assert.deepEqual(levelViolations("bridget/pc-dressed", files), []);
  assert.deepEqual(levelViolations("katrina/x", ["unreal/Scripts/a.py", "blender/katrina/a.glb"]), []);
});
