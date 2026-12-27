# Dawnbreak status

Development is active. The app and website are now called Dawnbreak (formerly KuroAIRanked).

- The canonical website is https://dawnbreak.pages.dev. The old address https://kuroairanked.pages.dev redirects there.
- The GitHub repository is [bd-kuro/Dawnbreak](https://github.com/bd-kuro/Dawnbreak).
- The shared ladder server stays at https://kuroairanked.bd-enryu.workers.dev.

## Rules

- Never commit keys, tokens, license keys, emails, `dev.json` or `my_links.json`.
- Do not change the D1 `database_id` in `server/wrangler.jsonc`.
- Do not delete the `v1.0.1` release. The installer needs its runtime and maps.
- Never point tests at the live server.

## How to release the app

1. Bump `VERSION` in `app/kuroladder/core.py`, update `installer/RELEASE_NOTES.md`, and commit.
2. Run `python tools/build_update.py <commit> "What is new"`. Commit the new ZIP and `version.json`.
3. Run `python qa/t_update.py` and the tests in the README. Play one real game on Windows.
4. Get Will's approval, then merge into `main`. This makes the update available to players.
5. In GitHub Actions, run **Build installer** with `publish` enabled.
