# Push the feats narration/numbers

- **ID:** `[HEX_SECRET_REDACTED]`
- **Создан:** 2026-10-30T20:27:57.044520Z
- **Статус:** None
- **Репозиторий:** grigoriy131112-sketch/deeprealm-site  ·  ветка: main

---

### 👤 Пользователь  ·  2026-10-30 20:27:56

Repo: grigoriy131112-sketch/deeprealm-site, branch main. Your GITHUB_TOKEN works.

TASK: apply a one-commit patch and PUSH to main.
1. Confirm origin/main is 441d298.
2. Save the patch below (between the markers, markers excluded) to /tmp/feats.patch.
3. git am < /tmp/feats.patch
4. GIT_TERMINAL_PROMPT=0 git push https://x-access-token:$GITHUB_TOKEN@github.com/grigoriy131112-sketch/deeprealm-site.git main

It touches bot/rules/feats.js, bot/menu.js, test/rp-bot.test.js, AGENTS.md and
deploy/cloudflare/rp-bot/worker.js (rev 16 -> 17). Report the pushed commit hash,
or say plainly if the token is rejected.

BEGIN PATCH
From [HEX_SECRET_REDACTED] Mon Sep 17 00:00:00 2001
From: openhands <openhands@all-hands.dev>
Date: Fri, 30 Oct 2026 20:27:19 +0000
Subject: [PATCH] Show each feat's narration and numbers
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

The owner's stat table was only in the Telegram chat, never in the bot.
/feats now prints, under every characteristic, the narration (what the
stat is for), the maths (its numeric effect, "нет." when there is none)
and the feat itself - the roll output stays numbers-only.

Strength and Reaction carry the rating the narration needs (мин. 6);
elsewhere the narration has no threshold. The health formula is written
as Здоровье x 10, matching the owner's "8 = 80 ХП" example (the prose
said "+10", a slip).

Deploy marker rev 17.

Co-authored-by: openhands <openhands@all-hands.dev>
---
 AGENTS.md                          | 13 +++++++++--
 bot/menu.js                        |  6 ++++-
 bot/rules/feats.js                 | 36 ++++++++++++++++++++++++++----
 deploy/cloudflare/rp-bot/worker.js |  2 +-
 test/rp-bot.test.js                |  7 ++++++
 5 files changed, 56 insertions(+), 8 deletions(-)

diff --git a/AGENTS.md b/AGENTS.md
index 0ff3b45..bf91cb6 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -841,8 +841,17 @@ permission is missing. Probe that way before starting any long operation.
 - The rules and the stat feats live **inside the bot** as data: `bot/rules/combat.js`
   and `bot/rules/feats.js`. `/rules` prints the same object the dice read, so the
   spoken rules and the rolled rules cannot drift. A feat opens **only at a rating
