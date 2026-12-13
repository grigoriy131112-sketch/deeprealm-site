# Push the crit-band patch

- **ID:** `[HEX_SECRET_REDACTED]`
- **Создан:** 2026-10-29T19:28:01.949699Z
- **Статус:** None
- **Репозиторий:** grigoriy131112-sketch/deeprealm-site  ·  ветка: main

---

### 👤 Пользователь  ·  2026-10-29 19:28:01

Repo: grigoriy131112-sketch/deeprealm-site, branch main. Your GITHUB_TOKEN works.

TASK: apply a prepared patch, test, commit, and PUSH to main.
1. Confirm HEAD is [HEX_SECRET_REDACTED].
2. Save the patch below (between the markers, markers excluded) to /tmp/crit.patch.
3. git apply --whitespace=nowarn /tmp/crit.patch   (or: patch -p1 < /tmp/crit.patch)
4. npm test   (expect 268 pass, 0 fail)
5. git commit -am "Give the crit-damage roll its own five bands"
   (add Co-authored-by: openhands <openhands@all-hands.dev>)
6. GIT_TERMINAL_PROMPT=0 git push https://x-access-token:$GITHUB_TOKEN@github.com/grigoriy131112-sketch/deeprealm-site.git main

It changes the crit-damage roll bands in bot/rules/combat.js, bot/dice.js,
bot/menu.js and test/rp-bot.test.js: 0-5 промах (+5), 6-9 промах, 10-12 половина
урона, 13-18 обычная атака, 19-20 крит. Report the pushed commit hash. If the
token is empty/rejected, say so plainly.

BEGIN PATCH
diff --git a/AGENTS.md b/AGENTS.md
index ab8e45e..c8f88d4 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -811,11 +811,13 @@ permission is missing. Probe that way before starting any long operation.
   (`COMBAT.playerRolls`). `/rules` and the menu both say so.
 - An attack **always lands**; the dice decide only crit, block and dodge. The
   thresholds are read on the **total** (raw die plus half a characteristic), which is
