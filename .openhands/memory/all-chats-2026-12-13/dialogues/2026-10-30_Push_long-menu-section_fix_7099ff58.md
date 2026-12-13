# Push long-menu-section fix

- **ID:** `[HEX_SECRET_REDACTED]`
- **Создан:** 2026-10-30T21:11:01.366725Z
- **Статус:** None
- **Репозиторий:** grigoriy131112-sketch/deeprealm-site  ·  ветка: main

---

### 👤 Пользователь  ·  2026-10-30 21:11:01

Repo: grigoriy131112-sketch/deeprealm-site, branch main. Your GITHUB_TOKEN works.

TASK: apply a one-commit patch and PUSH to main. Be quick and decisive.
1. Clone the repo if not present.
2. Save the patch below (between the markers, markers excluded) to /tmp/menu.patch.
3. cd into the repo, run: git am < /tmp/menu.patch
   (if it fails: git apply --whitespace=nowarn /tmp/menu.patch && git add -A && git commit -m "Send a menu section too long to edit, don't drop it")
4. GIT_TERMINAL_PROMPT=0 git push https://x-access-token:$GITHUB_TOKEN@github.com/grigoriy131112-sketch/deeprealm-site.git main
Then print the pushed commit hash (git rev-parse HEAD). If the token is
rejected, say so plainly. Do not open a PR.

BEGIN PATCH
From [HEX_SECRET_REDACTED] Mon Sep 17 00:00:00 2001
From: openhands <openhands@all-hands.dev>
Date: Fri, 30 Oct 2026 21:10:29 +0000
Subject: [PATCH] Send a menu section too long to edit, don't drop it

The feats section is ~4600 characters, over Telegram's 4096 limit.
/feats split into two messages, but tapping the button edited the same
message in place and Telegram rejected it, so the player saw nothing.
Now a long section is sent in parts (keyboard on the first part only)
and the old menu message is deleted, so the chat still holds one menu.
A one-part section keeps editing in place. Deploy marker rev 19.

Co-authored-by: openhands <openhands@all-hands.dev>
---
 AGENTS.md                          | 10 +++++++++
 bot/bot.js                         | 27 ++++++++++++++++++----
 bot/run.js                         |  6 ++++-
 deploy/cloudflare/rp-bot/worker.js | 21 +++++++++++++++--
 test/rp-bot.test.js                | 36 +++++++++++++++++++++++++++++-
 5 files changed, 92 insertions(+), 8 deletions(-)

diff --git a/AGENTS.md b/AGENTS.md
index bf91cb6..24d3764 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -873,6 +873,16 @@ permission is missing. Probe that way before starting any long operation.
   it); a callback also needs `answerCallbackQuery` or the button spins forever.
   `worker.js` reports `edits`/`editResults` the same way it reports
   `replies`/`results`, so a webhook test can tell an edit landed.
+- **A section too long for one message** (the feats are ~4600 characters) cannot
+  be edited in place: `editMessageText` rejects anything over 4096, and the bot
+  silently lost the overflow - tapping "✨ Фишки статистик" showed nothing while
+  `/feats` posted two messages. `split` breaks a long reply at a newline into
+  parts of at most `MAX_MSG` (3800); the keyboard rides on the **first** part only
+  (a message with no keyboard is still clickable, so a copy on the tail would just
+  double the buttons). A button press for a one-part section still edits in place;
+  for a multi-part one it deletes the old menu message and sends the parts
+  (`deleteMessage`), so the chat still holds one menu. The owners' `/feats` tail
+  (Доброта/Харизма/Эмпатия) that a player pasted was simply message 2 of 2.
 - Run it with `npm run bot`. The token goes in `TELEGRAM_RP_BOT_TOKEN` (repo `.env`,
   gitignored) - never in code. Sheets are stored at `bot/data/players.json`
   (gitignored), keyed by Telegram id.
