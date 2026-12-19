const WebSocket = require("ws");

function client(name) {
  const ws = new WebSocket("ws://127.0.0.1:8787");
  const inbox = [];
  ws.on("message", (raw) => inbox.push(JSON.parse(String(raw))));
  return new Promise((resolve, reject) => {
    ws.on("open", () => resolve({ name, ws, inbox }));
    ws.on("error", reject);
  });
}

function waitFor(client, predicate, label) {
  return new Promise((resolve, reject) => {
    const start = Date.now();
    const timer = setInterval(() => {
      const hit = client.inbox.find(predicate);
      if (hit) {
        clearInterval(timer);
        resolve(hit);
      } else if (Date.now() - start > 4000) {
        clearInterval(timer);
        reject(new Error(label + " timeout: " + JSON.stringify(client.inbox.slice(-3))));
      }
    }, 30);
  });
}

(async () => {
  const a = await client("甲");
  const b = await client("乙");
  a.ws.send(JSON.stringify({ type: "create", name: "甲", count: 2 }));
  const created = await waitFor(a, (msg) => msg.type === "state" && msg.room, "create");
  const code = created.room.code;
  b.ws.send(JSON.stringify({ type: "join", name: "乙", room: code }));
  await waitFor(b, (msg) => msg.type === "state" && msg.room && msg.room.players.length === 2, "join");
  a.ws.send(JSON.stringify({ type: "start" }));
  const startedA = await waitFor(a, (msg) => msg.game && msg.game.view, "start-a");
  const startedB = await waitFor(b, (msg) => msg.game && msg.game.view, "start-b");
  const first = startedA.game.yourTurn ? a : b;
  const second = first === a ? b : a;
  if (startedB.game.yourTurn === startedA.game.yourTurn) throw new Error("both clients think they have the turn");
  const colors = startedA.game.view.supply.filter((item) => item.key !== "息" && item.n > 0).slice(0, 3).map((item) => item.key);
  first.ws.send(JSON.stringify({ type: "move", move: { type: "take3", colors } }));
  const after = await waitFor(second, (msg) => msg.game && msg.game.yourTurn, "turn-pass");
  const hidden = after.game.view.players.find((player) => player.index !== after.game.seat);
  console.log(JSON.stringify({
    code,
    first: first.name,
    secondTurn: after.game.yourTurn,
    supplyLeft: after.game.view.supply.filter((item) => colors.includes(item.key)).map((item) => item.key + item.n),
    opponentReservedHidden: !hidden || hidden.reserved.every((card) => card.hidden || !card.name || card.name === "暗牌"),
  }));
  a.ws.close();
  b.ws.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
