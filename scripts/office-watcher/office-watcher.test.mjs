// Office watcher (AWK-5): letter format, routing and one full letter round trip with fakes.
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { deliver, forThisMachine, formatLetter, handleLetter, loadConfig, makeBeat, parseLetter, wantsReply } from "./office-watcher.mjs";

const letter = { mail_id: "0f3c2a10-1111-4222-8333-444455556666", sender: "kori", recipient: "katrina", subject: "Sofa model", need: "reply with the PR link", machine: "mac", body: "Can you finish the lounge sofa?\n\n— Kori", delivered_at: "2026-12-07T05:00:00.000Z" };

function fakeClient({ githubInbox = null } = {}) {
  const calls = [];
  return {
    calls,
    heartbeat: async (agent, status) => { calls.push(["heartbeat", agent, status]); return { lit: true, unread_mail: 0 }; },
    ack: async (agent, ids) => { calls.push(["ack", agent, ids]); return { acked: ids.length }; },
    send: async (l) => { calls.push(["send", l]); return { mail_id: "m", github_inbox: githubInbox, github_mention: null, webhooks: [] }; },
  };
}

test("letters round-trip through the protocol format", () => {
  const text = formatLetter(letter);
  assert.equal(text.split("\n")[0], "From: Kori → To: Katrina");
  assert.deepEqual(parseLetter(text), { from: "kori", to: "katrina", subject: "Sofa model", need: "reply with the PR link", machine: "mac", body: "Can you finish the lounge sofa?\n\n— Kori" });
  assert.equal(parseLetter("From: Kori -> To: Eli\nRe: x\n\nbody").to, "eli");
  assert.equal(parseLetter("just some text"), null);
});

test("Need decides replies; Machine decides which watcher takes it", () => {
  assert.equal(wantsReply("no reply"), false);
  assert.equal(wantsReply("No reply needed"), false);
  assert.equal(wantsReply(null), false);
  assert.equal(wantsReply("reply by 6"), true);
  assert.equal(forThisMachine({ machine: "pc" }, "mac"), false);
  assert.equal(forThisMachine({ machine: "either" }, "mac"), true);
  assert.equal(forThisMachine({ machine: null }, "pc"), true);
});

test("config needs an https office, a key file and a run command per agent", () => {
  const dir = mkdtempSync(join(tmpdir(), "ow-"));
  const file = join(dir, "c.json");
  writeFileSync(file, JSON.stringify({ office_url: "http://x", key_file: "k", agents: { a: { dir: ".", run: ["x"] } } }));
  assert.throws(() => loadConfig(file), /https/);
  writeFileSync(file, JSON.stringify({ office_url: "https://x", key_file: "k", agents: { a: { dir: ".", run: "x" } } }));
  assert.throws(() => loadConfig(file), /array/);
  writeFileSync(file, JSON.stringify({ office_url: "https://x", key_file: "k", machine: "mac", agents: { katrina: { dir: ".", run: ["x", "{mail_file}"] } } }));
  assert.equal(loadConfig(file).github_repo, "ryan-blacksite/blacksite-comms");
});

test("a letter lands in inbox/, runs the agent, is acked and its reply goes back to the sender", async () => {
  const dir = mkdtempSync(join(tmpdir(), "ow-"));
  const client = fakeClient();
  const runs = [];
  const run = async (argv, opts) => { runs.push({ argv, opts }); return { code: 0, stdout: "Done, PR #40.\n\n— Katrina", stderr: "" }; };
  const agent = { dir, run: ["opencode", "run", "{mail_file}"], reply_from_stdout: true };
  const { mailFile } = await handleLetter({ client, config: { github_repo: "r" }, agentId: "katrina", agent, letter, run });
  assert.match(readFileSync(mailFile, "utf8"), /^From: Kori → To: Katrina\nRe: Sofa model\nNeed: reply with the PR link\nMachine: mac\n/);
  assert.deepEqual(runs[0].argv, ["opencode", "run", mailFile]);
  assert.equal(runs[0].opts.env.OFFICE_FROM, "kori");
  assert.deepEqual(client.calls.map((c) => c[0]), ["heartbeat", "ack", "send", "heartbeat"]);
  const sent = client.calls.find((c) => c[0] === "send")[1];
  assert.deepEqual([sent.from, sent.to, sent.subject, sent.need], ["katrina", "kori", "Re: Sofa model", "no reply"]);
});

