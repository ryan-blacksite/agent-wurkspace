# Wurkit Live Feed (AWK-17)

Lights each office from the Office Service. Bridget's plugin; Max's minimap gets the same data.

- Reads `GET /v1/floor` every 2 seconds and sets every `light_<agent_id>` by the contract's light rule:
  working full, idle dim, waiting a warm desk lamp, offline dark. An office that isn't `lit`
  (no heartbeat in 5 minutes) is dark whatever its status says. The rule is in `WurkitOfficeLighting.h`.
- Why it polls and doesn't hold `GET /v1/stream` open: an office going dark is a heartbeat ageing past
  5 minutes, which sends no stream event. Polling the local service catches both.
- Service address: `-WurkitService=http://host:port` on the command line, else `WURKIT_OFFICE_URL`,
  else `http://127.0.0.1:3000` (the service's default port).
- If the service is down or the level is missing a light, it says so once in the log and on `OnProblem`,
  and the lights keep their last state.
- When Max's `WurkitMinimap` plugin is loaded, each good read goes to its `ApplyFloorCollectionJson` too.
  Neither plugin needs the other to build.

## Setup on the PC (once)
1. Open WurkitOffice. This is the first C++ in the project, so Unreal asks to build the plugin modules; it needs Visual Studio with the C++ game workload.
2. Run `py "Scripts/tag_contract_actors.py"` so the lights can be found by tag and are Movable.
3. Start the service (`node service/src/server.ts`), press Play, and send a heartbeat with a status
   (offices start `offline`, which stays dark):
   `curl -X POST localhost:3000/v1/heartbeat -H "content-type: application/json" -d "{\"agent_id\":\"kori\",\"status\":\"working\"}"`.
   Kori's office should light within 2 seconds, and go dark 5 minutes after the last heartbeat.
   Watchers should send `status` (`working`, `idle`, `waiting` or `offline`) with every heartbeat; one without it keeps the last status.
