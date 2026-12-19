const fs = require("fs");
const path = require("path");
const engine = require("./utils/game.js");

const STATE = path.join(__dirname, "playtest-state.json");
const LOCK = path.join(__dirname, "playtest-state.lock");

function sleep(ms) {
  const end = Date.now() + ms;
  while (Date.now() < end) {}
}

function withLock(fn) {
  for (let i = 0; i < 80; i += 1) {
    try {
      fs.mkdirSync(LOCK);
      try {
        return fn();
      } finally {
        fs.rmdirSync(LOCK);
      }
    } catch (error) {
      sleep(50);
    }
  }
  throw new Error("对局文件被占用");
}

function load() {
  return JSON.parse(fs.readFileSync(STATE, "utf8"));
}

function spectator(state) {
  const views = state.players.map((_, index) => engine.present(state, index));
  const base = views[0];
  return {
    current: state.players[state.current].name,
    round: state.round,
    phase: state.phase || "action",
    over: !!state.over,
    ending: !!state.ending,
    supply: base.supply,
    market: base.rows.map((row) => ({
      label: row.label,
      deck: row.left,
      faceUp: row.slots.map((slot) => slot.card),
    })),
    players: state.players.map((_, index) => {
      const person = views[index].players[index];
      return {
        name: person.name,
        score: person.score,
        total: person.total,
        active: index === state.current,
        tokens: person.tokens,
        bonus: person.bonus,
        tableau: person.tableau,
        reserved: person.reserved,
      };
    }),
    log: base.log,
  };
}

function save(state) {
  fs.writeFileSync(STATE, JSON.stringify(state));
  fs.writeFileSync(path.join(__dirname, "playtest-public.json"), JSON.stringify(spectator(state)));
}

function seatOf(state, name) {
  return state.players.findIndex((person) => person.name === name);
}

function look(state, name) {
  const seat = seatOf(state, name);
  const view = engine.present(state, seat);
  return {
    you: name,
    yourTurn: state.current === seat && !state.over,
    phase: state.phase || "action",
    over: state.over,
    round: state.round,
    ending: state.ending,
    current: state.players[state.current].name,
    scores: view.players.map((person) => ({ name: person.name, score: person.score })),
    supply: view.supply.map((item) => ({ key: item.key, n: item.n })),
    market: view.rows.map((row) => ({
      row: row.id,
      label: row.label,
      deckRemaining: row.left,
      faceUp: row.slots.map((slot) => {
        if (!slot.card) return { index: slot.index, empty: true };
        return {
          index: slot.index,
          name: slot.card.name,
          points: slot.card.points,
          cost: slot.card.costs,
          bonus: slot.card.bonus,
          next: slot.card.next,
          evolve: slot.card.evolve,
          xirang: slot.card.xirang,
          afford: slot.card.afford,
          evolveTo: slot.card.evolveTo,
        };
      }),
    })),
    self: {
      tokens: view.players[seat].tokens,
      bonus: view.players[seat].bonus,
      score: view.players[seat].score,
      tableau: view.players[seat].tableau.map((card) => ({
        name: card.name,
        points: card.points,
        bonus: card.bonus,
        next: card.next,
        evolveFrom: card.evolveFrom,
      })),
      reserved: view.players[seat].reserved.map((card, index) => ({
        index,
        name: card.name,
        hidden: card.hidden,
        points: card.points,
        cost: card.costs,
      })),
    },
    evolveOptions: (state.phase === "evolve" ? engine.evolutionOptions(state, seat) : []).map((option, index) => ({
      index,
      text: option.fromName + " → " + option.toName,
    })),
    log: view.log,
    note: "只能购买或占走 faceUp 里的牌。blind 只抽该级牌库最上面一张，其余牌库内容不可见。",
  };
}

function finish(state) {
  engine.finishTurn(state);
  state.phase = "action";
  return { ok: true, done: true, over: !!state.over };
}

function afterAction(state, seat) {
  if (engine.mustDiscard(state, seat)) {
    state.phase = "discard";
    return {
      ok: true,
      need: "discard",
      total: engine.tokenTotal(state.players[seat].tokens),
      hint: "弃到正好 10 枚，提交 type discard 和 drop",
    };
  }
  const options = engine.evolutionOptions(state, seat);
  if (options.length) {
    state.phase = "evolve";
    return {
      ok: true,
      need: "evolve",
      options: options.map((option, index) => ({ index, text: option.fromName + " → " + option.toName })),
    };
  }
  return finish(state);
}

function apply(state, name, move) {
  const seat = seatOf(state, name);
  if (seat < 0) return { ok: false, error: "没有这个玩家" };
  if (state.over) return { ok: false, error: "对局已结束" };
  if (state.current !== seat) return { ok: false, error: "还没轮到 " + name };
  const phase = state.phase || "action";
  if (phase === "discard") {
    if (move.type !== "discard") return { ok: false, error: "先弃到 10 枚" };
    const result = engine.discardDown(state, seat, move.drop || {});
    if (!result.ok) return result;
    return afterAction(state, seat);
  }
  if (phase === "evolve") {
    if (move.type === "skip") return finish(state);
    if (move.type !== "evolve") return { ok: false, error: "先选择进化或 skip" };
    const option = engine.evolutionOptions(state, seat)[move.index];
    if (!option) return { ok: false, error: "没有这个进化" };
    const result = engine.evolve(state, seat, option);
    if (!result.ok) return result;
    return finish(state);
  }
  let result;
  if (move.type === "take3") result = engine.takeThree(state, seat, move.colors || []);
  else if (move.type === "take2") result = engine.takeTwo(state, seat, move.color);
  else if (move.type === "buy") result = engine.buyMarket(state, seat, String(move.row), Number(move.index));
  else if (move.type === "buyReserved") result = engine.buyReserved(state, seat, Number(move.index));
  else if (move.type === "reserve") result = engine.reserveMarket(state, seat, String(move.row), Number(move.index));
  else if (move.type === "blind") result = engine.reserveDeck(state, seat, String(move.row));
  else return { ok: false, error: "不认识的行动" };
  if (!result.ok) return result;
  return afterAction(state, seat);
}

function main() {
  const [cmd, name, raw] = process.argv.slice(2);
  if (cmd === "init") {
    withLock(() => {
      if (fs.existsSync(STATE)) {
        console.log(JSON.stringify({ ok: true, exists: true }));
        return;
      }
      const names = process.argv[3] === "4" ? ["甲", "乙", "丙", "丁"] : ["甲", "乙"];
      const created = engine.createGame(names);
      created.state.phase = "action";
      save(created.state);
      console.log(JSON.stringify({ ok: true, exists: false, first: created.state.players[created.state.current].name }));
    });
    return;
  }
  if (cmd === "look") {
    const state = load();
    console.log(JSON.stringify(look(state, name)));
    return;
  }
  if (cmd === "move") {
    const text = raw && raw.endsWith(".json") ? fs.readFileSync(path.resolve(raw), "utf8") : raw;
    const move = JSON.parse(text);
    const output = withLock(() => {
      const state = load();
      const result = apply(state, name, move);
      if (result.ok) save(state);
      return Object.assign({ ok: result.ok, error: result.error, need: result.need, options: result.options, total: result.total, hint: result.hint, done: result.done, over: result.over }, result.ok ? { view: look(state, name) } : {});
    });
    console.log(JSON.stringify(output));
    return;
  }
  console.log("用法: node playturn.js init | look 甲 | move 甲 '{...}'");
}

main();
