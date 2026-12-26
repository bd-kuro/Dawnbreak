# Status and plan

Checked on 26 December 2026. The app, server and website code on `main` is the same as at `91f7ca0`. **All work is paused.** Will asked for this on 26 December 2026. Do not merge, deploy, publish or release until Will says so.

Changes that Will did not ask for are in [NOT_REQUESTED.md](NOT_REQUESTED.md).

## What is live now

This comes from the repo, the GitHub release and the publish logs. The live server (`/health`) and the website were **not checked** directly.

| Part | Version now | Where | How it changes |
| --- | --- | --- | --- |
| Windows app | 2.0.3 (24 December) | [Latest release](https://github.com/bd-kuro/KuroAIRanked/releases/latest). Older copies see an "Update now" button | A new release, made by hand |
| Shared ladder server | The `server/` folder on `main` | https://kuroairanked.bd-enryu.workers.dev | **By itself, on each push to `main`** |
| Website | The `site/` folder on `main` | https://kuroairanked.pages.dev | By hand. A merge does not publish it |

- The private ladder is free and works offline.
- The shared ladder needs a monthly Ko-fi subscription.
- [README.md](README.md) explains the code and how to run it.

## Two different apps exist

Do not mix them up.

| | 2.0.3 | 2.0.2.4 |
| --- | --- | --- |
| Who has it | Players | Will's own PC |
| Code on GitHub | Yes, on `main` | Yes, on its own branch, [`installed-2.0.2.4`](https://github.com/bd-kuro/KuroAIRanked/tree/installed-2.0.2.4) |
| Only in this one | Newer bots, the license screen, fixes for lost results | Painted rank crests in the app, ranked rewards, player cards, "My games", coaching, bot friends |

- 2.0.2.4 is a separate app. It is not a newer 2.0.3.
- The branch holds the app code as it is on Will's PC. It does not hold the maps, private settings or the bundled Python. Nobody has run the app from the branch yet.
- Do not merge the branch into `main` as one block. It would undo the bot, license and lost-result fixes in 2.0.3. Move one feature at a time.
- Do not press Update on Will's PC. 2.0.3 would replace the features that only 2.0.2.4 has. A backup is on that PC.
- One bot picture (Lucifer) stays out of GitHub, because nobody knows who made it.

## Not merged and not live

These three pull requests are drafts. They are paused.

| Pull request | What it does | What a merge does |
| --- | --- | --- |
| [15](https://github.com/bd-kuro/KuroAIRanked/pull/15) | The app shows the painted rank crests. Players on 2.0.3 still see hexagons | Players see no change until a release |
| [16](https://github.com/bd-kuro/KuroAIRanked/pull/16) | Fixes five payment and ladder bugs | **Updates the live server at once.** The app part needs a release |
| [17](https://github.com/bd-kuro/KuroAIRanked/pull/17) | Runs the tests on every pull request | Players see no change |

Until PR 16 is merged and released, its five bugs are still in the live system.

## Plan, for when Will ends the pause

Each step needs Will's yes.

1. Go through [NOT_REQUESTED.md](NOT_REQUESTED.md). Will chooses what to remove.
2. Merge PR 17.
3. Merge PR 16. Then check that the server is healthy at `/health`.
4. Release app 2.0.4 with the PR 16 fixes. The server must go first. If not, the app can show "Not counted" for a game that did count.
5. Make one real Ko-fi payment, and check that it gives a license that works.
6. Merge PR 15, then move the other 2.0.2.4 features into the app, one at a time.
7. Take new website pictures. The app pictures and the share picture still show an old hexagon rank.

Smaller open items:
- A ranked friend game that you lose does not count toward staying in Grandmaster. The fix is on `claude/bot-fixes-2.0.1.5`, in `server/src/index.js` and `server/test/gm.mjs`. Do not merge the rest of that branch.
- Protoss bots sometimes order the same upgrade more than once, and sometimes find no place to warp in.
- `server/src/convos.js` and parts of `tools/` still have Dota code that the app does not use.
- Tests do not run on pull requests yet. PR 17 adds that.

## Not tested

- A real Ko-fi payment.
- A person playing a ranked game on 2.0.3. One test game against an idle opponent did work.
- Installing the app from the 2.0.3 installer.
- The new bots against a person, or at a level other than 3600 MMR.
- The PR 16 fixes on the live server, with a real StarCraft II game, or on two real PCs.

## Rules

- This repo is public. Never commit keys, tokens, license keys, emails, `dev.json` or `my_links.json`.
- Do not change the D1 `database_id` in `server/wrangler.jsonc`. The server would start with an empty ladder.
- Do not delete the `v1.0.1` release. The installer build takes files from it.
- Never point tests at the live server.
- Some rules exist in two places. Change both together:
  - Rating rules and league lines: `app/kuroladder/core.py` and `server/src/index.js`.
  - Numbers on the website: `site/index.html`, `core.py` and `app/bot/kurobot.py`. `qa/t_site.py` checks them.

## How to release the app

1. Raise `VERSION` in `app/kuroladder/core.py`, update `installer/RELEASE_NOTES.md`, and commit.
2. Run `python tools/build_update.py <commit> "What is new"`. Commit the new zip and `version.json`.
3. Run `python qa/t_update.py`, the tests in the README, and one real game on Windows.
4. Get Will's yes, then merge. **Players see the update at this moment.**
5. In GitHub Actions, run "Build installer" with `publish` on.
