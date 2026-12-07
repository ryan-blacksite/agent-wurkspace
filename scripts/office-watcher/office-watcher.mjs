#!/usr/bin/env node
// Office watcher (AWK-5): wakes local agents from their office instead of their GitHub inbox PR.
// Node 18+, no packages. See scripts/office-watcher/README.md for install steps.
//
//   node office-watcher.mjs new-key <key-file>          make a machine key, print only its SHA-256
//   node office-watcher.mjs check   --config <file>     health, key and one heartbeat per agent
//   node office-watcher.mjs run     --config <file>     the watcher loop (run it under launchd / Task Scheduler)
//   node office-watcher.mjs send    --config <file> --from a --to b --subject "..." [--need "..."] [--machine pc|mac|either] --body-file f
//
// Per agent, the loop: long-polls its office (no model cost while empty), writes each letter to <dir>/inbox/,
// runs the agent's command once per letter, acks it, delivers the agent's reply and any letters it left in
// <dir>/outbox/, and heartbeats (idle every minute, working during a run) so its office lights up.
// A recipient that is not on the office yet also gets the letter on its GitHub inbox PR, through `gh`.
import { spawn } from "node:child_process";
import { createHash, randomBytes } from "node:crypto";
import { chmodSync, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { basename, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HEARTBEAT_MS = 60_000;
const WAIT_SECONDS = 25;

export const expandHome = (p) => (p.startsWith("~/") || p === "~" ? join(homedir(), p.slice(1)) : p);
export const sha256 = (text) => createHash("sha256").update(text).digest("hex");
const titleCase = (id) => id.charAt(0).toUpperCase() + id.slice(1);
const stamp = (d = new Date()) => d.toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z");
const log = (...args) => console.log(new Date().toISOString(), ...args);

export function loadConfig(file) {
  const config = JSON.parse(readFileSync(expandHome(file), "utf8"));
  if (typeof config.office_url !== "string" || !config.office_url.startsWith("https://")) throw new Error("config.office_url must be an https URL");
  if (typeof config.key_file !== "string") throw new Error("config.key_file is required");
  if (!config.agents || typeof config.agents !== "object" || Object.keys(config.agents).length === 0) throw new Error("config.agents is empty");
  for (const [id, agent] of Object.entries(config.agents)) {
    if (!/^[a-z][a-z0-9_-]*$/.test(id)) throw new Error(`bad agent id ${id}`);
    if (typeof agent.dir !== "string") throw new Error(`agents.${id}.dir is required`);
    if (!Array.isArray(agent.run) || agent.run.length === 0 || agent.run.some((a) => typeof a !== "string")) {
      throw new Error(`agents.${id}.run must be a command as an array, like ["opencode","run","{mail_file}"]`);
    }
  }
  return { machine: null, github_repo: "ryan-blacksite/blacksite-comms", ...config };
}

/** A letter in the team's protocol format (PROTOCOL.md). */
export function formatLetter({ sender, recipient, subject, need, machine, body }) {
  const head = [`From: ${titleCase(sender)} → To: ${titleCase(recipient)}`, `Re: ${subject}`, `Need: ${need ?? "no reply"}`];
  if (machine) head.push(`Machine: ${machine}`);
  return `${head.join("\n")}\n\n${body.trim()}\n`;
}

/** Read a letter an agent left in its outbox. Returns null when the header isn't in protocol format. */
export function parseLetter(text) {
  const lines = text.replace(/\r\n/g, "\n").split("\n");
  const head = {};
  let i = 0;
  for (; i < lines.length && lines[i].trim() !== ""; i++) {
    const line = lines[i].trim();
    const route = line.match(/^From:\s*([A-Za-z][\w-]*)\s*(?:→|->)\s*To:\s*([A-Za-z][\w-]*)\s*$/);
    if (route) { head.from = route[1].toLowerCase(); head.to = route[2].toLowerCase(); continue; }
    const field = line.match(/^(Re|Need|Machine):\s*(.*)$/i);
    if (field) head[field[1].toLowerCase()] = field[2].trim();
  }
  const body = lines.slice(i).join("\n").trim();
  if (!head.from || !head.to || !head.re || !body) return null;
  const machine = head.machine ? head.machine.toLowerCase() : null;
  return { from: head.from, to: head.to, subject: head.re, need: head.need || null, machine: ["pc", "mac", "either"].includes(machine) ? machine : null, body };
}

export const wantsReply = (need) => !!need && !/^\s*no reply\b/i.test(need);
export const forThisMachine = (letter, machine) => !letter.machine || letter.machine === "either" || !machine || letter.machine === machine;

export function createClient({ officeUrl, key, fetchImpl = fetch }) {
  const base = officeUrl.replace(/\/+$/, "");
  async function call(method, path, body, timeoutMs = 40_000) {
    const res = await fetchImpl(`${base}${path}`, {
      method,
      headers: { "x-office-key": key, ...(body ? { "content-type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined,
      signal: AbortSignal.timeout(timeoutMs),
    });
    const text = await res.text();
    let value = null;
    try { value = text ? JSON.parse(text) : null; } catch { value = { error: text.slice(0, 200) }; }
    if (!res.ok) throw new Error(`${method} ${path} -> ${res.status} ${value?.error ?? ""}`.trim());
    return value;
  }
  return {
    health: () => call("GET", "/v1/health"),
    heartbeat: (agent, status) => call("POST", "/v1/heartbeat", { agent_id: agent, status }),
    mail: (agent, wait = WAIT_SECONDS, machine = null) =>
      call("GET", `/v1/mail?agent=${encodeURIComponent(agent)}&wait=${wait}${machine ? `&machine=${machine}` : ""}`, null, (wait + 15) * 1000),
    ack: (agent, ids) => call("POST", "/v1/mail/ack", { agent, mail_ids: ids }),
    send: (letter) => call("POST", "/v1/mail", letter),
  };
}

/** Ring a recipient that is not on the office yet: post the letter on its GitHub inbox PR with `gh`. */
export function ringGithub({ repo, inbox, mention, letterText, run = runCommand }) {
  const file = join(tmpdir(), `office-ring-${process.pid}-${Date.now()}.md`);
  writeFileSync(file, mention ? `${mention}\n\n${letterText}` : letterText);
  return run(["gh", "api", `repos/${repo}/issues/${inbox}/comments`, "-F", `body=@${file}`], { timeoutMs: 60_000 });
}

export function runCommand(argv, { cwd, env, timeoutMs } = {}) {
  return new Promise((done) => {
    const child = spawn(argv[0], argv.slice(1), { cwd, env: { ...process.env, ...env }, stdio: ["ignore", "pipe", "pipe"], shell: process.platform === "win32" });
    let stdout = ""; let stderr = "";
    child.stdout.on("data", (d) => { stdout += d; if (stdout.length > 200_000) stdout = stdout.slice(-200_000); });
    child.stderr.on("data", (d) => { stderr += d; if (stderr.length > 50_000) stderr = stderr.slice(-50_000); });
    const timer = timeoutMs ? setTimeout(() => child.kill(), timeoutMs) : null;
    child.on("error", (error) => { if (timer) clearTimeout(timer); done({ code: -1, stdout, stderr: String(error) }); });
    child.on("close", (code) => { if (timer) clearTimeout(timer); done({ code: code ?? -1, stdout, stderr }); });
  });
}

/** Deliver one letter from `from`; if the recipient isn't on the office yet, ring its GitHub inbox too. */
export async function deliver({ client, config, letter, run = runCommand }) {
  const result = await client.send(letter);
  if (result?.github_inbox) {
    const text = formatLetter({ sender: letter.from, recipient: letter.to, subject: letter.subject, need: letter.need, machine: letter.machine, body: letter.body });
    const rang = await ringGithub({ repo: config.github_repo, inbox: result.github_inbox, mention: result.github_mention, letterText: text, run });
    if (rang.code !== 0) log(`ring github inbox #${result.github_inbox} failed: ${rang.stderr.trim().slice(0, 200)}`);
  }
  return result;
}

function sendOutbox({ client, config, agentId, dir, run }) {
  const outbox = join(dir, "outbox");
  if (!existsSync(outbox)) return Promise.resolve(0);
  const files = readdirSync(outbox).filter((f) => f.endsWith(".md")).sort();
  return files.reduce(async (countP, name) => {
    const count = await countP;
    const path = join(outbox, name);
    const letter = parseLetter(readFileSync(path, "utf8"));
    const sent = join(outbox, "sent");
    mkdirSync(sent, { recursive: true });
    if (!letter || letter.from !== agentId) {
      renameSync(path, join(sent, `${name}.refused`));
      log(`${agentId}: outbox ${name} refused (needs a protocol header from ${agentId})`);
      return count;
    }
    try {
      await deliver({ client, config, run, letter: { from: letter.from, to: letter.to, subject: letter.subject, need: letter.need, machine: letter.machine, body: letter.body } });
      renameSync(path, join(sent, name));
      return count + 1;
    } catch (error) {
      log(`${agentId}: outbox ${name} not sent yet: ${error.message}`);
      return count;
    }
  }, Promise.resolve(0));
}

/** Handle one letter: inbox file, run the agent, ack, reply. Exported for tests. */
export async function handleLetter({ client, config, agentId, agent, letter, run = runCommand }) {
  const dir = expandHome(agent.dir);
  const inbox = join(dir, "inbox");
  mkdirSync(inbox, { recursive: true });
  const mailFile = join(inbox, `office-${stamp(new Date(letter.delivered_at))}-${letter.mail_id.slice(0, 8)}.md`);
  writeFileSync(mailFile, formatLetter(letter));
  await client.heartbeat(agentId, "working").catch(() => undefined);
  const argv = agent.run.map((a) => a.replaceAll("{mail_file}", mailFile).replaceAll("{agent}", agentId));
  const result = await run(argv, {
    cwd: dir,
    timeoutMs: (agent.timeout_minutes ?? 30) * 60_000,
    env: { OFFICE_MAIL_FILE: mailFile, OFFICE_AGENT: agentId, OFFICE_FROM: letter.sender, OFFICE_NEED: letter.need ?? "no reply" },
  });
  // Any reply goes to outbox/ before the ack, so a failed send is retried from there and never lost.
  const reply = result.stdout.trim();
  const outLetter = parseLetter(reply);
  let answer = null;
  if (agent.reply_from_stdout && result.code === 0 && reply && wantsReply(letter.need) && !outLetter) {
    const subject = /^(re|fyi):/i.test(letter.subject) ? letter.subject : `Re: ${letter.subject}`;
    answer = { sender: agentId, recipient: letter.sender, subject, need: "no reply", machine: null, body: reply.slice(0, 50_000) };
  } else if (outLetter?.from === agentId) {
    answer = { sender: agentId, recipient: outLetter.to, subject: outLetter.subject, need: outLetter.need, machine: outLetter.machine, body: outLetter.body };
  }
  if (answer) {
    mkdirSync(join(dir, "outbox"), { recursive: true });
    writeFileSync(join(dir, "outbox", `${stamp()}-reply-${letter.mail_id.slice(0, 8)}.md`), formatLetter(answer));
  }
  await client.ack(agentId, [letter.mail_id]);
  if (result.code !== 0) {
    writeFileSync(join(inbox, `office-run-failed-${letter.mail_id.slice(0, 8)}.md`), `Exit ${result.code}\n\n${result.stderr.slice(-4000)}\n`);
    log(`${agentId}: run exited ${result.code} for ${letter.mail_id}`);
  }
  await sendOutbox({ client, config, agentId, dir, run });
  await client.heartbeat(agentId, "idle").catch(() => undefined);
  return { mailFile, code: result.code };
}

// One minute's heartbeat. While a run is under way it also does a zero-wait mail check: a run can outlast the
// 5-minute routing window while the loop waits on it, and that check refreshes last_polled so the agent stays on the
// office. It takes no letter; whatever it returns stays unread for the loop. A standalone `check` never calls this.
export function makeBeat({ client, agentId, machine, isBusy, onError = (e) => log(`${agentId}: heartbeat failed: ${e.message}`) }) {
  return async () => {
    const busy = isBusy();
    await client.heartbeat(agentId, busy ? "working" : "idle").catch(onError);
    if (busy) await client.mail(agentId, 0, machine).catch(() => undefined);
  };
}

async function agentLoop({ client, config, agentId, agent }) {
  const skipped = new Set();
  let busy = false;
  // Every minute, busy or not: a long run must keep its office lit (lit means a heartbeat in the last 5 minutes).
  const machine = config.machine === "pc" || config.machine === "mac" ? config.machine : null;
  const beat = makeBeat({ client, agentId, machine, isBusy: () => busy });

  await beat();
  setInterval(beat, HEARTBEAT_MS);
  for (;;) {
    try {
      const { mail } = await client.mail(agentId, WAIT_SECONDS, machine);
      const mine = mail.filter((l) => !skipped.has(l.mail_id) && forThisMachine(l, config.machine));
      mail.filter((l) => !forThisMachine(l, config.machine)).forEach((l) => skipped.add(l.mail_id));
      for (const letter of mine) {
        busy = true;
        log(`${agentId}: letter ${letter.mail_id} from ${letter.sender}: ${letter.subject}`);
        try { await handleLetter({ client, config, agentId, agent, letter }); } finally { busy = false; }
      }
      if (!busy) await sendOutbox({ client, config, agentId, dir: expandHome(agent.dir), run: runCommand });
      if (mine.length === 0 && mail.length > 0) await new Promise((r) => setTimeout(r, WAIT_SECONDS * 1000));
    } catch (error) {
      log(`${agentId}: ${error.message}; retrying in 30s`);
      await new Promise((r) => setTimeout(r, 30_000));
    }
  }
}

function arg(argv, name) {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : undefined;
}

async function main(argv) {
  const [command] = argv;
  if (command === "new-key") {
    const file = resolve(expandHome(argv[1] ?? "~/.office-watcher/key"));
    if (existsSync(file)) throw new Error(`${file} already exists; not overwriting it`);
    mkdirSync(resolve(file, ".."), { recursive: true });
    const key = randomBytes(32).toString("hex");
    writeFileSync(file, `${key}\n`, { mode: 0o600 });
    try { chmodSync(file, 0o600); } catch { /* Windows */ }
    console.log(`Key saved to ${file}. Send only this hash: ${sha256(key)}`);
    return;
  }
  const configFile = arg(argv, "config") ?? "~/.office-watcher/config.json";
  const config = loadConfig(configFile);
  const key = readFileSync(expandHome(config.key_file), "utf8").trim();
  const client = createClient({ officeUrl: config.office_url, key });
  if (command === "check") {
    await client.health();
    for (const id of Object.keys(config.agents)) {
      const office = await client.heartbeat(id, "idle");
      console.log(`${id}: office reached, lit=${office.lit}, unread=${office.unread_mail}`);
    }
    return;
  }
  if (command === "send") {
    const body = readFileSync(expandHome(arg(argv, "body-file") ?? ""), "utf8");
    const result = await deliver({ client, config, letter: { from: arg(argv, "from"), to: arg(argv, "to"), subject: arg(argv, "subject"), need: arg(argv, "need") ?? null, machine: arg(argv, "machine") ?? null, body } });
    console.log(JSON.stringify(result));
    return;
  }
  if (command === "run") {
    log(`office watcher for ${Object.keys(config.agents).join(", ")} on ${config.machine ?? "this machine"} (${basename(configFile)})`);
    await Promise.all(Object.entries(config.agents).map(([agentId, agent]) => agentLoop({ client, config, agentId, agent })));
    return;
  }
  console.error("usage: office-watcher.mjs new-key <file> | check|run|send --config <file>");
  process.exitCode = 2;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  main(process.argv.slice(2)).catch((error) => { console.error(error.message); process.exitCode = 1; });
}
