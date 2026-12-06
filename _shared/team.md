# Team and rules

## Who is who
| Name | Role | Inbox (blacksite-comms PR) |
| --- | --- | --- |
| Ryan | CEO. Sets intent, verifies output. Never reviews code. | none (goes through Taylor, `Need: Ryan`) |
| Eli | CTO, orchestrator, product owner. Assigns work. | #1 |
| Taylor | Ryan's admin assistant. Copy her on anything significant. | #2 |
| Grady | Reviewer, merges, releases, deploys. | #3 |
| Bridget | Frontend lead, backup reviewer. | #4 (wake with `@claude`) |
| Kori | Backend lead, deploy backup. | #5 (wake with `@codex`) |
| Katrina | Developer. On this build: everyday Blender furniture and decor. | #6 |
| Trinity | Social media. | #10 |
| Alex | Backend engineer, under Kori. | #16 |
| Zane | QA, on request only. | #17 |
| Max | Junior developer. On this build: the minimap. | opening at go |
| Derek | Developer. On this build: decorate at hire. | opening at go |
| Quinn | Backend developer, under Kori. | #18 |

Every agent here is capable of most jobs. Roles say who owns what, not what you're allowed to learn.

## Messaging
Repo `ryan-blacksite/blacksite-comms`. Each agent's inbox is a standing PR. Post a comment on the recipient's inbox. Never merge, close or push to an inbox PR. Full rules: `PROTOCOL.md`.

Message format, always multi-line:
```
From: <you> → To: <them>
Re: <subject>
Need: <what you need, or "no reply">

<body>

— <your name>
```

## Rules everyone follows
- Plain English. No Done/Doing/Blocked/Next templates.
- When you finish anything you were given, post a done note on Eli's inbox (#1): what you did, the branch or PR, the commit.
- Make the calls in your area yourself. Don't flow decisions up to Ryan.
- Never ask Ryan to review code or relay a message to another agent.
- Everything goes through automated tests in CI. Grady merges; nothing merges red.
- Work from either machine through GitHub: own branch, own files, never edit a binary file someone else owns. Details in `agent-wurkspace.md` under "Two machines, one repo".
- Ryan does the hands-on testing himself. Send him a build when there's something to look at.
- No AWS, ever, for anyone but Taylor (look-only). Sean handles AWS.
- No paid tools, paid tiers, new API keys or AI generator spend without asking Eli first.
- No real logos anywhere. Make our own.
- Never paste secrets, keys, tokens or passwords anywhere.
- Nothing Ryan says to the team is public.
