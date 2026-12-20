# AGENTS.md — Deeprealm

Instructions for any agent working on this repository.

## What this repo is

Two independent things:

1. **The v2 site** — a pure-static dark-fantasy RP site in `docs/v2/`
   (`index.html`, `short.html`, `assets/`). No build step, no server, no database.
   GitHub Pages serves `main` / `docs`, so the site lives at
   `https://grigoriy131112-sketch.github.io/deeprealm-site/v2/`.
   `docs/index.html` is only a redirect from the root to `v2/`.
2. **The Telegram RP bot** — `bot/` plus the Cloudflare Worker in
   `deploy/cloudflare/rp-bot/`.

## Rules

- Edit the v2 site directly in `docs/v2/`. Keep it static; do not add a build step.
- Leave `docs/v2/` alone unless the task is about the new site.
- `docs/ringsrp/`, `docs/void/`, `docs/relax/`, `docs/eye/`, `docs/promo/` are
  separate hand-made pages/projects. Do not delete or rewrite them by accident.
- The old AI site (AI Guide, AI Registrar, AI interviewer) was removed. Do not
  restore it or copy its files back into `docs/`.
- Never commit `.env`, tokens or keys. `test/no-secrets.test.js` guards published
  files against Telegram-token shapes.

## Commands

```bash
npm test                 # bot tests + secret guard
npm run bot              # run the Telegram bot
npm run build:rp-bot     # bundle the Cloudflare Worker
```

Publishing the site = pushing to `main`; Pages rebuilds automatically.
