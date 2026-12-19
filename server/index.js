const http = require("http");
const os = require("os");
const { WebSocketServer } = require("ws");
const engine = require("../miniprogram/utils/game.js");

const PORT = Number(process.env.PORT || 8787);
const rooms = new Map();

function send(socket, payload) {
  if (socket && socket.readyState === 1) socket.send(JSON.stringify(payload));
}

function roomCode() {
  const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  let code = "";
  for (let i = 0; i < 4; i += 1) code += alphabet[Math.floor(Math.random() * alphabet.length)];
  return rooms.has(code) ? roomCode() : code;
}

function publicRoom(room) {
  return {
    code: room.code,
    count: room.count,
    started: !!room.game,
    phase: room.phase,
    host: room.hostId,
    players: room.players.map((player) => ({
      id: player.id,
      name: player.name,
      seat: player.seat,
      connected: player.connected,
    })),
  };
}

function viewFor(room, player) {
  if (!room.game) return null;
  const view = engine.present(room.game, player.seat);
  const yourTurn = room.game.current === player.seat && !room.game.over;
  return {
    view,
    phase: room.phase,
    yourTurn,
    seat: player.seat,
    options: yourTurn && room.phase === "evolve"
      ? engine.evolutionOptions(room.game, player.seat).map((option, index) => ({
        index,
        fromName: option.fromName,
        toName: option.toName,
      }))
      : [],
  };
}

function broadcast(room) {
  room.players.forEach((player) => {
    if (!player.socket) return;
    send(player.socket, {
      type: "state",
      you: player.id,
      room: publicRoom(room),
      game: viewFor(room, player),
    });
  });
}

function fail(socket, error) {
  send(socket, { type: "error", error });
}

function findPlayer(room, socket) {
  return room.players.find((player) => player.socket === socket);
}

function settle(room) {
  const seat = room.game.current;
  if (engine.mustDiscard(room.game, seat)) {
    room.phase = "discard";
    return;
  }
  if (engine.evolutionOptions(room.game, seat).length) {
    room.phase = "evolve";
    return;
  }
  engine.finishTurn(room.game);
  room.phase = room.game.over ? "over" : "action";
}

function applyMove(room, player, message) {
  if (!room.game) return { ok: false, error: "对局还没开始" };
  if (player.seat !== room.game.current) return { ok: false, error: "还没轮到你" };
  const seat = player.seat;
  if (room.phase === "discard") {
    if (message.type !== "discard") return { ok: false, error: "先弃到 10 枚" };
    const result = engine.discardDown(room.game, seat, message.drop || {});
    if (!result.ok) return result;
    settle(room);
    return { ok: true };
  }
  if (room.phase === "evolve") {
    if (message.type === "skip") {
      engine.finishTurn(room.game);
      room.phase = room.game.over ? "over" : "action";
      return { ok: true };
    }
    if (message.type !== "evolve") return { ok: false, error: "先选择进化或不进化" };
    const option = engine.evolutionOptions(room.game, seat)[Number(message.index)];
    if (!option) return { ok: false, error: "没有这个进化" };
    const result = engine.evolve(room.game, seat, option);
    if (!result.ok) return result;
    engine.finishTurn(room.game);
    room.phase = room.game.over ? "over" : "action";
    return { ok: true, evolved: option.toName };
  }
  if (room.phase !== "action") return { ok: false, error: "现在不能行动" };
  let result;
  if (message.type === "take3") result = engine.takeThree(room.game, seat, message.colors || []);
  else if (message.type === "take2") result = engine.takeTwo(room.game, seat, message.color);
  else if (message.type === "buy") result = engine.buyMarket(room.game, seat, String(message.row), Number(message.index));
  else if (message.type === "buyReserved") result = engine.buyReserved(room.game, seat, Number(message.index));
  else if (message.type === "reserve") result = engine.reserveMarket(room.game, seat, String(message.row), Number(message.index));
  else if (message.type === "blind") result = engine.reserveDeck(room.game, seat, String(message.row));
  else return { ok: false, error: "不认识的行动" };
  if (!result.ok) return result;
  settle(room);
  return { ok: true };
}

function attach(room, player, socket) {
  player.socket = socket;
  player.connected = true;
  socket.roomCode = room.code;
  socket.playerId = player.id;
}

function onMessage(socket, raw) {
  let message;
  try {
    message = JSON.parse(String(raw));
  } catch (error) {
    return fail(socket, "消息格式不对");
  }
  if (message.type === "create") {
    const name = String(message.name || "").trim().slice(0, 6) || "玩家";
    const count = Number(message.count);
    if (count < 2 || count > 4) return fail(socket, "需要 2 到 4 人");
    const code = roomCode();
    const player = { id: "p" + Date.now(), name, seat: 0, connected: true, socket };
    const room = { code, count, hostId: player.id, players: [player], game: null, phase: "lobby" };
    rooms.set(code, room);
    attach(room, player, socket);
    return broadcast(room);
  }
  if (message.type === "join" || message.type === "resume") {
    const room = rooms.get(String(message.room || "").toUpperCase());
    if (!room) return fail(socket, "没有这个房间");
    if (message.type === "resume") {
      const existing = room.players.find((player) => player.id === message.playerId);
      if (!existing) return fail(socket, "回不到这个房间");
      attach(room, existing, socket);
      return broadcast(room);
    }
    if (room.game) return fail(socket, "这局已经开始");
    if (room.players.length >= room.count) return fail(socket, "房间满了");
    const name = String(message.name || "").trim().slice(0, 6) || "玩家";
    const player = { id: "p" + Date.now() + room.players.length, name, seat: room.players.length, connected: true, socket };
    room.players.push(player);
    attach(room, player, socket);
    return broadcast(room);
  }
  const room = rooms.get(socket.roomCode);
  const player = room && findPlayer(room, socket);
  if (!room || !player) return fail(socket, "还没进入房间");
  if (message.type === "start") {
    if (player.id !== room.hostId) return fail(socket, "只有房主能开始");
    if (room.players.length !== room.count) return fail(socket, "人数还没齐");
    if (room.game) return fail(socket, "已经开始了");
    const created = engine.createGame(room.players.map((item) => item.name));
    if (!created.ok) return fail(socket, created.error);
    room.game = created.state;
    room.phase = "action";
    return broadcast(room);
  }
  if (message.type === "move") {
    const result = applyMove(room, player, message.move || {});
    if (!result.ok) return fail(socket, result.error);
    broadcast(room);
    if (result.evolved) send(socket, { type: "evolved", name: result.evolved });
    return;
  }
  fail(socket, "不认识的请求");
}

const server = http.createServer((req, res) => {
  res.writeHead(200, { "content-type": "text/plain; charset=utf-8" });
  res.end("山海祠远程对局服务器");
});
const wss = new WebSocketServer({ server });
wss.on("connection", (socket) => {
  socket.on("message", (raw) => onMessage(socket, raw));
  socket.on("close", () => {
    const room = rooms.get(socket.roomCode);
    const player = room && room.players.find((item) => item.id === socket.playerId);
    if (!player) return;
    player.connected = false;
    player.socket = null;
    broadcast(room);
  });
});

server.listen(PORT, "0.0.0.0", () => {
  const nets = os.networkInterfaces();
  const addresses = [];
  Object.values(nets).forEach((list) => {
    (list || []).forEach((item) => {
      if (item.family === "IPv4" && !item.internal) addresses.push(item.address);
    });
  });
  console.log("山海祠服务器已启动");
  console.log("本机: ws://127.0.0.1:" + PORT);
  addresses.forEach((ip) => console.log("局域网: ws://" + ip + ":" + PORT));
});
