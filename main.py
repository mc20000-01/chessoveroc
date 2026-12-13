<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Games</title>
<style>
:root { --bg: #1e1f22; --side: #2b2d31; --panel: #313338; --text: #dbdee1; --mut: #949ba4; --acc: #5865f2; --line: #3f4147; }
* { box-sizing: border-box; }
html, body { height: 100%; margin: 0; background: var(--bg); color: var(--text); font: 15px/1.4 system-ui, sans-serif; }
#login { max-width: 360px; margin: 12vh auto; padding: 24px; background: var(--panel); border-radius: 10px; }
#login h1 { margin: 0 0 6px; font-size: 22px; }
#login p { margin: 0 0 14px; color: var(--mut); }
input, button { font: inherit; color: var(--text); background: var(--bg); border: 1px solid var(--line); border-radius: 6px; padding: 9px 11px; }
button { background: var(--acc); border-color: var(--acc); cursor: pointer; }
#login input { width: 100%; margin-bottom: 10px; }
#login button { width: 100%; }
#err { color: #f23f42; min-height: 20px; margin-top: 8px; }
#app { display: flex; height: 100%; }
#app[hidden], #login[hidden] { display: none; }
nav { width: 210px; flex: none; background: var(--side); overflow-y: auto; padding: 10px 8px; }
nav h3 { margin: 12px 8px 4px; font-size: 12px; text-transform: uppercase; color: var(--mut); }
nav a { display: block; padding: 6px 10px; border-radius: 5px; color: var(--mut); cursor: pointer; }
nav a:hover { background: #35373c; color: var(--text); }
nav a.on { background: #404249; color: #fff; }
main { flex: 1; display: flex; flex-direction: column; min-width: 0; background: var(--panel); }
header { padding: 12px 16px; border-bottom: 1px solid var(--line); font-weight: 600; display: flex; justify-content: space-between; gap: 10px; }
header span { color: var(--mut); font-weight: 400; }
#msgs { flex: 1; overflow-y: auto; padding: 12px 16px; }
.msg { margin-bottom: 10px; }
.who { font-weight: 600; margin-right: 8px; }
.time { color: var(--mut); font-size: 12px; }
.body { word-break: break-word; }
.body pre { background: var(--bg); padding: 8px 10px; border-radius: 6px; overflow-x: auto; margin: 4px 0; }
.board { display: inline-block; line-height: 0; border-radius: 6px; overflow: hidden; margin-top: 4px; max-width: 100%; }
.row { display: flex; }
.row img { width: 44px; height: 44px; flex: none; display: block; }
.board.play img { cursor: pointer; }
form { display: flex; gap: 8px; padding: 12px 16px; border-top: 1px solid var(--line); }
form input { flex: 1; min-width: 0; }
@media (max-width: 640px) {
  #app { flex-direction: column; }
  nav { width: 100%; display: flex; flex-wrap: nowrap; overflow-x: auto; overflow-y: hidden; padding: 6px; }
  nav h3 { display: none; }
  nav a { white-space: nowrap; }
  .row img { width: 8.4vw; height: 8.4vw; }
}
</style>
</head>
<body>
<div id="login">
  <h1>Games</h1>
  <p>Pick a name to play or chat. Reuse it later on this device to keep your rating.</p>
  <input id="name" maxlength="20" placeholder="name (letters, numbers, - _)" autocomplete="off">
  <button id="go">Join</button>
  <div id="err"></div>
</div>
<div id="app" hidden>
  <nav id="chans"></nav>
  <main>
    <header><div id="title"></div><span id="me"></span></header>
    <div id="msgs"></div>
    <form id="form"><input id="inp" autocomplete="off" placeholder="Message"><button>Send</button></form>
  </main>
</div>
<script>
const $ = id => document.getElementById(id);
const state = { channels: [], msgs: {}, cur: localStorage.getItem("cur") || "chess", me: "", name: "", ws: null, ready: false };
const HINTS = { chess: "square (e2), then target (e4)", checkers: "square (c3), then target (d4)", connect4: "column 1-7", tictactoe: "cell 1-9" };

function esc(s) { return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
function baseOf(ch) { return ch.replace(/-(chat|watch)$/, ""); }
function kindOf(ch) { return ch === "leaderboard" ? "board" : ch.endsWith("-chat") ? "chat" : ch.endsWith("-watch") ? "watch" : "play"; }

function connect() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(proto + "://" + location.host + "/web");
  state.ws = ws;
  ws.onopen = () => ws.send(JSON.stringify({ cmd: "hello", name: state.name, token: localStorage.getItem("tok:" + state.name) || "" }));
  ws.onmessage = e => handle(JSON.parse(e.data));
  ws.onclose = () => { if (state.ready) setTimeout(connect, 1500); };
}

function handle(p) {
  if (p.cmd === "auth_error") { state.ready = false; $("err").textContent = p.val; $("login").hidden = false; $("app").hidden = true; return; }
  if (p.cmd === "welcome") {
    state.me = p.name; state.ready = true;
    localStorage.setItem("tok:" + state.name, p.token);
    localStorage.setItem("name", state.name);
    $("login").hidden = true; $("app").hidden = false; $("me").textContent = p.name;
    state.ws.send(JSON.stringify({ cmd: "channels_get" }));
    return;
  }
  if (p.cmd === "channels_get") { state.channels = p.val.map(c => c.name); drawNav(); drawMsgs(); return; }
  if (p.cmd === "message_new") {
    const list = state.msgs[p.channel] || (state.msgs[p.channel] = []);
    if (!list.some(m => m.id === p.message.id)) list.push(p.message);
    if (p.channel === state.cur) drawMsgs();
    return;
  }
  if (p.cmd === "message_delete") {
    const list = state.msgs[p.channel];
    if (list) state.msgs[p.channel] = list.filter(m => m.id !== p.id);
    if (p.channel === state.cur) drawMsgs();
  }
}

function drawNav() {
  const nav = $("chans");
  nav.innerHTML = "";
  const groups = {};
  state.channels.forEach(c => { (groups[c === "leaderboard" ? "leaderboard" : baseOf(c)] = groups[c === "leaderboard" ? "leaderboard" : baseOf(c)] || []).push(c); });
  Object.keys(groups).forEach(g => {
    const h = document.createElement("h3"); h.textContent = g; nav.appendChild(h);
    groups[g].forEach(c => {
      const a = document.createElement("a");
      a.textContent = c === "leaderboard" ? "leaderboard" : kindOf(c) === "play" ? "play" : kindOf(c);
      a.className = c === state.cur ? "on" : "";
      a.onclick = () => { state.cur = c; localStorage.setItem("cur", c); drawNav(); drawMsgs(); };
      nav.appendChild(a);
    });
  });
}

function fmt(text) {
  const parts = text.split("```");
  return parts.map((part, i) => {
    if (i % 2) return "<pre>" + esc(part.replace(/^\n/, "")) + "</pre>";
    return esc(part).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\n/g, "<br>");
  }).join("");
}

function tileMove(game, r, c) {
  if (game === "chess" || game === "checkers") return r >= 1 && r <= 8 && c >= 1 && c <= 8 ? "abcdefgh"[c - 1] + (9 - r) : null;
  if (game === "connect4") return c >= 0 && c <= 6 ? String(c + 1) : null;
  if (game === "tictactoe") return r >= 0 && r <= 2 && c >= 0 && c <= 2 ? String(r * 3 + c + 1) : null;
  return null;
}

function boardNode(content, channel) {
  const wrap = document.createElement("div");
  wrap.className = "board" + (kindOf(channel) === "play" ? " play" : "");
  content.trim().split("\n").forEach((line, r) => {
    const row = document.createElement("div");
    row.className = "row";
    [...line.matchAll(/<emoji:[^/>]+\/(\d+)>/g)].forEach((m, c) => {
      const img = document.createElement("img");
      img.src = "/emojis/" + m[1];
      img.draggable = false;
      if (kindOf(channel) === "play") img.onclick = () => {
        const mv = tileMove(baseOf(channel), r, c);
        if (mv) send(channel, mv);
      };
      row.appendChild(img);
    });
    wrap.appendChild(row);
  });
  return wrap;
}

function drawMsgs() {
  const box = $("msgs");
  const ch = state.cur;
  const kind = kindOf(ch);
  $("title").innerHTML = esc(ch) + (kind === "play" ? " <span>- " + (HINTS[baseOf(ch)] || "") + "</span>" : "");
  const list = state.msgs[ch] || [];
  const atBottom = box.scrollHeight - box.scrollTop - box.clientHeight < 80;
  box.innerHTML = "";
  list.forEach(m => {
    const el = document.createElement("div");
    el.className = "msg";
    const t = new Date((m.timestamp || 0) * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    el.innerHTML = '<div><span class="who">' + esc(m.user) + '</span><span class="time">' + t + "</span></div>";
    const body = document.createElement("div");
    body.className = "body";
    if (/^(<emoji:[^>]+>\n?)+$/.test(m.content.trim())) body.appendChild(boardNode(m.content, ch));
    else body.innerHTML = fmt(m.content);
    el.appendChild(body);
    box.appendChild(el);
  });
  const canSend = kind === "play" || kind === "chat";
  $("inp").disabled = !canSend;
  $("inp").placeholder = canSend ? (kind === "play" ? "Move, or: resign, leave, new (clicking the board works too)" : "Message") : "Read only";
  if (atBottom) box.scrollTop = box.scrollHeight;
}

function send(channel, content) {
  if (state.ws && state.ws.readyState === 1) state.ws.send(JSON.stringify({ cmd: "message_new", channel, content }));
}

$("form").onsubmit = e => {
  e.preventDefault();
  const v = $("inp").value.trim();
  if (v) send(state.cur, v);
  $("inp").value = "";
};

function join() {
  state.name = $("name").value.trim();
  $("err").textContent = "";
  if (!state.name) return;
  connect();
}
$("go").onclick = join;
$("name").onkeydown = e => { if (e.key === "Enter") join(); };
$("name").value = localStorage.getItem("name") || "";
</script>
</body>
</html>
