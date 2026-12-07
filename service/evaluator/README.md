# Office Service evaluator

Run `node service/evaluator/run.mjs --candidate=HEAD --output=scorecard.json` from the repository root. The evaluator checks out the pinned baseline commit from `fixtures/office-service.json` and the requested candidate commit into temporary detached worktrees, starts both with separate SQLite files, and applies the same fixed checks and reviewer cases to each.

The scorecard records results for both revisions. A baseline may fail the newer behavior checks; the candidate must pass every case. Fixed checks cover the floor contract, invalid floor input, and expected office identities independent of ordering. Reviewer-owned cases cover ten simultaneous heartbeats, shuffled office-map comparison, concurrent mail delivery, SSE replay, and a watcher disconnect at delivery time followed by replay of the missed doorbell event.

The concurrent delivery case checks that all ten attachment records are persisted and each mail has a unique replayable doorbell. CI uploads the scorecard and requires an approving review from someone other than the PR author. The review check runs again when an approval is submitted; a green candidate score alone does not authorize merge.
