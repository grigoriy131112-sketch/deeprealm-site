# Push the crit cleanup

- **ID:** `[HEX_SECRET_REDACTED]`
- **Создан:** 2026-10-29T19:33:36.214041Z
- **Статус:** None
- **Репозиторий:** grigoriy131112-sketch/deeprealm-site  ·  ветка: main

---

### 👤 Пользователь  ·  2026-10-29 19:33:36

Repo: grigoriy131112-sketch/deeprealm-site, branch main. Your GITHUB_TOKEN works.

TASK: apply a tiny patch, test, commit, and PUSH to main.
1. Confirm HEAD is [HEX_SECRET_REDACTED].
2. Save the patch below (between the markers, markers excluded) to /tmp/cleanup.patch.
3. git apply --whitespace=nowarn /tmp/cleanup.patch
4. npm test   (expect 268 pass, 0 fail)
5. git commit -am "Drop the unused crit success field"
   (add Co-authored-by: openhands <openhands@all-hands.dev>)
6. GIT_TERMINAL_PROMPT=0 git push https://x-access-token:$GITHUB_TOKEN@github.com/grigoriy131112-sketch/deeprealm-site.git main

It only removes the unused `success` field from COMBAT.dice.crit and its dead
assignment in bot/dice.js. Report the pushed commit hash. If the token is
empty/rejected, say so plainly.

BEGIN PATCH
diff --git a/bot/dice.js b/bot/dice.js
index 2e1719a..e91e17a 100644
--- a/bot/dice.js
+++ b/bot/dice.js
@@ -42,7 +42,6 @@ export function rollSet(sheet, dice = null, rng = Math.random) {
     const miss = key === 'crit' && total >= cc.miss && total < cc.half;
     const half = key === 'crit' && total >= cc.half && total < cc.hit;
     const hit = key === 'crit' && total >= cc.hit && total < cc.crit;
-    const success = total >= cc.success;
     const dodgeSuccess = key === 'dodge' && total >= COMBAT.dice.dodge.success;
     const blockSuccess = key === 'block' && total >= COMBAT.dice.block.success;
     return {
@@ -59,7 +58,6 @@ export function rollSet(sheet, dice = null, rng = Math.random) {
       miss,
       half,
       hit,
-      success,
       dodgeSuccess,
       blockSuccess
     };
diff --git a/bot/rules/combat.js b/bot/rules/combat.js
index 6694ac1..ff03f6c 100644
--- a/bot/rules/combat.js
+++ b/bot/rules/combat.js
@@ -50,7 +50,6 @@ export const COMBAT = {
       half: 10,
       hit: 13,
       crit: 19,
-      success: 13,
       multiplier: 2,
       ru: 'Крит-урон: 0–5 — промах, по тебе +5 до конца раунда; 6–9 — промах; 10–12 — половина урона; 13–18 — обычная атака; 19–20 — крит, урон ×2.'
     },

END PATCH


🤖 _(рассуждение)_ HEAD confirmed: [HEX_SECRET_REDACTED]. Now saving the patch and applying it.

🤖 _(рассуждение)_ Patch applied cleanly. Running the tests:

🤖 _(рассуждение)_ The tests failed at load time. Let me get the full output to see the root cause.

🤖 _(рассуждение)_ The test failure is just a missing `node_modules` — `express` isn't installed. Installing dependencies:

🤖 _(рассуждение)_ 268 pass, 0 fail — matches expectation. Now committing and pushing:

🤖 _(рассуждение)_ Push succeeded. Let me verify the remote HEAD to confirm:

### 🤖 Ассистент  ·  2026-10-29 19:35:42

Done. Summary:

1. **HEAD confirmed**: `[HEX_SECRET_REDACTED]` ✔
2. **Patch saved** to `/tmp/cleanup.patch` and applied with `git apply --whitespace=nowarn` — 3 deletions across `bot/dice.js` and `bot/rules/combat.js` (the unused `success` field in `COMBAT.dice.crit` and its dead assignment in `rollSet`).
3. **Tests**: first run failed only because `node_modules` was missing (`express` not installed); after `npm install`, `npm test` gives **268 pass / 0 fail**.
4. **Committed** as `ab28a0e` — "Drop the unused crit success field", with `Co-authored-by: openhands <openhands@all-hands.dev>`.
5. **Pushed** to `main` via the token URL — `a35a203..ab28a0e`.

**Pushed commit hash: `[HEX_SECRET_REDACTED]`** (verified on GitHub API; the token was accepted, no auth rejection).

Note: `npm install` was run to satisfy the test dependency but no new files were committed (only the two bot files were staged); the push contained just the single cleanup commit.

---

_Конец чата._