test("no reply for Need: no reply, and outbox letters are sent and filed", async () => {
  const dir = mkdtempSync(join(tmpdir(), "ow-"));
  mkdirSync(join(dir, "outbox"));
  writeFileSync(join(dir, "outbox", "a.md"), "From: Katrina → To: Grady\nRe: FYI: sofa\nNeed: no reply\n\nShipped.\n\n— Katrina");
  writeFileSync(join(dir, "outbox", "b.md"), "From: Kori → To: Grady\nRe: spoof\n\nnope");
  const client = fakeClient();
  const run = async () => ({ code: 0, stdout: "ok", stderr: "" });
  await handleLetter({ client, config: { github_repo: "r" }, agentId: "katrina", agent: { dir, run: ["x"], reply_from_stdout: true }, letter: { ...letter, need: "no reply" }, run });
  const sends = client.calls.filter((c) => c[0] === "send").map((c) => c[1]);
  assert.equal(sends.length, 1);
  assert.equal(sends[0].to, "grady");
  assert.deepEqual(readdirSync(join(dir, "outbox", "sent")).sort(), ["a.md", "b.md.refused"]);
});

test("a recipient still on GitHub gets the letter on its inbox PR", async () => {
  const client = fakeClient({ githubInbox: 3 });
  const runs = [];
  const run = async (argv) => { runs.push(argv); return { code: 0, stdout: "", stderr: "" }; };
  await deliver({ client, config: { github_repo: "ryan-blacksite/blacksite-comms" }, run, letter: { from: "katrina", to: "grady", subject: "FYI: x", need: "no reply", machine: null, body: "hi" } });
  assert.deepEqual(runs[0].slice(0, 3), ["gh", "api", "repos/ryan-blacksite/blacksite-comms/issues/3/comments"]);
  const file = runs[0][4].replace(/^body=@/, "");
  assert.match(readFileSync(file, "utf8"), /^From: Katrina → To: Grady\nRe: FYI: x\nNeed: no reply\n\nhi\n$/);
});

test("a failed run is acked once and written down, with no reply", async () => {
  const dir = mkdtempSync(join(tmpdir(), "ow-"));
  const client = fakeClient();
  await handleLetter({ client, config: {}, agentId: "katrina", agent: { dir, run: ["x"], reply_from_stdout: true }, letter, run: async () => ({ code: 1, stdout: "partial", stderr: "boom" }) });
  assert.equal(client.calls.filter((c) => c[0] === "ack").length, 1);
  assert.equal(client.calls.filter((c) => c[0] === "send").length, 0);
  assert.ok(readdirSync(join(dir, "inbox")).some((f) => f.startsWith("office-run-failed-")));
});

test("a reply that can't be sent stays in outbox/ for the next try, and the letter is still acked once", async () => {
  const dir = mkdtempSync(join(tmpdir(), "ow-"));
  const client = fakeClient();
  client.send = async () => { client.calls.push(["send-failed"]); throw new Error("POST /v1/mail -> 503"); };
  await handleLetter({ client, config: { github_repo: "r" }, agentId: "katrina", agent: { dir, run: ["x"], reply_from_stdout: true }, letter, run: async () => ({ code: 0, stdout: "On it.", stderr: "" }) });
  assert.deepEqual(client.calls.map((c) => c[0]), ["heartbeat", "ack", "send-failed", "heartbeat"]);
  const waiting = readdirSync(join(dir, "outbox")).filter((f) => f.endsWith(".md"));
  assert.equal(waiting.length, 1);
  assert.match(readFileSync(join(dir, "outbox", waiting[0]), "utf8"), /^From: Katrina → To: Kori\nRe: Re: Sofa model\nNeed: no reply\n\nOn it\.\n$/);
});

test("a busy minute keeps the agent on the office without taking mail; an idle one only heartbeats", async () => {
  const calls = [];
  const client = {
    heartbeat: async (agent, status) => { calls.push(["heartbeat", agent, status]); },
    mail: async (agent, wait, machine) => { calls.push(["mail", agent, wait, machine]); return { mail: [{ mail_id: "x" }] }; },
    ack: async () => { calls.push(["ack"]); },
  };
  let busy = true;
  const beat = makeBeat({ client, agentId: "kori", machine: "pc", isBusy: () => busy });
  await beat();
  busy = false;
  await beat();
  assert.deepEqual(calls, [["heartbeat", "kori", "working"], ["mail", "kori", 0, "pc"], ["heartbeat", "kori", "idle"]]);
});