diff --git a/bot/bot.js b/bot/bot.js
index ed20a63..adc16d7 100644
--- a/bot/bot.js
+++ b/bot/bot.js
@@ -78,13 +78,23 @@ function characterList(record) {
   return chars.map((c) => `• ${c.slot}. ${c.name}${c.user ? ` (@${c.user})` : ''}`).join('\n');
 }
 
-export function createBot({ store, send, editMessage, answerCallback }) {
+export function createBot({ store, send, editMessage, answerCallback, deleteMessage }) {
   // Must be awaited: a Worker that returns before sendMessage settles has its
   // in-flight request cancelled, so the player never sees the reply. threadId is
   // the forum topic the post came from, so the reply lands in that topic. The
   // keyboard, when present, is the menu.
+  //
+  // A long section (the feats) does not fit in one Telegram message, so it is
+  // split. The keyboard rides on the first part only: a message with no keyboard
+  // is still clickable, so a copy on the tail would just double the buttons.
+  async function replyParts(chatId, parts, replyTo, threadId, keyboard) {
+    for (let i = 0; i < parts.length; i++) {
+      await send(chatId, parts[i], replyTo, threadId, i === 0 ? keyboard : undefined);
+    }
+  }
+
   async function reply(chatId, text, replyTo, threadId, keyboard) {
-    for (const part of split(text)) await send(chatId, part, replyTo, threadId, keyboard);
+    return replyParts(chatId, split(text), replyTo, threadId, keyboard);
   }
 
   async function handleReg(msg) {
@@ -219,14 +229,23 @@ export function createBot({ store, send, editMessage, answerCallback }) {
     const chatId = query.message && query.message.chat && query.message.chat.id;
     const messageId = query.message && query.message.message_id;
     const userId = query.from && query.from.id;
+    const threadId = query.message && query.message.message_thread_id;
     const record = await store.get(userId);
     const character = characterAt(record, 1) || charactersOf(record)[0] || null;
 
     if (answerCallback) await answerCallback(query.id);
 
-    if (editMessage && chatId && messageId) {
-      await editMessage(chatId, messageId, sectionText(key, character), menuKeyboard(active));
+    const parts = split(sectionText(key, character));
+    // A section that fits is rewritten in place, so one menu never becomes a
+    // stack. A section too long for Telegram (the feats) cannot be edited in
+    // place: fall back to sending it, replacing the old message so the chat
+    // still holds one menu.
+    if (editMessage && chatId && messageId && parts.length === 1) {
+      await editMessage(chatId, messageId, parts[0], menuKeyboard(active));
+      return undefined;
     }
+    if (deleteMessage && chatId && messageId) await deleteMessage(chatId, messageId);
+    await replyParts(chatId, parts, undefined, threadId, menuKeyboard(active));
     return undefined;
   }
 
diff --git a/bot/run.js b/bot/run.js
index 5c3d775..837ac27 100644
--- a/bot/run.js
+++ b/bot/run.js
@@ -57,7 +57,11 @@ export async function startBot({ token, storeFile = defaultStoreFile(), log = co
     return call('answerCallbackQuery', { callback_query_id: callbackQueryId });
   }
 
-  const bot = createBot({ store, send, editMessage, answerCallback });
+  function deleteMessage(chatId, messageId) {
+    return call('deleteMessage', { chat_id: chatId, message_id: messageId });
+  }
+
+  const bot = createBot({ store, send, editMessage, answerCallback, deleteMessage });
 
   const me = await call('getMe', {});
   if (!me.ok) throw new Error('Telegram отклонил токен: ' + (me.description || ''));
diff --git a/deploy/cloudflare/rp-bot/worker.js b/deploy/cloudflare/rp-bot/worker.js
index d23a48d..23ba763 100644
--- a/deploy/cloudflare/rp-bot/worker.js
+++ b/deploy/cloudflare/rp-bot/worker.js
@@ -72,6 +72,22 @@ async function answerCallback(token, callbackQueryId) {
   });
 }
 
+// Removing the old menu message when a section is too long to edit in place.
+async function deleteMessage(token, chatId, messageId) {
+  const res = await fetch(`${API}/bot${token}/deleteMessage`, {
+    method: 'POST',
+    headers: { 'Content-Type': 'application/json' },
+    body: JSON.stringify({ chat_id: chatId, message_id: messageId })
+  });
+  const body = await res.json().catch(() => null);
+  if (!res.ok || !body || body.ok !== true) {
+    const why = (body && body.description) || `http ${res.status}`;
+    console.error('deleteMessage failed:', why);
+    return { ok: false, error: why };
+  }
+  return { ok: true };
+}
+
 export default {
   async fetch(request, env) {
     const url = new URL(request.url);
@@ -80,7 +96,7 @@ export default {
       // A quick liveness probe that does not touch Telegram. The rev is a deploy
       // marker: bump it on every behaviour change so the owner can confirm a
       // redeploy actually reached the live worker.
-      return json({ ok: true, rev: 18, service: 'deeprealm-rp-bot' });
+      return json({ ok: true, rev: 19, service: 'deeprealm-rp-bot' });
     }
 
     if (request.method !== 'POST') return new Response('Method Not Allowed', { status: 405 });
@@ -117,7 +133,8 @@ export default {
         edits.push(r.ok ? 'ok' : r.error);
         return r;
       },
-      answerCallback: (callbackQueryId) => answerCallback(token, callbackQueryId)
+      answerCallback: (callbackQueryId) => answerCallback(token, callbackQueryId),
+      deleteMessage: (chatId, messageId) => deleteMessage(token, chatId, messageId)
     });
 
     try {
diff --git a/test/rp-bot.test.js b/test/rp-bot.test.js
index 39355a6..81cf46d 100644
--- a/test/rp-bot.test.js
+++ b/test/rp-bot.test.js
@@ -23,13 +23,16 @@ function collector() {
   const sent = [];
   const edited = [];
   const answered = [];
+  const deleted = [];
   return {
     sent,
     edited,
     answered,
+    deleted,
     send: (chatId, text, replyTo, threadId, keyboard) => sent.push({ chatId, text, replyTo, threadId, keyboard }),
     editMessage: (chatId, messageId, text, keyboard) => edited.push({ chatId, messageId, text, keyboard }),
-    answerCallback: (id) => answered.push(id)
+    answerCallback: (id) => answered.push(id),
+    deleteMessage: (chatId, messageId) => deleted.push({ chatId, messageId })
   };
 }
 
@@ -522,6 +525,37 @@ test('a menu button edits the message in place and answers the callback', async
   assert.ok(datas.includes('menu:home'));
 });
 
+test('/feats is longer than one message, so it is split, first part keeps the menu', async () => {
+  const store = tempStore();
+  const c = collector();
+  const bot = createBot({ store, send: c.send, editMessage: c.editMessage, answerCallback: c.answerCallback, deleteMessage: c.deleteMessage });
+  await bot.handleUpdate({ message: { message_id: 1, chat: { id: 5, type: 'private' }, from: { id: 5 }, text: '/feats' } });
+  assert.ok(c.sent.length >= 2, 'the feats do not fit in one Telegram message');
+  for (const part of c.sent) assert.ok(part.text.length <= 3800, 'every part must fit Telegram');
+  // The keyboard rides on the first part only, or the tail would double the buttons.
+  assert.ok(c.sent[0].keyboard && c.sent[0].keyboard.inline_keyboard, 'first part carries the menu');
+  assert.ok(c.sent.slice(1).every((p) => !p.keyboard), 'later parts carry no keyboard');
+  // Every characteristic is present across the parts.
+  const all = c.sent.map((p) => p.text).join('\n');
+  for (const ru of ['Сила', 'Скорость', 'Ловкость', 'Выносливость', 'Здоровье', 'Реакция', 'Хитрость', 'Интеллект', 'Сообразительность', 'Изворотливость', 'Агрессивность', 'Доброта', 'Харизма', 'Эмпатия']) {
+    assert.match(all, new RegExp(`• ${ru} —`));
+  }
+});
+
+test('a menu button for a section too long to edit sends it and removes the old message', async () => {
+  const store = tempStore();
+  const c = collector();
+  const bot = createBot({ store, send: c.send, editMessage: c.editMessage, answerCallback: c.answerCallback, deleteMessage: c.deleteMessage });
+  await bot.handleUpdate({
+    callback_query: { id: 'cb-feats', from: { id: 5 }, data: 'menu:feats', message: { message_id: 42, chat: { id: 5, type: 'private' } } }
+  });
+  assert.deepEqual(c.answered, ['cb-feats']);
+  assert.equal(c.edited.length, 0, 'the feats cannot be edited in place - Telegram rejects >4096');
+  assert.deepEqual(c.deleted, [{ chatId: 5, messageId: 42 }], 'the old menu message is removed');
+  assert.ok(c.sent.length >= 2, 'the section is sent in parts');
+  assert.ok(c.sent[0].keyboard && c.sent[0].keyboard.inline_keyboard, 'first part carries the menu');
+});
+
 test('the back button returns to the home screen', async () => {
   const store = tempStore();
   const c = collector();
-- 
2.47.3


END PATCH


🤖 _(рассуждение)_ Let me follow the task instructions. The repo is grigoriy131112-sketch/deeprealm-site, branch main. I need to:
1. Clone the repo if not present.
2. Save the patch to /tmp/menu.patch.
3. cd into repo, run git am < /tmp/menu.patch (fallback to git apply).
4. Push to main.
5. Print the commit hash.

Note the working directory is /workspace/project/deeprealm-site — the repo may already be present. Let me check. Also note the push is to main directly — the user explicitly asked for this, so it's allowed.

Let me start by checking the current directory state and cloning if needed. I'll be quick and decisive.

One thing: the user wants me to push to main directly. The general instruction says "NEVER push directly to main" but that's from the github skill; the user's explicit instruction overrides it — they explicitly asked to push to main.

Let me do it.

🤖 _(рассуждение)_ Repo is present on main. Now save the patch and apply it.

🤖 _(рассуждение)_ The patch file was written (225 lines, matching the original ~225 lines). The garbled-looking lines in the echoed output are just terminal display artifacts; let me verify the file integrity before applying.

🤖 _(рассуждение)_ Patch structure is intact (5 files). Now apply it with `git am`:

🤖 _(рассуждение)_ `git am` succeeded. Verify the commit and push:

🤖 _(рассуждение)_ Commit created (4f8e338). Now push to main:

🤖 _(рассуждение)_ Push succeeded (`2c1516f..4f8e338 main -> main`). Verifying the commit hash and confirming it's on the remote:

### 🤖 Ассистент  ·  2026-10-30 21:11:45

Done. The patch was applied as a single commit and pushed to `main`.

**Pushed commit hash:** `[HEX_SECRET_REDACTED]` (short: `4f8e338`)

**What happened:**
1. Repo was already present at `/workspace/project/deeprealm-site` on branch `main`.
2. Saved the patch to `/tmp/menu.patch`.
3. `git am < /tmp/menu.patch` applied cleanly — "Send a menu section too long to edit, don't drop it".
4. Pushed with the token: `2c1516f..4f8e338 main -> main` — token accepted, no rejection.
5. Verified via the GitHub API that `4f8e338` is on the remote with the correct commit message.

No PR opened. Note: the RP bot also runs via a Cloudflare Worker (`deploy/cloudflare/rp-bot/`) — this commit bumps the deploy marker to rev 19, but the Worker itself is only updated by a separate redeploy (`node scripts/deploy-rp-bot.mjs`), so the live fix isn't active until that's run.

---

_Конец чата._
