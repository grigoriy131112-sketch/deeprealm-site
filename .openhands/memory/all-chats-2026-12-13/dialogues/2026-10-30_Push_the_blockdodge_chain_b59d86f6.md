# Push the block/dodge chain

- **ID:** `[HEX_SECRET_REDACTED]`
- **Создан:** 2026-10-30T10:19:54.319929Z
- **Статус:** None
- **Репозиторий:** grigoriy131112-sketch/deeprealm-site  ·  ветка: main

---

### 👤 Пользователь  ·  2026-10-30 10:19:54

Repo: grigoriy131112-sketch/deeprealm-site, branch main. Your GITHUB_TOKEN works.

TASK: apply a patch, commit it, and PUSH to main.
1. Clone/enter the repo, confirm `git log -1` is ab28a0e (or later) on main.
2. Save the patch below (between the markers, markers excluded) to /tmp/chain.patch.
3. git am --keep-non-patch < /tmp/chain.patch   (it is a git format-patch, one commit)
   If `git am` complains, fall back to: git apply --whitespace=nowarn /tmp/chain.patch && git add -A && git commit -F /tmp/msg.txt
4. GIT_TERMINAL_PROMPT=0 git push https://x-access-token:$GITHUB_TOKEN@github.com/grigoriy131112-sketch/deeprealm-site.git main

It touches bot/dice.js, bot/menu.js, bot/rules/combat.js, test/rp-bot.test.js,
AGENTS.md and deploy/cloudflare/rp-bot/worker.js (rev 15 -> 16). Report the
pushed commit hash. If the token is empty/rejected, say so plainly.

BEGIN PATCH
From [HEX_SECRET_REDACTED] Mon Sep 17 00:00:00 2001
From: openhands <openhands@all-hands.dev>
Date: Fri, 30 Oct 2026 10:19:20 +0000
Subject: [PATCH] Chain block and dodge, and note the shield on a full block
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

Defence is no longer two independent rolls that could read as
contradictory ("block 0" next to "dodge full damage"). The higher bonus
leads (Strength -> block, Reaction -> dodge; Strength wins a tie) and the
second defence is rolled only when the first one fails.

A full block (18-20) is now printed as "урон 0 (если есть щит; без щита
- урон пополам)"; the bot cannot see a shield, so the roll says it
instead of guessing.

COMBAT.resolution, COMBAT.playerRolls and the /menu help describe the
chain; the deploy marker is rev 16.

Co-authored-by: openhands <openhands@all-hands.dev>
---
 AGENTS.md                          |  13 +++-
 bot/dice.js                        | 112 ++++++++++++++++++-----------
 bot/menu.js                        |   4 +-
 bot/rules/combat.js                |   9 +--
 deploy/cloudflare/rp-bot/worker.js |   2 +-
 test/rp-bot.test.js                |  40 ++++++++++-
 6 files changed, 128 insertions(+), 52 deletions(-)

diff --git a/AGENTS.md b/AGENTS.md
index c8f88d4..0ff3b45 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -817,6 +817,9 @@ permission is missing. Probe that way before starting any long operation.
   **13-18 обычная атака**, **19-20 крит (урон ×2)** (`COMBAT.dice.crit`, each field
   the lower bound of its band; `bot/dice.js` `rollSet` sets `fumble`/`miss`/`half`/
   `hit`/`crit`). Block is **18-20 full / 16-17 partial**, dodge succeeds on **16-20**.
+  A full block is only 0 damage **with a shield**; without one it is half - the roll
+  line says so (`... — урон 0 (если есть щит; без щита — урон пополам)`), because the
+  bot cannot see a shield (a sheet is only a name plus the fourteen ratings).
   The die has 21 faces (0-20) so a **0** can come up. A post
   may add `если выпал крит. Урон, использую ваше заклинание` - the player writes the
   generic `ваше заклинание` instead of naming the spell, and the bot echoes the plan only
@@ -825,8 +828,16 @@ permission is missing. Probe that way before starting any long operation.
   example, duplicated for `/roll1` and `/roll2`.
 - **The player rolls their own defence.** Dodge and block are not rolled by a
   separate defender: the same `/roll1`, `/roll2` or `/rollall` that declares the
