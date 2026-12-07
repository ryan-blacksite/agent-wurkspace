import { spawn, execFileSync } from "node:child_process";
import { createServer } from "node:net";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { DatabaseSync } from "node:sqlite";
import { conforms } from "./schema-check.mjs";

const { fetch, AbortSignal, setTimeout, clearTimeout, TextDecoder } = globalThis;
const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, "../..");
const fixture = JSON.parse(readFileSync(join(here, "fixtures/office-service.json"), "utf8"));
const args = new Map(process.argv.slice(2).map((arg) => { const [key, ...value] = arg.replace(/^--/, "").split("="); return [key, value.join("=")]; }));
const candidateRef = args.get("candidate") ?? "HEAD";
const outputPath = args.get("output");
const git = (...values) => execFileSync("git", values, { cwd: repo, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
const baselineCommit = fixture.baselineCommit;
const candidateCommit = git("rev-parse", "--verify", candidateRef);
const tempRoot = mkdtempSync(join(repo, ".tmp-office-evaluator-"));
const worktrees = { baseline: join(tempRoot, "baseline"), candidate: join(tempRoot, "candidate") };
const addedWorktrees = new Set();

function addWorktree(path, ref) { git("worktree", "add", "--detach", path, ref); addedWorktrees.add(path); }
async function availablePort() {
  const listener = createServer();
  await new Promise((resolveListen, reject) => listener.once("error", reject).listen(0, "127.0.0.1", resolveListen));
  const port = listener.address().port;
  await new Promise((resolveClose, reject) => listener.close((error) => error ? reject(error) : resolveClose()));
  return port;
}
async function startServer(path, name) {
  const port = await availablePort();
  const child = spawn(process.execPath, ["service/src/server.ts"], {
    cwd: path, env: { ...process.env, PORT: String(port), OFFICE_DB_PATH: join(tempRoot, `${name}.sqlite`) },
    stdio: ["ignore", "pipe", "pipe"],
  });
  let logs = "";
  child.stdout.setEncoding("utf8").on("data", (part) => { logs += part; });
  child.stderr.setEncoding("utf8").on("data", (part) => { logs += part; });
  const base = `http://127.0.0.1:${port}`;
  const deadline = Date.now() + 10_000;
  while (Date.now() < deadline) {
    if (child.exitCode !== null) throw new Error(`${name} service exited: ${logs}`);
    try { const response = await fetch(`${base}/v1/floor`, { signal: AbortSignal.timeout(500) }); if (response.ok) return { child, base }; }
    catch { await new Promise((resolveWait) => setTimeout(resolveWait, 100)); }
  }
  child.kill();
  throw new Error(`${name} service did not become ready: ${logs}`);
}
async function stopServer(server) {
  if (!server || server.child.exitCode !== null) return;
  const exited = new Promise((resolveExit) => server.child.once("exit", resolveExit));
  server.child.kill("SIGTERM");
  const stopped = await Promise.race([
    exited.then(() => true),
    new Promise((resolveWait) => setTimeout(() => resolveWait(false), 2000)),
  ]);
  if (!stopped) {
    server.child.kill("SIGKILL");
    await exited;
  }
}
async function readStreamUntil(reader, matches, durationMs) {
  let text = "";
  const timer = setTimeout(() => { void reader.cancel(); }, durationMs);
  try {
    while (!matches(text)) {
      const chunk = await reader.read();
      if (chunk.done) break;
      text += new TextDecoder().decode(chunk.value);
    }
  } finally { clearTimeout(timer); }
  return text;
}
function check(result, id, pass, detail) { result.checks.push({ id, pass: Boolean(pass), detail }); }
async function runSuite(name, checkout) {
  const result = { commit: name === "baseline" ? baselineCommit : candidateCommit, checks: [] };
  let server;
  try {
    server = await startServer(checkout, name);
    const schema = JSON.parse(readFileSync(join(checkout, "contract/office-state.schema.json"), "utf8"));
    const allResponse = await fetch(`${server.base}/v1/floor`);
    const all = await allResponse.json();
    check(result, "contract_floor_all", allResponse.ok && conforms(all, schema, schema), "GET /v1/floor conforms to office-state.schema.json");
    const selectedResponse = await fetch(`${server.base}/v1/floor?floor=1`);
    const selected = await selectedResponse.json();
    check(result, "contract_floor_selected", selectedResponse.ok && conforms(selected, schema.$defs.floor, schema), "GET /v1/floor?floor=1 conforms to the floor definition");
    const invalidResponse = await fetch(`${server.base}/v1/floor?floor=6`);
    check(result, "floor_query_rejects_invalid", invalidResponse.status === 400, `invalid floor returned HTTP ${invalidResponse.status}`);
    const actualIds = (selected.offices ?? []).map((office) => office.agent_id).sort();
    const expectedIds = [...fixture.expectedAgentIds].sort();
    check(result, "seed_office_map", JSON.stringify(actualIds) === JSON.stringify(expectedIds), `expected ${expectedIds.length} seed offices; received ${actualIds.length}`);
    const writerIds = fixture.expectedAgentIds.slice(0, fixture.concurrentWriterCount);
    const writers = await Promise.all(writerIds.map((agent_id, index) => fetch(`${server.base}/v1/heartbeat`, {
      method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ agent_id, status: index % 2 ? "idle" : "working" }),
    })));
    const writerPass = writers.every((response) => response.status === 200);
    check(result, "10_writers", writerPass, `${writers.filter((response) => response.status === 200).length}/${writers.length} concurrent heartbeats accepted`);
    const officeMap = (floors) => floors.flatMap((floor) => floor.offices)
      .map((office) => `${office.agent_id}|${office.floor}|${office.role}`).sort();
    const allFloors = all.floors ?? [];
    const shuffledFloors = [...allFloors].reverse().map((floor) => ({
      ...floor, offices: [...floor.offices].reverse(),
    }));
    const actualOfficeMap = officeMap(allFloors);
    const shuffledOfficeMap = officeMap(shuffledFloors);
    check(result, "shuffled_office_map",
      JSON.stringify(actualOfficeMap) === JSON.stringify(shuffledOfficeMap) &&
      actualOfficeMap.length === expectedIds.length &&
      JSON.stringify(actualOfficeMap.map((entry) => entry.split("|")[0]).sort()) === JSON.stringify(expectedIds),
      "office identities and floor/role data are stable when floor and office response order is reversed");
    const mailResults = await Promise.all(Array.from({ length: fixture.concurrentMailCount }, (_, index) => fetch(`${server.base}/v1/mail`, {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ to: "kori", subject: `Evaluator ${index}`, body: "fixture", files: [`${index}.txt`] }),
    })));
    const mailFloor = await (await fetch(`${server.base}/v1/floor?floor=1`)).json();
    const kori = mailFloor.offices?.find((office) => office.agent_id === "kori");
    check(result, "concurrent_sends", mailResults.every((response) => response.status === 201) && kori?.unread_mail === fixture.concurrentMailCount,
      `${mailResults.filter((response) => response.status === 201).length}/${mailResults.length} delivered; unread_mail=${kori?.unread_mail ?? "missing"}`);
    const mailDb = new DatabaseSync(join(tempRoot, `${name}.sqlite`));
    const storedMail = mailDb.prepare("SELECT files FROM mail ORDER BY mail_id").all();
    mailDb.close();
    const storedFiles = storedMail.flatMap((row) => JSON.parse(String(row.files)));
    const expectedFiles = Array.from({ length: fixture.concurrentMailCount }, (_, index) => `${index}.txt`).sort();
    check(result, "concurrent_files", storedMail.length === fixture.concurrentMailCount &&
      JSON.stringify(storedFiles.sort()) === JSON.stringify(expectedFiles),
      `${storedMail.length} mail records stored with ${storedFiles.length} files`);
    const eventResponse = await fetch(`${server.base}/v1/stream`, { headers: { "last-event-id": "0" } });
    const reader = eventResponse.body?.getReader();
    const eventText = reader ? await readStreamUntil(reader, (text) =>
      (text.match(/^id: /gm) ?? []).length >= fixture.concurrentWriterCount + fixture.concurrentMailCount, 2000) : "";
    const replayed = eventText.split("\n\n").map((frame) => frame.split("\n").find((line) => line.startsWith("data: "))?.slice(6)).filter(Boolean).map((data) => JSON.parse(data));
    const streamSchema = schema.$defs.streamEvent;
    const mailDoorbells = replayed.filter((event) => event.type === "mail.delivered");
    const mailDoorbellIds = new Set(mailDoorbells.map((event) => event.data?.mail_id));
    check(result, "mail_doorbells", mailDoorbells.length === fixture.concurrentMailCount &&
      mailDoorbellIds.size === fixture.concurrentMailCount && !mailDoorbellIds.has(undefined),
      `${mailDoorbells.length} mail doorbells with ${mailDoorbellIds.size} unique mail IDs`);
    check(result, "event_replay", replayed.some((event) => event.type === "office.updated") && replayed.every((event) => conforms(event, streamSchema, schema)),
      `${replayed.length} persisted events replayed from Last-Event-ID`);
    const doorbellCursor = Math.max(0, ...eventText.split("\n").filter((line) => line.startsWith("id: ")).map((line) => Number(line.slice(4))));
    const doorbellResponse = await fetch(`${server.base}/v1/stream`, { headers: { "last-event-id": String(doorbellCursor) } });
    await doorbellResponse.body?.cancel();
    const failedDoorbellMail = await fetch(`${server.base}/v1/mail`, { method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ to: "kori", subject: "Doorbell retry", body: "persist while watcher is disconnected" }) });
    const retryResponse = await fetch(`${server.base}/v1/stream`, { headers: { "last-event-id": String(doorbellCursor) } });
    const retryReader = retryResponse.body?.getReader();
    const retryText = retryReader ? await readStreamUntil(retryReader, (text) => text.includes('"type":"mail.delivered"'), 2000) : "";
    const retryEvent = retryText.split("\n\n").map((frame) => frame.split("\n").find((line) => line.startsWith("data: "))?.slice(6)).filter(Boolean)
      .map((data) => JSON.parse(data)).find((event) => event.type === "mail.delivered" && event.data?.mail_id);
    check(result, "transient_doorbell_failure", failedDoorbellMail.status === 201 && Boolean(retryEvent),
      retryEvent ? "mail doorbell was replayed after the watcher disconnected" : `mail response=${failedDoorbellMail.status}; no replayed notification`);
  } catch (error) {
    result.error = error instanceof Error ? error.message : String(error);
    result.checks.push({ id: "harness", pass: false, detail: result.error });
  } finally { await stopServer(server); }
  result.passed = result.checks.filter((item) => item.pass).length;
  result.failed = result.checks.length - result.passed;
  return result;
}

try {
  addWorktree(worktrees.baseline, baselineCommit);
  addWorktree(worktrees.candidate, candidateCommit);
  const baseline = await runSuite("baseline", worktrees.baseline);
  const candidate = await runSuite("candidate", worktrees.candidate);
  const scorecard = {
    baselineCommit, candidateCommit, baseline, candidate,
    reviewerSignoffRequired: true,
    releaseEligible: false,
  };
  const output = `${JSON.stringify(scorecard, null, 2)}\n`;
  if (outputPath) writeFileSync(resolve(outputPath), output, "utf8");
  process.stdout.write(output);
  if (candidate.failed > 0) process.exitCode = 1;
} finally {
  for (const path of addedWorktrees) git("worktree", "remove", "--force", path);
  rmSync(tempRoot, { recursive: true, force: true });
}
