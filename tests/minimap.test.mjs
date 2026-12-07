// Purpose: keeps the minimap honest without Unreal on this machine: checks the fixture against the
// live-state contract, and checks the plugin's files are shaped the way the repo expects.
// Owns: contract conformance of unreal/Content/Minimap/fixtures/floor_collection.json and static
// checks on unreal/Plugins/WurkitMinimap (manifest, file headers, file length).
// Notes: no schema library is installed, so the rules this file enforces are the ones the map
// depends on (enums, actor names, floor ranges, closed objects). It runs on Linux CI too.

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { dirname, resolve, join } from "node:path";
import { fileURLToPath } from "node:url";

const repoRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const schemaPath = join(repoRoot, "contract", "office-state.schema.json");
const fixturePath = join(repoRoot, "unreal", "Content", "Minimap", "fixtures", "floor_collection.json");
const pluginRoot = join(repoRoot, "unreal", "Plugins", "WurkitMinimap");

const schema = JSON.parse(readFileSync(schemaPath, "utf8"));
const fixture = JSON.parse(readFileSync(fixturePath, "utf8"));
const defs = schema.$defs;

const statusValues = defs.office.properties.status.enum;
const locationValues = defs.location.properties.kind.enum;
const roomKindValues = defs.room.properties.kind.enum;
const floorMin = defs.floor.properties.floor.minimum;
const floorMax = defs.floor.properties.floor.maximum;

const keysOf = (object) => Object.keys(object.properties ?? {});

function assertClosedObject(object, definition, where) {
  const allowed = keysOf(definition);
  for (const key of Object.keys(object)) {
    assert.ok(allowed.includes(key), `${where}.${key} is not in the contract`);
  }
  for (const key of definition.required ?? []) {
    assert.ok(key in object, `${where}.${key} is required by the contract`);
  }
}

function assertActorName(value, prefix, where) {
  assert.equal(typeof value, "string", `${where} must be a string`);
  assert.match(value, new RegExp(`^${prefix}.+$`), `${where} must look like ${prefix}<id>`);
}

test("fixture is a floor collection inside the contract's limits", () => {
  assert.deepEqual(Object.keys(fixture), ["floors"], "the fixture should be a floor collection");
  assert.ok(Array.isArray(fixture.floors));
  assert.ok(fixture.floors.length >= 1 && fixture.floors.length <= 5, "1 to 5 floors");
  const floors = fixture.floors.map((floor) => floor.floor);
  assert.equal(new Set(floors).size, floors.length, "each floor appears once");
});

test("every office matches the live-state contract", () => {
  const agentIds = new Set();
  for (const floor of fixture.floors) {
    assert.ok(floor.floor >= floorMin && floor.floor <= floorMax, `floor ${floor.floor} is in range`);
    for (const office of floor.offices) {
      const where = `${office.agent_id ?? "office"}`;
      assertClosedObject(office, defs.office, where);
      assert.ok(statusValues.includes(office.status), `${where}.status ${office.status} is not allowed`);
      assert.equal(typeof office.lit, "boolean", `${where}.lit must be true or false`);
      assert.equal(office.floor, floor.floor, `${where}.floor must match the floor it sits in`);
      assert.ok(office.floor >= floorMin && office.floor <= floorMax, `${where}.floor is in range`);
      assert.ok(Number.isInteger(office.unread_mail) && office.unread_mail >= 0, `${where}.unread_mail`);
      assert.ok(locationValues.includes(office.location.kind), `${where}.location.kind`);
      assertClosedObject(office.location, defs.location, `${where}.location`);
      if (office.current_task !== null) {
        assertClosedObject(office.current_task, defs.currentTask, `${where}.current_task`);
      }
      assertActorName(office.actor_names.office, "office_", `${where}.actor_names.office`);
      assertActorName(office.actor_names.light, "light_", `${where}.actor_names.light`);
      assertActorName(office.actor_names.person, "person_", `${where}.actor_names.person`);
      assert.equal(office.actor_names.office, `office_${office.agent_id}`, `${where} actor name uses agent_id`);

      const inRoom = office.location.kind === "meeting_room" || office.location.kind === "lounge";
      if (inRoom) {
        assert.equal(typeof office.location.location_id, "string", `${where} in a room needs a room id`);
      } else {
        assert.equal(office.location.location_id, null, `${where} outside a room has a null room id`);
      }
      assert.ok(!agentIds.has(office.agent_id), `agent_id ${office.agent_id} appears twice`);
      agentIds.add(office.agent_id);
    }
  }
});

test("every room matches the contract and every room reference resolves", () => {
  const roomIds = new Set();
  for (const floor of fixture.floors) {
    for (const room of floor.rooms) {
      assertClosedObject(room, defs.room, `room ${room.id}`);
      assert.ok(roomKindValues.includes(room.kind), `room ${room.id} kind`);
      assert.equal(room.floor, floor.floor, `room ${room.id} floor matches its floor`);
      if (room.actor_name !== undefined) {
        assertActorName(room.actor_name, "room_", `room ${room.id} actor_name`);
      }
      assert.ok(!roomIds.has(room.id), `room id ${room.id} appears twice`);
      roomIds.add(room.id);
    }
  }
  for (const floor of fixture.floors) {
    for (const office of floor.offices) {
      const locationId = office.location.location_id;
      if (locationId !== null) {
        assert.ok(roomIds.has(locationId), `${office.agent_id} points at missing room ${locationId}`);
      }
    }
  }
});