-  attack also throws crit, dodge and block. `COMBAT.resolution` and `COMBAT.playerRolls`
+  attack also throws crit and the defence. `COMBAT.resolution` and `COMBAT.playerRolls`
   say so, and the dice menu repeats it, so nobody waits for the defender to roll.
+- **Defence is a chain, not two independent rolls** (2026-10-04). The higher bonus
+  leads - `defenseOrder` in `bot/dice.js` compares `bonus(Сила)` and `bonus(Реакция)`,
+  Strength wins a tie - and the second defence is rolled **only when the first one
+  fails**. A block that holds (16-20) or a dodge that lands (16-20) ends the defence;
+  otherwise the other one gets its chance. So a strong sheet blocks then dodges, a
+  nimble one dodges then blocks, and the message never shows "block 0" next to "dodge
+  full damage". The returned array still keeps `ROLL_ORDER` (`[crit, block, dodge]`),
+  so a defence can be **missing** - read it by key, not by index.
 - The rules and the stat feats live **inside the bot** as data: `bot/rules/combat.js`
   and `bot/rules/feats.js`. `/rules` prints the same object the dice read, so the
   spoken rules and the rolled rules cannot drift. A feat opens **only at a rating
diff --git a/bot/dice.js b/bot/dice.js
index e91e17a..64edd30 100644
--- a/bot/dice.js
+++ b/bot/dice.js
@@ -6,11 +6,12 @@
 //   dodge -> Reaction   (уклонение)
 //
 // The die is 0-20 (21 faces), so a 0 can come up. The bands read the *total*
-// (raw die plus half a characteristic), the number the bot prints. Dodge and
-// block keep the general band (0-15 провал, 16-20 успех); the crit-damage roll
-// has its own five bands: 0-5 промах (+5 по тебе), 6-9 промах, 10-12 половина
-// урона, 13-18 обычная атака, 19-20 крит (урон ×2). `rollOnce` is exported so
-// tests can inject a fixed die.
+// (raw die plus half a characteristic), the number the bot prints. The
+// crit-damage roll has its own five bands: 0-5 промах (+5 по тебе), 6-9 промах,
+// 10-12 половина урона, 13-18 обычная атака, 19-20 крит (урон ×2). Defence is a
+// chain: the higher bonus goes first (block for a strong sheet, dodge for a
+// nimble one), and the second is rolled only when the first fails. `rollOnce` is
+// exported so tests can inject a fixed die.
 
 import { ROLLS, STAT_BY_KEY, bonus } from './stats.js';
 import { COMBAT } from './rules/combat.js';