-  the number the bot prints. The owner's bands are **0-15 = провал (fumble)** and
-  **16-20 = успех (success)**; on the crit roll the success band splits into
-  **16-18 ordinary hit** (just damage) and **19-20 crit** (damage x2). Block is
-  **18-20 full / 16-17 partial**, dodge succeeds on **16-20** (`COMBAT.dice`,
-  `bot/dice.js` `rollSet`). The die has 21 faces (0-20) so a **0** can come up. A post
+  the number the bot prints. Dodge and block keep the general band **0-15 = провал**
+  and **16-20 = успех**. The crit-damage roll has its own five bands:
+  **0-5 промах (+5 по тебе)**, **6-9 промах**, **10-12 половина урона**,
+  **13-18 обычная атака**, **19-20 крит (урон ×2)** (`COMBAT.dice.crit`, each field
+  the lower bound of its band; `bot/dice.js` `rollSet` sets `fumble`/`miss`/`half`/
+  `hit`/`crit`). Block is **18-20 full / 16-17 partial**, dodge succeeds on **16-20**.
+  The die has 21 faces (0-20) so a **0** can come up. A post
   may add `если выпал крит. Урон, использую ваше заклинание` - the player writes the
   generic `ваше заклинание` instead of naming the spell, and the bot echoes the plan only
   when the crit roll lands (`bot/parse.js` `extractConditional`, which also trims a
diff --git a/bot/dice.js b/bot/dice.js
index ce42ed9..2e1719a 100644
--- a/bot/dice.js
+++ b/bot/dice.js
@@ -5,11 +5,12 @@
 //   block -> Strength   (блок)
 //   dodge -> Reaction   (уклонение)
 //
-// The die is 0-20 (21 faces), so a 0 can come up. The owner's bands read the
-// *total* (raw die plus half a characteristic), the number the bot prints: 0-15 is
-// a fumble and 16-20 is a success. On the crit roll the success band splits once
-// more - 16-18 an ordinary hit, 19-20 a crit (doubling the damage). `rollOnce` is
-// exported so tests can inject a fixed die.
+// The die is 0-20 (21 faces), so a 0 can come up. The bands read the *total*
+// (raw die plus half a characteristic), the number the bot prints. Dodge and
+// block keep the general band (0-15 провал, 16-20 успех); the crit-damage roll
+// has its own five bands: 0-5 промах (+5 по тебе), 6-9 промах, 10-12 половина
+// урона, 13-18 обычная атака, 19-20 крит (урон ×2). `rollOnce` is exported so
+// tests can inject a fixed die.
 
 import { ROLLS, STAT_BY_KEY, bonus } from './stats.js';
 import { COMBAT } from './rules/combat.js';
@@ -35,9 +36,13 @@ export function rollSet(sheet, dice = null, rng = Math.random) {
     const plus = bonus(statValue);
     const raw = dice && dice[i] != null ? Number(dice[i]) : rollOnce(DIE, rng);
     const total = raw + plus;
-    const crit = key === 'crit' && total >= COMBAT.dice.crit.crit;
-    const fumble = key === 'crit' && total <= COMBAT.dice.crit.fumble;
-    const success = total >= COMBAT.dice.crit.success;
+    const cc = COMBAT.dice.crit;
+    const crit = key === 'crit' && total >= cc.crit;
+    const fumble = key === 'crit' && total <= cc.fumble;
+    const miss = key === 'crit' && total >= cc.miss && total < cc.half;
+    const half = key === 'crit' && total >= cc.half && total < cc.hit;
+    const hit = key === 'crit' && total >= cc.hit && total < cc.crit;
+    const success = total >= cc.success;
     const dodgeSuccess = key === 'dodge' && total >= COMBAT.dice.dodge.success;
     const blockSuccess = key === 'block' && total >= COMBAT.dice.block.success;
     return {
@@ -51,6 +56,9 @@ export function rollSet(sheet, dice = null, rng = Math.random) {
       total,
       crit,
       fumble,
+      miss,
+      half,
+      hit,
       success,
       dodgeSuccess,
       blockSuccess
@@ -69,7 +77,9 @@ export function formatRoll(sheet, results) {
     let tail = '';
     if (r.key === 'crit') {
       if (r.crit) tail = `  💥 КРИТ ×${COMBAT.dice.crit.multiplier}`;
-      else if (r.fumble) tail = '  ⚠️ провал (+5 по тебе)';
+      else if (r.fumble) tail = '  ⚠️ промах (+5 по тебе)';
+      else if (r.miss) tail = '  ⚠️ промах';
+      else if (r.half) tail = '  ➗ половина урона';
       else tail = '  ✅ обычная атака';
     } else if (r.key === 'dodge') {
       tail = r.dodgeSuccess
diff --git a/bot/menu.js b/bot/menu.js
index 1cd647e..b856788 100644
--- a/bot/menu.js
+++ b/bot/menu.js
@@ -96,7 +96,8 @@ export function featsText(record) {
 
 export function diceText() {
   const d = COMBAT.dice;
-  const fumbleRange = d.crit.fumble >= d.crit.crit ? String(d.crit.fumble) : `0–${d.crit.fumble}`;
+  const c = d.crit;
+  const fumbleRange = c.fumble >= c.crit ? String(c.fumble) : `0–${c.fumble}`;
   return [
     '🎲 Кубик и команды',
     '',
@@ -105,13 +106,13 @@ export function diceText() {
     d.band,
     '',
     'Три броска за раз:',
-    `• Крит-урон — от Силы. 0–${d.crit.fumble} — провал, ${d.crit.fumble + 1}–${d.crit.crit - 1} — обычная атака (просто урон), ${d.crit.crit}–20 — крит (урон ×2).`,
+    `• Крит-урон — от Силы. 0–${c.fumble} — промах, по тебе +5 до конца раунда; ${c.miss}–${c.half - 1} — промах; ${c.half}–${c.hit - 1} — половина урона; ${c.hit}–${c.crit - 1} — обычная атака (просто урон); ${c.crit}–20 — крит (урон ×2).`,
     `• Блок — от Силы. ${d.block.full}–20 полный (0 урона, нужен щит), ${d.block.partial}–${d.block.full - 1} частичный (урон пополам), 0–${d.block.partial - 1} — блок не удался (урон полный).`,
     `• Уклонение — от Реакции. ${d.dodge.success}–20 — успех, атака промахнулась (урон 0), 0–${d.dodge.success - 1} — не удалось (урон полный).`,
     '',
     'Всё это — крит, уклонение и блок — бросается одной твоей командой. Отдельно защиту кидать не нужно: уклонение и блок тоже твои.',
     '',
-    `Провал (${fumbleRange}) — по тебе +5 до конца раунда.`,
+    `Промах на крит-уроне (${fumbleRange}) — по тебе +5 до конца раунда.`,
     '',
     'Кубик кидает только игрок — за своего персонажа. Бот не бросает за врагов или НПС.',
     '',
diff --git a/bot/rules/combat.js b/bot/rules/combat.js
index f92601d..6694ac1 100644
--- a/bot/rules/combat.js
+++ b/bot/rules/combat.js
@@ -29,7 +29,7 @@ export const COMBAT = {
   resolution: [
     'Атака объявляется в досягаемости и попадает автоматически — броска на попадание нет.',
     'Уклонение бросает сам игрок — тем же /roll. Успех (16–20) — промах, урон 0.',
-    'Крит-урон бросает сам игрок. 19–20 — урон ×2.',
+    'Крит-урон бросает сам игрок: 0–5 — промах, по тебе +5 до конца раунда; 6–9 — промах; 10–12 — половина урона; 13–18 — обычная атака; 19–20 — крит, урон ×2.',
     'Блок бросает сам игрок — тем же /roll. 18–20 — урон 0 (нужен щит), 16–17 — урон пополам.',
     'Если крит удался — тот, кто его нанёс, делает одну контр-атаку (один раз, без цепочки).'
   ],
@@ -37,10 +37,23 @@ export const COMBAT = {
   dice: {
     // 21 values, 0 through 20, so a 0 can come up.
     die: 21,
-    // The owner's bands: 0–15 is a fumble, 16–20 is a success. The crit roll
-    // splits the success band further: 16–18 an ordinary hit, 19–20 a crit.
+    // The general band for dodge and block: 0–15 is a failure, 16–20 a success.
+    // The crit roll splits this further (see `crit` below).
     band: 'Бросок — 0–20 плюс половина характеристики: 0–15 — провал, 16–20 — успех.',
-    crit: { crit: 19, fumble: 15, success: 16, multiplier: 2, ru: 'Крит-урон: 0–15 — провал, по тебе +5 до конца раунда; 16–18 — обычная атака, просто урон; 19–20 — крит, урон ×2.' },
+    // The owner's crit-damage bands, read on the total: 0–5 a fumble that costs
+    // you +5 for the round, 6–9 a plain miss, 10–12 half damage, 13–18 an ordinary
+    // hit, 19–20 a crit that doubles the damage. Each field is the lower bound of
+    // its band; `miss` and up are also the boundary the band above ends at.
+    crit: {
+      fumble: 5,
+      miss: 6,
+      half: 10,
+      hit: 13,
+      crit: 19,
+      success: 13,
+      multiplier: 2,
+      ru: 'Крит-урон: 0–5 — промах, по тебе +5 до конца раунда; 6–9 — промах; 10–12 — половина урона; 13–18 — обычная атака; 19–20 — крит, урон ×2.'
+    },
     dodge: { success: 16, ru: 'Уклонение: 16–20 — успех, атака промахнулась (урон 0); 0–15 — не удалось.' },
     block: {
       full: 18,
diff --git a/test/rp-bot.test.js b/test/rp-bot.test.js
index e987b18..286be74 100644
--- a/test/rp-bot.test.js
+++ b/test/rp-bot.test.js
@@ -191,29 +191,55 @@ test('a crit total of 19 or 20 marks the crit', () => {
   assert.equal(rollSet(sheet, [20, 1, 1])[1].crit, false);
 });
 
-test('a crit total of 0-15 is the fumble, 16 is not', () => {
-  const sheet = { name: 'Аттар', stats: { strength: 8, reaction: 6 } };
-  // Strength 8 -> +4. The threshold is on the total, the number the bot prints.
-  assert.equal(rollSet(sheet, [0, 1, 1])[0].fumble, true); // 4 - a 0 can come up
-  assert.equal(rollSet(sheet, [11, 1, 1])[0].fumble, true); // 15
-  assert.equal(rollSet(sheet, [12, 1, 1])[0].fumble, false); // 16
-  // Only the crit roll can fumble.
-  assert.equal(rollSet(sheet, [1, 1, 1])[1].fumble, false);
-});
-
-test('the owner\'s 11-total roll now falls in the 0-15 fumble band', () => {
-  // Strength 6 -> +3. Raw 8 totals 11, which is a fumble under the new band.
+test('crit bands: 0-5 fumble, 6-9 miss, 10-12 half, 13-18 hit, 19-20 crit', () => {
+  const sheet = { name: 'Аттар', stats: { strength: 8, reaction: 6 } }; // +4
+  const band = (raw) => {
+    const c = rollSet(sheet, [raw, 1, 1])[0];
+    if (c.crit) return 'crit';
+    if (c.fumble) return 'fumble';
+    if (c.miss) return 'miss';
+    if (c.half) return 'half';
+    if (c.hit) return 'hit';
+    return '?';
+  };
+  // total = raw + 4
+  assert.equal(band(0), 'fumble'); // 4
+  assert.equal(band(1), 'fumble'); // 5
+  assert.equal(band(2), 'miss');   // 6
+  assert.equal(band(5), 'miss');   // 9
+  assert.equal(band(6), 'half');   // 10
+  assert.equal(band(8), 'half');   // 12
+  assert.equal(band(9), 'hit');    // 13
+  assert.equal(band(14), 'hit');   // 18
+  assert.equal(band(15), 'crit');  // 19
+  assert.equal(band(16), 'crit');  // 20
+  // Only the crit roll carries these bands.
+  const dodge = rollSet(sheet, [1, 1, 1])[2];
+  assert.equal(dodge.fumble, false);
+  assert.equal(dodge.miss, false);
+  assert.equal(dodge.half, false);
+  assert.equal(dodge.hit, false);
+});
+
+test('an 11-total crit roll is half damage, not a fumble', () => {
+  // Strength 6 -> +3. Raw 8 totals 11, which is the 10-12 half-damage band.
   const sheet = { name: 'Грин', stats: { strength: 6, reaction: 4 } };
   const [crit] = rollSet(sheet, [8, 7, 8]);
   assert.equal(crit.total, 11);
-  assert.equal(crit.fumble, true);
-  assert.equal(crit.crit, false);
+  assert.equal(crit.half, true);
+  assert.equal(crit.fumble, false);
+  assert.equal(crit.miss, false);
+  assert.equal(crit.hit, false);
 });
 
-test('formatRoll marks the fumble on a low crit total', () => {
-  const sheet = { name: 'Аттар', stats: { strength: 8, reaction: 6 } };
-  const text = formatRoll(sheet, rollSet(sheet, [5, 9, 20]));
-  assert.match(text, /Крит-урон:  d21 = 5 → 5 \+ 4 = 9  ⚠️ провал/);
+test('formatRoll names each crit band in the roll message', () => {
+  const sheet = { name: 'Аттар', stats: { strength: 8, reaction: 6 } }; // +4
+  const line = (raw) => formatRoll(sheet, rollSet(sheet, [raw, 9, 20])).split('\n')[1];
+  assert.match(line(0), /d21 = 0 → 0 \+ 4 = 4  ⚠️ промах \(\+5 по тебе\)/);
+  assert.match(line(3), /d21 = 3 → 3 \+ 4 = 7  ⚠️ промах$/);
+  assert.match(line(7), /d21 = 7 → 7 \+ 4 = 11  ➗ половина урона/);
+  assert.match(line(10), /d21 = 10 → 10 \+ 4 = 14  ✅ обычная атака/);
+  assert.match(line(15), /d21 = 15 → 15 \+ 4 = 19  💥 КРИТ/);
 });
 
 test('formatRoll labels an ordinary hit between fumble and crit', () => {
@@ -250,8 +276,13 @@ test('every block band states its result', () => {
   assert.match(formatRoll(sheet, rollSet(sheet, [17, 17, 20])), /Блок:  d21 = 17 → 17 \+ 4 = 21  🛡️ блок полный — урон 0/);
 });
 
-test('the /menu dice help names the failure band for block and dodge', () => {
+test('the /menu dice help names every crit band and the block/dodge failure band', () => {
   const text = diceText();
+  assert.match(text, /Крит-урон — от Силы\. 0–5 — промах, по тебе \+5/);
+  assert.match(text, /6–9 — промах/);
+  assert.match(text, /10–12 — половина урона/);
+  assert.match(text, /13–18 — обычная атака/);
+  assert.match(text, /19–20 — крит \(урон ×2\)/);
   assert.match(text, /Блок — от Силы\. 18–20 полный/);
   assert.match(text, /0–15 — блок не удался/);
   assert.match(text, /Уклонение — от Реакции\. 16–20 — успех/);
@@ -342,8 +373,9 @@ test('/rules prints the turn economy and the dice thresholds', async () => {
   assert.match(text, /атака и 2 неполных действия/);
   assert.match(text, /без атаки — 3 неполных действия/);
   assert.match(text, /19–20 — крит, урон ×2/);
-  assert.match(text, /0–15 — провал/);
-  assert.match(text, /16–18 — обычная атака/);
+  assert.match(text, /0–5 — промах, по тебе \+5/);
+  assert.match(text, /10–12 — половина урона/);
+  assert.match(text, /13–18 — обычная атака/);
   assert.match(text, /половина характеристики, округление вниз/);
   // The player rolls their own defence, in the same command - not a separate
   // defender.

END PATCH


🤖 _(рассуждение)_ HEAD matches. Let me save the patch and verify it applies.

🤖 _(рассуждение)_ The patch file was written. Some characters look odd in terminal output (likely emoji/unicode rendering), so let me verify integrity with `git apply --check`:

🤖 _(рассуждение)_ Patch applies cleanly. Now apply it:

🤖 _(рассуждение)_ Applied cleanly. Let me quickly double-check the Unicode content landed correctly (the terminal display looked garbled), then run the tests:

🤖 _(рассуждение)_ Unicode intact. Now run the test suite:

🤖 _(рассуждение)_ Tests failed — let me see the full output to understand why:

🤖 _(рассуждение)_ Let me see the summary and the failures:

🤖 _(рассуждение)_ Four test *files* are failing at load time (`'test failed'` with no individual test failures) — that suggests an import/parse error. Let me investigate:

🤖 _(рассуждение)_ The failures are just missing dependencies — `express` isn't installed in this environment. Let me install dependencies and re-run:

🤖 _(рассуждение)_ 268 pass, 0 fail — exactly as expected. Now commit and push:

🤖 _(рассуждение)_ Committed. Let me verify the commit message has the Co-authored-by trailer, then push:

🤖 _(рассуждение)_ Push succeeded. Let me confirm the commit is on the remote:

🤖 _(рассуждение)_ All steps complete and verified. Let me record a brief note in the project daily log:

---

_Конец чата._