-  of 10** (owner's rule) - 8 and 9 unlock nothing (`featFor` returns null below 10,
-  and the data carries a single `name`/`text` per characteristic). Turn economy is a **choice**:
+  of 10** (owner's rule) - 8 and 9 unlock nothing (`featFor` returns null below 10),
+  and the data carries a single `name`/`text` per characteristic.
+- **Each feat also shows its characteristic's narration and numbers** (2026-10-04):
+  `nar` (what the stat is for - doors, heavy weapons, tracking...), `math` (its
+  numeric effect, `нет.` when there is none), and `min` (the rating the narration
+  needs, where the owner asked for one - Strength and Reaction; absent elsewhere).
+  `/feats` prints `Нарратив:` / `Математика:` / `Фишка 10:` under every entry. The
+  narration stays **out of the dice output** (owner's rule): the roll shows only the
+  crit/block/dodge numbers. The health formula in the data is `Здоровье × 10`, which
+  matches the owner's "8 = 80 ХП" example; the owner's prose said "+10", a slip.
+- Turn economy is a **choice**:
   either an attack plus 2 partial actions, or no attack and 3 partial actions -
   never a full action and three partial ones (`COMBAT.turn.attack` /
   `COMBAT.turn.noAttack`). Movement is up to 2 cells per partial action. Mana is a
diff --git a/bot/menu.js b/bot/menu.js
index 80f2b15..45c5e85 100644
--- a/bot/menu.js
+++ b/bot/menu.js
@@ -89,7 +89,11 @@ export function featsText(record) {
   for (const s of STATS) {
     const f = FEATS[s.key];
     if (!f) continue;
-    lines.push('', `• ${s.ru} — «${f.name}»`, f.text);
+    const min = f.min ? ` (мин. ${f.min})` : '';
+    lines.push('', `• ${s.ru} — «${f.name}»${min}`);
+    if (f.nar) lines.push(`  Нарратив: ${f.nar}`);
+    if (f.math) lines.push(`  Математика: ${f.math}`);
+    lines.push(`  Фишка 10: ${f.text}`);
   }
   return lines.join('\n');
 }
diff --git a/bot/rules/feats.js b/bot/rules/feats.js
index a50a075..4de3fa9 100644
--- a/bot/rules/feats.js
+++ b/bot/rules/feats.js
@@ -1,83 +1,111 @@
 // The stat feats, one per characteristic.
 //
 // A feat opens only at a rating of 10 - the highest a characteristic can reach.
-// 8 and 9 no longer unlock anything: the owner wants feats to be a reward for a
-// perfect score, not for a merely high one. The bot keeps them so it can show a
-// player what their sheet unlocks (`/feats`), and so the combat rules can point at
-// the feat that bends them (Steel Grip disarms, Cat Balance ignores rough ground,
+// 8 and 9 unlock nothing: the owner wants feats to be a reward for a perfect
+// score, not for a merely high one. The bot keeps them so it can show a player
+// what their sheet unlocks (`/feats`), and so the combat rules can point at the
+// feat that bends them (Steel Grip disarms, Cat Balance ignores rough ground,
 // and so on).
 //
+// Each entry also carries what the characteristic does outside the feat:
+//   nar  - the narrative uses (doors, heavy weapons, tracking...)
+//   math - the numeric effect, when there is one ("нет" when there is not)
+//   min  - the rating the narration needs to work, where the owner asked for a
+//          number (Strength, Reaction). Absent means "no threshold".
+//
 // The text is the owner's, kept verbatim in Russian; only the keys are ours.
 
 export const FEATS = {
   strength: {
     ru: 'Сила',
     name: 'Стальной захват',
+    min: 6,
+    nar: 'Выбивание дверей, удержание врагов, ношение тяжестей, использование тяжёлого оружия.',
+    math: '+2 к урону в ближнем бою за каждое очко (Сила 8 = +16 урона).',
     text: 'Персонажа невозможно случайно обезоружить в бою (выбить оружие из рук), и он автоматически побеждает в любых пробах силы (вырвать предмет из рук, удержать дверь, борьба) против обычных людей и зверей без броска кубика.',
   },
   speed: {
     ru: 'Скорость',
     name: 'Мгновенный рывок',
+    nar: 'Инициатива в бою, побег, марш-броски.',
+    math: 'нет.',
     text: 'Персонаж всегда ходит первым в начале боя. Кроме того, один раз за сцену он может мгновенно сблизиться с врагом или, наоборот, отпрыгнуть на безопасное расстояние, игнорируя любые попытки его перехватить или заблокировать путь.',
   },
   agility: {
     ru: 'Ловкость',
     name: 'Кошачий баланс',
+    nar: 'Скрытность, карманные кражи, акробатика, стрельба из лука.',
+    math: '+2 к урону из лука/кинжалов за каждое очко.',
     text: 'Персонаж не получает штрафов к действиям от сложного окружения (качающаяся палуба, узкие балки, скользкий лёд). При падении с высоты до 5 метров он автоматически гасит инерцию и не получает урона от падения.',
   },
   stamina: {
     ru: 'Выносливость',
     name: 'Неутомимость',
+    nar: 'Сопротивление ядам, болезням, алкоголю, холоду, задержка дыхания.',
+    math: 'нет.',
     text: 'Персонаж не страдает от истощения, голода или холода во время небольших переходов. В бою он способен игнорировать боль: штрафы от полученных ран (например, кровотечение) не снижают его характеристики и не мешают действовать до конца сцены.',
   },
   health: {
     ru: 'Здоровье',
     name: 'Вопреки смерти',
+    nar: 'Общее состояние организма, сопротивляемость смертельным травмам.',
+    math: 'Максимальное ХП = Здоровье × 10 (Здоровье 8 = 80 ХП).',
     text: 'Один раз за игровую сессию, если персонаж получает смертельный урон (ХП падает ниже 0), он не умирает. Вместо этого он остаётся в сознании с 1 ХП и получает право на одно последнее действие (ударить, выпить зелье, убежать), после чего падает без сознания (с зельем восстановление сознания не теряется).',
   },
   reaction: {
     ru: 'Реакция',
     name: 'Отражение',
+    min: 6,
+    nar: 'Уклонение от стрел, парирование, оценка обстановки.',
+    math: '+2 к Защите (Броне) за каждое очко (Реакция 8 = +16 Защиты).',
     text: 'Персонаж чувствует опасность кожей. Первая атака по нему в каждом бою (даже из засады или со спины) автоматически считается промахом врага или парированием — урон 0.',
   },
   cunning: {
     ru: 'Хитрость',
     name: 'Лисий хвост',
+    nar: 'Ложь, манипуляции, маскировка мотивов, подделка.',
     text: 'Твою ложь невозможно отличить от правды обычными методами. Чтобы понять, что ты врёшь, NPC должен использовать магию (это касается не только заклинаний).',
   },
   intellect: {
     ru: 'Интеллект',
     name: 'Энциклопедист',
+    nar: 'Лор, языки, алхимия, расследования, оценка стоимости.',
     text: 'При взгляде на монстра, артефакт или растение ГМ обязан выдать тебе скрытую информацию (слабое место, рецепт, историю) просто так.',
   },
   wits: {
     ru: 'Сообразительность',
     name: 'Эврика!',
+    nar: 'Импровизация, смекалка в стрессе, использование окружения.',
     text: 'Один раз за сессию можно заявить ГМу: «Я предусмотрел это и положил в карман [нужный мелкий предмет]». ГМ обязан это одобрить, если предмет реалистичен.',
   },
   evasion: {
     ru: 'Изворотливость',
     name: 'Скользкий тип',
+    nar: 'Уход от ответов, снятие подозрений, поиск лазеек.',
     text: 'Если тебя поймали на месте мелкого преступления, ты всегда можешь свалить вину на обстоятельства. Тебя крайне сложно арестовать без железных улик.',
   },
   aggression: {
     ru: 'Агрессивность',
     name: 'Аура страха',
+    nar: 'Запугивание, жёсткий допрос, моральное давление.',
     text: 'Слабые враги (бродячие псы, гоблины, трусливые бандиты) при виде твоего обнажённого оружия сбегают, теряя 50% монет и одну рандомную вещь (если есть).',
   },
   kindness: {
     ru: 'Доброта',
     name: 'Светлая душа',
+    nar: 'Доверие народа, успокоение раненых, сопротивление тёмной магии.',
     text: 'Дикие животные не нападают на тебя первыми. Простолюдины всегда готовы накормить, дать ночлег и дать что-нибудь бесплатно.',
   },
   charisma: {
     ru: 'Харизма',
     name: 'Серебряный язык',
+    nar: 'Убеждение, торг, лидерство, вдохновение.',
     text: 'Ты всегда получаешь скидку 25% у любых торговцев. Стража готова «закрыть глаза» на твои мелкие проступки, если ты красиво извинишься.',
   },
   empathy: {
     ru: 'Эмпатия',
     name: 'Зеркало души',
+    nar: 'Чтение эмоций, понимание скрытых мотивов, чувство лжи.',
     text: 'В диалоге с любым NPC ты можешь мысленно «сканировать» его. ГМ обязан сказать тебе одну из трёх вещей: чего этот человек боится, чего он желает или врёт ли он.',
   }
 };
diff --git a/deploy/cloudflare/rp-bot/worker.js b/deploy/cloudflare/rp-bot/worker.js
index 3fa7643..81e7cc4 100644
--- a/deploy/cloudflare/rp-bot/worker.js
+++ b/deploy/cloudflare/rp-bot/worker.js
@@ -80,7 +80,7 @@ export default {
       // A quick liveness probe that does not touch Telegram. The rev is a deploy
       // marker: bump it on every behaviour change so the owner can confirm a
       // redeploy actually reached the live worker.
-      return json({ ok: true, rev: 16, service: 'deeprealm-rp-bot' });
+      return json({ ok: true, rev: 17, service: 'deeprealm-rp-bot' });
     }
 
     if (request.method !== 'POST') return new Response('Method Not Allowed', { status: 405 });
diff --git a/test/rp-bot.test.js b/test/rp-bot.test.js
index 9d6583c..3b1b3cb 100644
--- a/test/rp-bot.test.js
+++ b/test/rp-bot.test.js
@@ -477,6 +477,13 @@ test('/feats lists every characteristic and the player\'s own', async () => {
   assert.match(text, /Мгновенный рывок/);
   assert.match(text, /Твои открытые/);
   assert.match(text, /только на характеристику 10/);
+  // Every feat now carries the owner's narration, its numbers, and the rating
+  // the narration needs where there is one.
+  assert.match(text, /Нарратив: Выбивание дверей/);
+  assert.match(text, /Математика: \+2 к урону в ближнем бою/);
+  assert.match(text, /Математика: Максимальное ХП = Здоровье × 10/);
+  assert.match(text, /Стальной захват» \(мин\. 6\)/);
+  assert.match(text, /Отражение» \(мин\. 6\)/);
 });
 
 test('/feats opens nothing at 8 or 9', async () => {
-- 
2.47.3


END PATCH


> 🔧 **terminal**  ·  2026-10-30 20:28:03
> `{"command": "cd /workspace/project/deeprealm-site && git status && git remote -v && git fetch origin && git rev-parse origin/main && git rev-parse HEAD", "is_input": false, "timeout": null, "reset": false, "kind": "TerminalAction"}`

<details><summary>📎 результат terminal</summary>

```
{"content": [{"cache_prompt": false, "type": "text", "text": "On branch main\nYour branch is up to date with 'origin/main'.\n\nUntracked files:\n  (use \"git add <file>...\" to include in what will be committed)\n        .openhands/\n\nnothing added to commit but untracked files present (use \"git add\" to track)\norigin  https://<secret-hidden>@github.com/grigoriy131112-sketch/deeprealm-site.git (fetch)\norigin  https://<secret-hidden>@github.com/grigoriy131112-sketch/deeprealm-site.git (push)\n441d298a53515321694fa3904ba39a91742817a1\n441d298a53515321694fa3904ba39a91742817a1"}], "is_error": false, "command": "cd /workspace/project/deeprealm-site && git status && git remote -v && git fetch origin && git rev-parse origin/main && git rev-parse HEAD", "exit_code": 0, "timeout": false, "metadata": {"exit_code": 0, "pid": -1, "username": "openhands", "hostname": "runtime-tqnttssajyxzotko-67f4dcb96b-kv27x", "working_dir": "/workspace/project/deeprealm-site", "py_interpreter_path": "/usr/local/bin/python", "prefix": "", "suffix": "\n[The command completed with exit code 0.]"}, "full_output_save_dir": "/workspace/conversations/[HEX_SECRET_REDACTED]/observations", "kind": "TerminalObservation"}
```
</details>

---

_Конец чата._