@@ -25,43 +26,72 @@ export function rollOnce(sides = DIE, rng = Math.random) {
 // The order the three rolls are shown in.
 export const ROLL_ORDER = ['crit', 'block', 'dodge'];
 
-// Build the three results for one player sheet. `dice` lets a caller (a test, or
-// a replay) pin the raw numbers; otherwise they are rolled fresh.
+// Which defence is rolled first. The higher bonus leads - block for a strong
+// sheet, dodge for a nimble one - and Strength wins a tie, so a default sheet
+// blocks first. Both `bonus` calls are floored, so this is the same number the
+// roll adds.
+export function defenseOrder(sheet) {
+  const stats = sheet && sheet.stats ? sheet.stats : {};
+  const str = bonus(Number(stats.strength) || 0);
+  const rea = bonus(Number(stats.reaction) || 0);
+  return rea > str ? ['dodge', 'block'] : ['block', 'dodge'];
+}
+
+function makeRoll(key, raw, stats) {
+  const def = ROLLS[key];
+  const statKey = def.stat;
+  const statValue = Number(stats[statKey]) || 0;
+  const plus = bonus(statValue);
+  const total = raw + plus;
+  const cc = COMBAT.dice.crit;
+  const crit = key === 'crit' && total >= cc.crit;
+  const fumble = key === 'crit' && total <= cc.fumble;
+  const miss = key === 'crit' && total >= cc.miss && total < cc.half;
+  const half = key === 'crit' && total >= cc.half && total < cc.hit;
+  const hit = key === 'crit' && total >= cc.hit && total < cc.crit;
+  const dodgeSuccess = key === 'dodge' && total >= COMBAT.dice.dodge.success;
+  const blockSuccess = key === 'block' && total >= COMBAT.dice.block.success;
+  return {
+    key,
+    ru: def.ru,
+    statKey,
+    statRu: STAT_BY_KEY[statKey].ru,
+    statValue,
+    plus,
+    raw,
+    total,
+    crit,
+    fumble,
+    miss,
+    half,
+    hit,
+    dodgeSuccess,
+    blockSuccess
+  };
+}
+
+// Build the results for one player sheet. The crit-damage roll always happens;
+// the defence is a chain, so the second defence is rolled only when the first
+// one fails. `dice` lets a caller (a test, or a replay) pin the raw numbers;
+// otherwise they are rolled fresh. The returned array keeps ROLL_ORDER, so a
+// reader can index [crit, block, dodge] and a defence may be missing.
 export function rollSet(sheet, dice = null, rng = Math.random) {
   const stats = sheet && sheet.stats ? sheet.stats : {};
-  return ROLL_ORDER.map((key, i) => {
-    const def = ROLLS[key];
-    const statKey = def.stat;
-    const statValue = Number(stats[statKey]) || 0;
-    const plus = bonus(statValue);
-    const raw = dice && dice[i] != null ? Number(dice[i]) : rollOnce(DIE, rng);
-    const total = raw + plus;
-    const cc = COMBAT.dice.crit;
-    const crit = key === 'crit' && total >= cc.crit;
-    const fumble = key === 'crit' && total <= cc.fumble;
-    const miss = key === 'crit' && total >= cc.miss && total < cc.half;
-    const half = key === 'crit' && total >= cc.half && total < cc.hit;
-    const hit = key === 'crit' && total >= cc.hit && total < cc.crit;
-    const dodgeSuccess = key === 'dodge' && total >= COMBAT.dice.dodge.success;
-    const blockSuccess = key === 'block' && total >= COMBAT.dice.block.success;
-    return {
-      key,
-      ru: def.ru,
-      statKey,
-      statRu: STAT_BY_KEY[statKey].ru,
-      statValue,
-      plus,
-      raw,
-      total,
-      crit,
-      fumble,
-      miss,
-      half,
-      hit,
-      dodgeSuccess,
-      blockSuccess
-    };
-  });
+  const raw = (i) => (dice && dice[i] != null ? Number(dice[i]) : rollOnce(DIE, rng));
+  const [first, second] = defenseOrder(sheet);
+
+  const crit = makeRoll('crit', raw(0), stats);
+  const firstRoll = makeRoll(first, raw(1), stats);
+
+  // The first defence saves the character unless it failed outright.
+  const firstSaved = first === 'block'
+    ? firstRoll.total >= COMBAT.dice.block.partial
+    : firstRoll.dodgeSuccess;
+
+  const rolls = [crit, firstRoll];
+  if (!firstSaved) rolls.push(makeRoll(second, raw(2), stats));
+
+  return rolls.sort((a, b) => ROLL_ORDER.indexOf(a.key) - ROLL_ORDER.indexOf(b.key));
 }
 
 // The message the bot posts to the group.
@@ -84,7 +114,7 @@ export function formatRoll(sheet, results) {
         ? '  🛡️ уклонение удалось — атака промахнулась (урон 0)'
         : '  ⚠️ уклонение не удалось — урон полный';
     } else if (r.key === 'block') {
-      if (r.total >= COMBAT.dice.block.full) tail = '  🛡️ блок полный — урон 0';
+      if (r.total >= COMBAT.dice.block.full) tail = '  🛡️ блок полный — урон 0 (если есть щит; без щита — урон пополам)';
       else if (r.blockSuccess) tail = '  🛡️ блок частичный — урон пополам';
       else tail = '  ⚠️ блок не удался — урон полный';
     }
diff --git a/bot/menu.js b/bot/menu.js
index b856788..80f2b15 100644
--- a/bot/menu.js
+++ b/bot/menu.js
@@ -107,10 +107,10 @@ export function diceText() {
     '',
     'Три броска за раз:',
     `• Крит-урон — от Силы. 0–${c.fumble} — промах, по тебе +5 до конца раунда; ${c.miss}–${c.half - 1} — промах; ${c.half}–${c.hit - 1} — половина урона; ${c.hit}–${c.crit - 1} — обычная атака (просто урон); ${c.crit}–20 — крит (урон ×2).`,
-    `• Блок — от Силы. ${d.block.full}–20 полный (0 урона, нужен щит), ${d.block.partial}–${d.block.full - 1} частичный (урон пополам), 0–${d.block.partial - 1} — блок не удался (урон полный).`,
+    `• Блок — от Силы. ${d.block.full}–20 полный (урон 0 со щитом; без щита урон пополам), ${d.block.partial}–${d.block.full - 1} частичный (урон пополам), 0–${d.block.partial - 1} — блок не удался (урон полный).`,
     `• Уклонение — от Реакции. ${d.dodge.success}–20 — успех, атака промахнулась (урон 0), 0–${d.dodge.success - 1} — не удалось (урон полный).`,
     '',
-    'Всё это — крит, уклонение и блок — бросается одной твоей командой. Отдельно защиту кидать не нужно: уклонение и блок тоже твои.',
+    'Защита — цепочка: сначала та, у которой выше бонус (Сила → блок, Реакция → уклонение), вторая — только если первая не удалась. Отдельно защиту кидать не нужно: уклонение и блок тоже твои.',
     '',
     `Промах на крит-уроне (${fumbleRange}) — по тебе +5 до конца раунда.`,
     '',
diff --git a/bot/rules/combat.js b/bot/rules/combat.js
index ff03f6c..65421fd 100644
--- a/bot/rules/combat.js
+++ b/bot/rules/combat.js
@@ -28,9 +28,10 @@ export const COMBAT = {
   // defender.
   resolution: [
     'Атака объявляется в досягаемости и попадает автоматически — броска на попадание нет.',
-    'Уклонение бросает сам игрок — тем же /roll. Успех (16–20) — промах, урон 0.',
     'Крит-урон бросает сам игрок: 0–5 — промах, по тебе +5 до конца раунда; 6–9 — промах; 10–12 — половина урона; 13–18 — обычная атака; 19–20 — крит, урон ×2.',
-    'Блок бросает сам игрок — тем же /roll. 18–20 — урон 0 (нужен щит), 16–17 — урон пополам.',
+    'Защита — цепочка: сначала та, у которой выше бонус (Сила → блок, Реакция → уклонение). Вторая защита бросается только если первая не удалась.',
+    'Блок: 18–20 — полный (урон 0 со щитом; без щита урон пополам); 16–17 — частичный (урон пополам); 0–15 — не удался.',
+    'Уклонение: 16–20 — успех (урон 0); 0–15 — не удалось.',
     'Если крит удался — тот, кто его нанёс, делает одну контр-атаку (один раз, без цепочки).'
   ],
 
@@ -58,7 +59,7 @@ export const COMBAT = {
       full: 18,
       partial: 16,
       success: 16,
-      ru: 'Блок: 16–17 — частичный (урон пополам), 18–20 — полный (0 урона, только со щитом); 0–15 — блок не удался.'
+      ru: 'Блок: 18–20 — полный (урон 0 со щитом; без щита урон пополам), 16–17 — частичный (урон пополам); 0–15 — блок не удался.'
     }
   },
 
@@ -78,7 +79,7 @@ export const COMBAT = {
   // The player calls it with /roll1, /roll2 or /rollall, and a battle post ends
   // on one of those. All three dice - crit, dodge and block - come from that one
   // command, so the player rolls their own defence too.
-  playerRolls: 'Кубик кидает только игрок — за себя, командуя своим персонажем. Одной командой /roll1, /roll2 или /rollall он бросает сразу всё: крит, уклонение и блок. Бот не бросает за врагов, НПС или мир — он лишь отвечает на твою команду.',
+  playerRolls: 'Кубик кидает только игрок — за себя, командуя своим персонажем. Одной командой /roll1, /roll2 или /rollall он бросает крит-урон и защиту: блок и/или уклонение, смотря что первым. Бот не бросает за врагов, НПС или мир — он лишь отвечает на твою команду.',
 
   // How to write a battle post: one roll command per turn, naming the character.
   post: {
diff --git a/deploy/cloudflare/rp-bot/worker.js b/deploy/cloudflare/rp-bot/worker.js
index ec0ebc8..3fa7643 100644
--- a/deploy/cloudflare/rp-bot/worker.js
+++ b/deploy/cloudflare/rp-bot/worker.js
@@ -80,7 +80,7 @@ export default {
       // A quick liveness probe that does not touch Telegram. The rev is a deploy
       // marker: bump it on every behaviour change so the owner can confirm a
       // redeploy actually reached the live worker.
-      return json({ ok: true, rev: 15, service: 'deeprealm-rp-bot' });
+      return json({ ok: true, rev: 16, service: 'deeprealm-rp-bot' });
     }
 
     if (request.method !== 'POST') return new Response('Method Not Allowed', { status: 405 });
diff --git a/test/rp-bot.test.js b/test/rp-bot.test.js
index 286be74..63befe0 100644
--- a/test/rp-bot.test.js
+++ b/test/rp-bot.test.js
@@ -273,7 +273,39 @@ test('every block band states its result', () => {
   // +4, so totals 13 / 17 / 21 read as fail / partial / full.
   assert.match(formatRoll(sheet, rollSet(sheet, [17, 9, 20])), /Блок:  d21 = 9 → 9 \+ 4 = 13  ⚠️ блок не удался — урон полный/);
   assert.match(formatRoll(sheet, rollSet(sheet, [17, 13, 20])), /Блок:  d21 = 13 → 13 \+ 4 = 17  🛡️ блок частичный — урон пополам/);
-  assert.match(formatRoll(sheet, rollSet(sheet, [17, 17, 20])), /Блок:  d21 = 17 → 17 \+ 4 = 21  🛡️ блок полный — урон 0/);
+  assert.match(formatRoll(sheet, rollSet(sheet, [17, 17, 20])), /Блок:  d21 = 17 → 17 \+ 4 = 21  🛡️ блок полный — урон 0 \(если есть щит; без щита — урон пополам\)/);
+});
+
+test('a strong sheet blocks first and skips the dodge when the block holds', () => {
+  const sheet = { name: 'Грин', stats: { strength: 8, reaction: 4 } }; // +4 vs +2
+  // Block total 17 is a partial success, so the dodge is not rolled.
+  const held = formatRoll(sheet, rollSet(sheet, [4, 13, 15]));
+  assert.match(held, /Блок:  d21 = 13 → 13 \+ 4 = 17  🛡️ блок частичный/);
+  assert.doesNotMatch(held, /Уклонение/);
+  // A full block skips it too.
+  const full = formatRoll(sheet, rollSet(sheet, [4, 17, 15]));
+  assert.match(full, /Блок:  d21 = 17 → 17 \+ 4 = 21  🛡️ блок полный/);
+  assert.doesNotMatch(full, /Уклонение/);
+});
+
+test('a nimble sheet dodges first and skips the block when the dodge holds', () => {
+  const sheet = { name: 'Лиса', stats: { strength: 4, reaction: 8 } }; // +2 vs +4
+  const held = formatRoll(sheet, rollSet(sheet, [4, 15, 10]));
+  assert.match(held, /Уклонение:  d21 = 15 → 15 \+ 4 = 19  🛡️ уклонение удалось/);
+  assert.doesNotMatch(held, /Блок/);
+});
+
+test('the second defence appears only when the first one fails', () => {
+  // Strong sheet: block fails, so the dodge is rolled as the second chance.
+  const strong = { name: 'Грин', stats: { strength: 8, reaction: 4 } };
+  const s = formatRoll(strong, rollSet(strong, [4, 5, 15]));
+  assert.match(s, /Блок:  d21 = 5 → 5 \+ 4 = 9  ⚠️ блок не удался/);
+  assert.match(s, /Уклонение:  d21 = 15 → 15 \+ 2 = 17  🛡️ уклонение удалось — атака промахнулась \(урон 0\)/);
+  // Nimble sheet: dodge fails, so the block is rolled as the second chance.
+  const nimble = { name: 'Лиса', stats: { strength: 4, reaction: 8 } };
+  const n = formatRoll(nimble, rollSet(nimble, [4, 5, 17]));
+  assert.match(n, /Уклонение:  d21 = 5 → 5 \+ 4 = 9  ⚠️ уклонение не удалось — урон полный/);
+  assert.match(n, /Блок:  d21 = 17 → 17 \+ 2 = 19  🛡️ блок полный/);
 });
 
 test('the /menu dice help names every crit band and the block/dodge failure band', () => {
@@ -377,10 +409,12 @@ test('/rules prints the turn economy and the dice thresholds', async () => {
   assert.match(text, /10–12 — половина урона/);
   assert.match(text, /13–18 — обычная атака/);
   assert.match(text, /половина характеристики, округление вниз/);
+  // Defence is a chain: the higher bonus goes first, the second only on a fail.
+  assert.match(text, /Защита — цепочка/);
+  assert.match(text, /сначала та, у которой выше бонус/);
+  assert.match(text, /Вторая защита бросается только если первая не удалась/);
   // The player rolls their own defence, in the same command - not a separate
   // defender.
-  assert.match(text, /Уклонение бросает сам игрок/);
-  assert.match(text, /Блок бросает сам игрок/);
   assert.doesNotMatch(text, /Защитник бросает/);
 });
 
-- 
2.47.3


END PATCH


🤖 _(рассуждение)_ I'll start by checking the repository state.

🤖 _(рассуждение)_ Repo is at 32ceb18, which is later than ab28a0e. Now let me save the patch to /tmp/chain.patch.

🤖 _(рассуждение)_ Now let me apply the patch with git am:

🤖 _(рассуждение)_ Patch applied cleanly. Let me verify the commit and run the test suite to confirm everything works before pushing:

🤖 _(рассуждение)_ Commit applied. Let me run the relevant tests to verify the changes work:

🤖 _(рассуждение)_ There's a test failure. Let me see the full test output:

🤖 _(рассуждение)_ One test fails: `/roll in the group answers with three rolls`. It expected a dodge roll that the new chain logic legitimately omits when the block holds. Let me examine that test:

🤖 _(рассуждение)_ The test at line 358-370 asserts all three rolls appear, but with the new chain logic the dodge is legitimately omitted when the block holds. Let me check what SHEET/Аттар stats look like and whether this test is now fundamentally incompatible with the patch:

🤖 _(рассуждение)_ Аттар has Сила 8 (+4) and Реакция 6 (+3), so the block leads. With a random die, the block holds ~43% of the time and dodge is then skipped — that makes the pre-existing test "three rolls" flaky under the new chain behaviour. Let me verify by running the suite a few times and check for CI:

🤖 _(рассуждение)_ The patch applies cleanly, but I found a pre-existing test (`/roll in the group answers with three rolls`) is now **flaky** under the new chain logic: Аттар has Сила 8 (+4) vs Реакция 6 (+3), so block leads, and when the random block roll succeeds (~43% of runs), the dodge is legitimately skipped and the test's `assert.match(out.text, /Уклонение:/)` fails. It passed 2 of 3 runs.

Per your instructions, I'll apply/push the patch exactly as given and report this observation. Let me check the remote and push:

🤖 _(рассуждение)_ Pushed. Let me verify the remote state:

### 🤖 Ассистент  ·  2026-10-30 10:21:27

Done. Here's the report:

**Pushed commit hash: `[HEX_SECRET_REDACTED]`** (on `main`, remote confirmed at `4493712`)

Steps taken:
1. Repo was on `main` at `32ceb18` — later than `ab28a0e`, so the baseline check passed.
2. Saved the patch to `/tmp/chain.patch`.
3. `git am --keep-non-patch` applied cleanly as a single commit touching all 6 files (`bot/dice.js`, `bot/menu.js`, `bot/rules/combat.js`, `test/rp-bot.test.js`, `AGENTS.md`, `deploy/cloudflare/rp-bot/worker.js` rev 15 → 16).
4. Pushed with the token URL; the token worked (no rejection).

**⚠️ One thing you should know:** the existing test `/roll in the group answers with three rolls` (`test/rp-bot.test.js:358`) is now **flaky**. It asserts `/Уклонение:/` always appears, but under the new chain logic the dodge is legitimately skipped when the block holds first. The test character Аттар (Сила 8 → +4, Реакция 6 → +3) blocks first, and when the random block succeeds (~43% of runs), no dodge line is printed. I observed 55/55 pass in 2 runs and 54/55 (that one failure) in a third.

I deliberately did **not** modify the test since you asked to apply and push the patch as given — but recommend following up (e.g., in a separate commit/PR) with a fix like pinning `Math.random` high then low, or asserting "Блок:/Уклонение:/at least one defence" instead of "all three always present." I can make that fix if you'd like.

Note: the repo also has an untracked `.openhands/` directory, which I left untouched.

---

_Конец чата._
