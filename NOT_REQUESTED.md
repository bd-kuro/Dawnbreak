# Not requested by Will

Checked on 26 December 2026. This list covers the changes that Claude made in pull requests 7 to 17, compared with what Will asked for from 22 December.

- Nothing here has been removed. Will chooses what goes.
- The pull requests that hold these changes have the GitHub label **not requested by Will**.
- To remove something players already have, a new app release is needed.

## 1. Extra changes

Will did not ask for these.

### Players have these now (app 2.0.3 or the website)

| # | Change | Where | If you remove it |
| --- | --- | --- | --- |
| 1 | **Private ladder MMR.** A game against someone far from your level now moves you at least 30 MMR. Before, a loss or a win against a much stronger player moved at least 25, and a win against a much weaker player gave almost nothing. The old code did that on purpose, so nobody could climb by beating weak players. The shared ladder already used 30, from a change on 18 December that Claude did not make in this project | PR 9, `human_delta` in `app/kuroladder/core.py` | The old rule comes back, and the two ladders have different rules again |
| 2 | A message after an update that tells you to close and open the app | PR 12, `app/kuroladder/qt/flow.py` | Players may keep running the old code and not know it |
| 3 | `README.txt`, which comes with the app, has new text about leagues, the save folder and going online | PR 9 | The old text comes back. It was out of date |
| 4 | The "Open Ladder" buttons from the old website are not on the new one. They opened raw data | PR 8 | They can be added again |
| 5 | Rank crests that are not selected on the website are brighter | PR 14, `site/style.css` | They get darker, and Masters is hard to see |

### Only developers see these

| # | Change | Where | If you remove it |
| --- | --- | --- | --- |
| 6 | Seven old Dota test files were deleted | PR 9, `qa/` | They come back, but they test code that is gone |
| 7 | A robot that presses each button in the app window, and a test that each button has a working request | PR 9, `qa/qt_robot.py`, `app/kuroladder/tests/test_routes.py` | Dead buttons can come back without a warning |
| 8 | A tool that plays bot-against-bot games and counts robotic behavior | PR 7, `app/bot/tools/human_probe.py` | Real bot games are harder to measure |
| 9 | A script that builds an update, a test of the update, and a Windows check on GitHub | PR 12, `tools/build_update.py`, `qa/t_update.py`, `.github/workflows/update-test.yml` | Releases must be built and tested by hand |
| 10 | The website test, and its option to remake the rank pictures | PRs 8 and 14, `qa/t_site.py` | Wrong numbers on the website are not caught |
| 11 | A Website section in the README, and changes to the `verify-kuroairanked` skill so it matches the new site | PR 8 | The docs and the skill describe the old site |

### Not merged, so not live

| # | Change | Where | If you remove it |
| --- | --- | --- | --- |
| 12 | A lock, so two parts of the app cannot save the license file at the same time | PR 16, `app/kuroladder/license.py` | Two saves can clash |
| 13 | An extra check on answers from the license server. An answer that does not clearly say "ok" counts as "offline" | PR 16, `app/kuroladder/license.py` | The app can take an unexpected answer as a good license |
| 14 | A setting that keeps tests away from the live server | PR 16, `app/kuroladder/tests/conftest.py` | A test could call the live server |
| 15 | Two old test files changed, to stop a random failure | PR 17, `server/test/convos.mjs`, `server/test/d1shim.mjs` | That test fails at random again |
| 16 | The tests also run on each push to `main`, and by hand. Will asked for pull requests only | PR 17, `.github/workflows/tests.yml` | They run on pull requests only |

## 2. Claude's choices inside work that Will asked for

Will asked for the work. Claude chose these details.

- **Bots (PR 7):** bots below 4200 MMR now sometimes build defenses against air and invisible units. The chances (20% at 1500 MMR up to 100% at 4200) are guesses. Bots got somewhat stronger.
- **Bots (PR 7):** finished bot fixes from an older branch, `claude/bot-fixes-2.0.1.5`, were added too.
- **Bug fixes (PR 9):** the subscription page got a button back to the free private ladder. You cannot start a new ranked search while your last result is still waiting to be sent.
- **Voided wins (PR 10):** if the bot's game freezes less than 40 seconds before you win, the win now counts.
- **Website (PR 8):** Claude wrote all the text and chose the sections, because the old site's code was not found.
- **Release (PR 12):** Claude chose the number 2.0.3 and wrote the release notes.
- **Crests in the app (PR 15, not merged):** the old hexagon drawing code is deleted. The older browser version of the app shows the crests too.
- **Five bugs (PR 16, not merged):** a payment that repeats with the same transaction ID counts as a copy for 20 days. The server remembers a player's last result, and accepts a repeat from an old app for two hours.

## 3. Checked, and Will did approve these

- The website sizes and `DESIGN.md` (PR 11). Will said yes to the trial on 25 December.
- The new website without the Discord commands. Will chose this on a card.
- The painted crests on the website (PR 14), and "Bring all of it in" for the 2.0.2.4 features.
- PR 13 put the wrong hexagon emblems on the website. PR 14 replaced them, so nothing of them is left there.
