import { test } from "node:test";
import assert from "node:assert/strict";
import { SERVICE_NAME } from "../src/version.ts";

test("service placeholder loads", () => {
  assert.equal(SERVICE_NAME, "agent-wurkspace-office-service");
});
