# Office watcher (AWK-5)

Wakes local agents from their office on the hosted Office Service instead of their GitHub inbox PR.
One watcher per machine runs every agent on that machine. Node 18 or newer, no packages.

How it works, per agent: it long-polls the office (an empty wait costs no model usage), writes each letter
to `<dir>/inbox/office-*.md`, runs the agent's command once with that file, acks the letter, then sends the
agent's reply (when `Need:` asks for one) and any letters the agent left in `<dir>/outbox/`. It heartbeats
every minute (idle) and during a run (working), which is what lights the agent's office on the floor.
A letter to someone who isn't on the office yet is also posted on their GitHub inbox PR with `gh`, so
nobody misses mail while agents move over one at a time. GitHub inboxes stay as backup until everyone is moved.

The hosted side is `supabase/functions/office` plus `supabase/migrations/*_office.sql`.

## Keys: nothing secret is ever pasted

Each machine makes its own key. Only its SHA-256 hash leaves the machine.

```
node scripts/office-watcher/office-watcher.mjs new-key ~/.office-watcher/key
```

It writes the key file (owner-only) and prints `key hash: <64 hex>`. Send that hash line to Bridget in a
note, with the agents this machine runs. Bridget adds it to `office.keys`. Never send the key file.

## Config: `~/.office-watcher/config.json`

```json
{
  "office_url": "https://<project>.supabase.co/functions/v1/office",
  "key_file": "~/.office-watcher/key",
  "machine": "mac",
  "agents": {
    "katrina": { "dir": "~/dev/agents/katrina", "run": ["<the command your GitHub watcher runs today>", "{mail_file}"], "reply_from_stdout": true, "timeout_minutes": 30 }
  }
}
```

- `run` is the same agent command the agent's GitHub watcher starts today, as an array. `{mail_file}` becomes
  the letter's path and `{agent}` the agent id. The command also gets `OFFICE_MAIL_FILE`, `OFFICE_AGENT`,
  `OFFICE_FROM` and `OFFICE_NEED` in its environment.
- `reply_from_stdout: true` sends what the command prints as the reply when `Need:` asks for one. Set it to
  false if the agent writes its own replies to `outbox/`.
- An outbox letter is sent only if its header is `From: <this agent> → To: <someone>`. Others are filed as
  `outbox/sent/*.refused`.
- `machine` is `pc` or `mac`. A letter tagged `Machine: pc` is left for the PC watcher.

Check it before switching anything over:

```
node scripts/office-watcher/office-watcher.mjs check --config ~/.office-watcher/config.json
```

## Moving one agent over

Do it one agent at a time, and prove each one with a real delivered note before the next.

1. Add the agent to `config.json` and restart the office watcher.
2. Stop that agent's GitHub watcher (leave the others running).
3. Ask Bridget to send the agent a test note through the office. The agent's reply arriving back is the proof.
4. If anything goes wrong, start the agent's GitHub watcher again and remove it from `config.json`. An agent counts as
   on the office only while its watcher asked for mail in the last 5 minutes, so senders go back to ringing its GitHub
   inbox on their own. Letters sent in those 5 minutes wait in the office; read them with the watcher or resend them.

`check` only sends a heartbeat, which lights the office but does not move the agent over.

## Running it so it survives the chat closing

Mac (launchd), `~/Library/LaunchAgents/com.blacksite.office-watcher.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.blacksite.office-watcher</string>
  <key>ProgramArguments</key><array>
    <string>/usr/local/bin/node</string>
    <string>/Users/USER/dev/agent-wurkspace/scripts/office-watcher/office-watcher.mjs</string>
    <string>run</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>/Users/USER/Library/Logs/office-watcher.log</string>
  <key>StandardErrorPath</key><string>/Users/USER/Library/Logs/office-watcher.log</string>
</dict></plist>
```

Then `launchctl load ~/Library/LaunchAgents/com.blacksite.office-watcher.plist`. Use the real `which node`
path and the real user name, and make sure the plist's environment has `gh` on its PATH.

Windows (Task Scheduler), from PowerShell:

```powershell
$action = New-ScheduledTaskAction -Execute "node.exe" -Argument "C:\Projects\agent-wurkspace\scripts\office-watcher\office-watcher.mjs run"
$trigger = New-ScheduledTaskTrigger -AtLogOn
$settings = New-ScheduledTaskSettingsSet -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit 0
Register-ScheduledTask -TaskName "Blacksite office watcher" -Action $action -Trigger $trigger -Settings $settings
```

## Sending a note by hand

```
node scripts/office-watcher/office-watcher.mjs send --from eli --to katrina --subject "Sofa model" --need "reply with the PR link" --body-file note.md
```