test("fixture covers the seed team, lit rule and one stale heartbeat", () => {
  const offices = fixture.floors.flatMap((floor) => floor.offices);
  const ids = new Set(offices.map((office) => office.agent_id));
  for (const agent of schema["x-seed"].agents) {
    assert.ok(ids.has(agent.toLowerCase()), `seed agent ${agent} is missing from the fixture`);
  }
  assert.ok(ids.has("ryan"), "Ryan's corner office is in the fixture");

  for (const office of offices) {
    if (!office.lit) continue;
    assert.notEqual(office.last_seen, null, `${office.agent_id} is lit with no heartbeat`);
  }
  const stale = offices.filter((office) => office.last_seen !== null && !office.lit);
  assert.ok(stale.length >= 1, "the fixture should include a stale heartbeat (lit false, last_seen set)");
  for (const office of offices) {
    if (office.last_seen === null) {
      assert.equal(office.lit, false, `${office.agent_id} has no heartbeat but is lit`);
    }
  }
});

test("Codex P2 fixes: jumps use camera floor, geometry dirty refreshes, room floor parse", () => {
  const navigationPath = join(
    pluginRoot,
    "Source",
    "WurkitMinimap",
    "Private",
    "WurkitMinimapSubsystemNavigation.cpp"
  );
  const jsonPath = join(pluginRoot, "Source", "WurkitMinimap", "Private", "WurkitMinimapJson.cpp");
  const widgetPath = join(pluginRoot, "Source", "WurkitMinimap", "Private", "WurkitMinimapWidget.cpp");
  const navigation = readFileSync(navigationPath, "utf8");
  const jsonSource = readFileSync(jsonPath, "utf8");
  const widgetSource = readFileSync(widgetPath, "utf8");

  assert.match(
    navigation,
    /MarkGeometryDirty\(\)[\s\S]*OnStateChanged\.Broadcast\(\)/,
    "geometry dirty must invalidate the widget view"
  );
  assert.match(navigation, /Request\.FromFloor = CameraFloor;/, "jumps must start from the camera floor");
  assert.doesNotMatch(navigation, /Request\.FromFloor = CurrentFloor;/, "preview floor must not replace camera floor");
  assert.match(jsonSource, /HasField\(TEXT\("floor"\)\)[\s\S]*ReadInt\(RoomObject, TEXT\("floor"\)/, "standalone rooms must read optional floor");
  assert.match(widgetSource, /Subscribe\(Minimap\);[\s\S]*bViewDirty = true;/, "reopen must resubscribe and invalidate");
  assert.match(widgetSource, /UpdateCameraMarker\(\)/, "camera marker must update outside full layout rebuilds");
});

test("plugin manifest and module agree, and every source file has a header comment", () => {
  const upluginPath = join(pluginRoot, "WurkitMinimap.uplugin");
  const buildPath = join(pluginRoot, "Source", "WurkitMinimap", "WurkitMinimap.Build.cs");
  assert.ok(existsSync(upluginPath), "WurkitMinimap.uplugin is missing");
  assert.ok(existsSync(buildPath), "WurkitMinimap.Build.cs is missing");

  const uplugin = JSON.parse(readFileSync(upluginPath, "utf8"));
  assert.ok(Array.isArray(uplugin.Modules) && uplugin.Modules.length === 1, "one runtime module");
  assert.equal(uplugin.Modules[0].Name, "WurkitMinimap");
  assert.equal(uplugin.Modules[0].Type, "Runtime");

  const buildSource = readFileSync(buildPath, "utf8");
  assert.match(buildSource, /public class WurkitMinimap\b/, "the Build.cs class name matches the module");

  const sourceFiles = [
    "Public/WurkitMinimapTypes.h",
    "Public/WurkitMinimapJson.h",
    "Public/WurkitMinimapProjection.h",
    "Public/WurkitMinimapSubsystem.h",
    "Public/WurkitMinimapWidget.h",
    "Public/WurkitMinimapPainter.h",
    "Private/WurkitMinimapJson.cpp",
    "Private/WurkitMinimapJsonFields.h",
    "Private/WurkitMinimapJsonFields.cpp",
    "Private/WurkitMinimapJsonFields.h",
    "Private/WurkitMinimapLog.h",
    "Private/WurkitMinimapSubsystem.cpp",
    "Private/WurkitMinimapSubsystemNavigation.cpp",
    "Private/WurkitMinimapWidget.cpp",
    "Private/WurkitMinimapWidgetLayout.cpp",
    "Private/WurkitMinimapPainter.cpp"
  ].map((relative) => join("Source", "WurkitMinimap", relative));

  for (const relative of [...sourceFiles, join("Source", "WurkitMinimap", "WurkitMinimap.Build.cs")]) {
    const fullPath = join(pluginRoot, relative);
    assert.ok(existsSync(fullPath), `${relative} is missing`);
    const text = readFileSync(fullPath, "utf8");
    assert.ok(text.startsWith("//"), `${relative} needs a header comment (CONVENTIONS CS-1)`);
    const lines = text.split("\n").length;
    assert.ok(lines <= 500, `${relative} is ${lines} lines; the hard limit is 500 (CS-15)`);
  }
});
