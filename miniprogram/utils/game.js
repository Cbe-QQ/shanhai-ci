const data = typeof window !== "undefined" && window.SHANHAI_CARDS ? window.SHANHAI_CARDS : require("./cards.js");

const COLORS = data.colors;
const ALL = COLORS.concat(["息"]);
const ROWS = ["legend", "rare", "3", "2", "1"];
const ROW_SIZE = { legend: 1, rare: 1, "3": 4, "2": 4, "1": 4 };
const HEX = {
  金: "#c49a3c",
  木: "#3e7a4e",
  水: "#245c84",
  火: "#b04030",
  土: "#96703e",
  息: "#6c4884",
};

let uid = 1;

function shuffle(list) {
  for (let i = list.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    const swap = list[i];
    list[i] = list[j];
    list[j] = swap;
  }
  return list;
}

function emptyTokens() {
  const tokens = { 息: 0 };
  COLORS.forEach((color) => {
    tokens[color] = 0;
  });
  return tokens;
}

function cloneTokens(tokens) {
  const next = emptyTokens();
  ALL.forEach((key) => {
    next[key] = tokens[key] || 0;
  });
  return next;
}

function tokenTotal(tokens) {
  return ALL.reduce((sum, key) => sum + (tokens[key] || 0), 0);
}

function makeCard(def) {
  uid += 1;
  return { uid, def, secret: false };
}

function buildDeck(tier) {
  const deck = [];
  data.cards.filter((card) => card.tier === tier).forEach((def) => {
    for (let copy = 0; copy < def.copies; copy += 1) {
      deck.push(makeCard(def));
    }
  });
  return shuffle(deck);
}

function drawTo(state, row, index) {
  if (state.market[row][index]) return;
  const deck = state.decks[row];
  if (!deck.length) return;
  state.market[row][index] = deck.pop();
}

function refill(state, row) {
  state.market[row].forEach((_, index) => drawTo(state, row, index));
}

function createGame(names) {
  const count = names.length;
  if (count < 2 || count > 4) return { ok: false, error: "需要 2 到 4 人" };
  const each = count === 2 ? 4 : count === 3 ? 5 : 7;
  const supply = emptyTokens();
  COLORS.forEach((color) => {
    supply[color] = each;
  });
  supply.息 = 5;
  const market = {};
  const decks = {};
  ROWS.forEach((row) => {
    decks[row] = buildDeck(row);
    market[row] = Array(ROW_SIZE[row]).fill(null);
  });
  const state = {
    players: names.map((name, index) => ({
      id: index,
      name,
      tokens: emptyTokens(),
      tableau: [],
      reserved: [],
      tucked: [],
    })),
    supply,
    decks,
    market,
    start: 0,
    current: 0,
    ending: false,
    over: false,
    round: 1,
    log: [],
  };
  ROWS.forEach((row) => refill(state, row));
  state.start = Math.floor(Math.random() * count);
  state.current = state.start;
  state.played = 0;
  return { ok: true, state };
}

function player(state, seat) {
  return state.players[seat];
}

function bonusesOf(person) {
  const bonus = {};
  COLORS.forEach((color) => {
    bonus[color] = 0;
  });
  person.tableau.forEach((card) => {
    card.def.bonus.forEach((color) => {
      bonus[color] += 1;
    });
  });
  return bonus;
}

function scoreOf(person) {
  return person.tableau.reduce((sum, card) => sum + card.def.points, 0);
}

function colorsInSupply(state) {
  return COLORS.filter((color) => state.supply[color] > 0);
}

function takeThree(state, seat, colors) {
  if (state.over) return { ok: false, error: "对局已结束" };
  if (seat !== state.current) return { ok: false, error: "还没轮到你" };
  const picked = colors.slice();
  if (new Set(picked).size !== picked.length) return { ok: false, error: "三种祭材不能重复" };
  if (picked.some((color) => COLORS.indexOf(color) < 0)) return { ok: false, error: "不能这样拿息壤" };
  const available = colorsInSupply(state);
  const need = Math.min(3, available.length);
  if (!need) return { ok: false, error: "场上没有祭材" };
  if (picked.length !== need) return { ok: false, error: need === 3 ? "请拿三种不同祭材" : `场上只剩 ${need} 色，请各拿一枚` };
  if (picked.some((color) => state.supply[color] < 1)) return { ok: false, error: "这种祭材没有了" };
  const person = player(state, seat);
  picked.forEach((color) => {
    state.supply[color] -= 1;
    person.tokens[color] += 1;
  });
  state.log.unshift(`${person.name} 取了 ${picked.join("、")}`);
  return { ok: true, state };
}

function takeTwo(state, seat, color) {
  if (state.over) return { ok: false, error: "对局已结束" };
  if (seat !== state.current) return { ok: false, error: "还没轮到你" };
  if (COLORS.indexOf(color) < 0) return { ok: false, error: "不能这样拿息壤" };
  if (state.supply[color] < 4) return { ok: false, error: "这种祭材少于 4 枚，不能拿两枚" };
  const person = player(state, seat);
  state.supply[color] -= 2;
  person.tokens[color] += 2;
  state.log.unshift(`${person.name} 取了两枚${color}`);
  return { ok: true, state };
}

function giveXirang(state, person) {
  if (state.supply.息 > 0) {
    state.supply.息 -= 1;
    person.tokens.息 += 1;
    return true;
  }
  return false;
}

function reserveCard(state, seat, card) {
  const person = player(state, seat);
  if (person.reserved.length >= 3) return { ok: false, error: "最多占 3 张" };
  if (card.def.tier === "rare" || card.def.tier === "legend") return { ok: false, error: "稀有和大神不能预留" };
  person.reserved.push(card);
  const got = giveXirang(state, person);
  state.log.unshift(`${person.name} 预留${card.secret ? "一张暗牌" : card.def.name}${got ? "，得到息壤" : ""}`);
  return { ok: true, state };
}

function reserveMarket(state, seat, row, index) {
  if (state.over) return { ok: false, error: "对局已结束" };
  if (seat !== state.current) return { ok: false, error: "还没轮到你" };
  const card = state.market[row] && state.market[row][index];
  if (!card) return { ok: false, error: "这里没有牌" };
  const result = reserveCard(state, seat, card);
  if (!result.ok) return result;
  state.market[row][index] = null;
  refill(state, row);
  return result;
}

function reserveDeck(state, seat, row) {
  if (state.over) return { ok: false, error: "对局已结束" };
  if (seat !== state.current) return { ok: false, error: "还没轮到你" };
  if (row !== "1" && row !== "2" && row !== "3") return { ok: false, error: "只能占普通牌库" };
  const deck = state.decks[row];
  if (!deck.length) return { ok: false, error: "这叠牌库空了" };
  const card = deck.pop();
  card.secret = true;
  return reserveCard(state, seat, card);
}

function paymentPlan(person, def) {
  const bonus = bonusesOf(person);
  const need = {};
  COLORS.forEach((color) => {
    need[color] = Math.max(0, (def.cost[color] || 0) - bonus[color]);
  });
  const pay = emptyTokens();
  let short = 0;
  COLORS.forEach((color) => {
    const use = Math.min(person.tokens[color], need[color]);
    pay[color] = use;
    short += need[color] - use;
  });
  const wild = person.tokens.息;
  if (wild < short) return null;
  let wildPay = short;
  if (def.xirang && wildPay < 1) {
    if (wild < 1) return null;
    wildPay = 1;
  }
  pay.息 = wildPay;
  return pay;
}

function canBuy(person, def) {
  return !!paymentPlan(person, def);
}

function payFor(state, person, def) {
  const plan = paymentPlan(person, def);
  if (!plan) return false;
  ALL.forEach((color) => {
    person.tokens[color] -= plan[color];
    state.supply[color] += plan[color];
  });
  return true;
}

function buyMarket(state, seat, row, index) {
  if (state.over) return { ok: false, error: "对局已结束" };
  if (seat !== state.current) return { ok: false, error: "还没轮到你" };
  const card = state.market[row] && state.market[row][index];
  if (!card) return { ok: false, error: "这里没有牌" };
  const person = player(state, seat);
  if (!payFor(state, person, card.def)) return { ok: false, error: card.def.xirang ? "祭材不够，或缺少息壤" : "祭材不够" };
  state.market[row][index] = null;
  card.secret = false;
  person.tableau.push(card);
  refill(state, row);
  state.log.unshift(`${person.name} 迎入 ${card.def.name}`);
  return { ok: true, state };
}

function buyReserved(state, seat, index) {
  if (state.over) return { ok: false, error: "对局已结束" };
  if (seat !== state.current) return { ok: false, error: "还没轮到你" };
  const person = player(state, seat);
  const card = person.reserved[index];
  if (!card) return { ok: false, error: "没有这张占牌" };
  if (!payFor(state, person, card.def)) return { ok: false, error: card.def.xirang ? "祭材不够，或缺少息壤" : "祭材不够" };
  person.reserved.splice(index, 1);
  card.secret = false;
  person.tableau.push(card);
  state.log.unshift(`${person.name} 迎入 ${card.def.name}`);
  return { ok: true, state };
}

function mustDiscard(state, seat) {
  return tokenTotal(player(state, seat).tokens) > 10;
}

function discardDown(state, seat, drop) {
  const person = player(state, seat);
  const total = tokenTotal(person.tokens);
  if (total <= 10) return { ok: false, error: "不必弃牌" };
  const pay = emptyTokens();
  let dropping = 0;
  for (let i = 0; i < ALL.length; i += 1) {
    const key = ALL[i];
    const count = drop[key] || 0;
    if (count < 0 || count > person.tokens[key]) return { ok: false, error: "弃的数量不对" };
    pay[key] = count;
    dropping += count;
  }
  if (total - dropping !== 10) return { ok: false, error: "需要正好留 10 枚" };
  ALL.forEach((key) => {
    person.tokens[key] -= pay[key];
    state.supply[key] += pay[key];
  });
  return { ok: true, state };
}

function meets(bonus, need) {
  return COLORS.every((color) => (bonus[color] || 0) >= (need[color] || 0));
}

function evolutionOptions(state, seat) {
  const person = player(state, seat);
  const bonus = bonusesOf(person);
  const options = [];
  person.tableau.forEach((held) => {
    if (!held.def.next) return;
    if (!meets(bonus, held.def.evolve)) return;
    ROWS.forEach((row) => {
      state.market[row].forEach((card, index) => {
        if (card && card.def.name === held.def.next) {
          options.push({
            from: held.uid,
            fromName: held.def.name,
            toName: card.def.name,
            source: "market",
            row,
            index,
            target: card.uid,
          });
        }
      });
    });
    person.reserved.forEach((card, index) => {
      if (card.def.name === held.def.next) {
        options.push({
            from: held.uid,
            fromName: held.def.name,
            toName: card.def.name,
            source: "reserved",
            index,
            target: card.uid,
          });
      }
    });
  });
  return options;
}

function evolve(state, seat, option) {
  const person = player(state, seat);
  const fromIndex = person.tableau.findIndex((card) => card.uid === option.from);
  if (fromIndex < 0) return { ok: false, error: "找不到要进化的兽" };
  let target = null;
  if (option.source === "market") {
    target = state.market[option.row][option.index];
    if (!target || target.def.name !== option.toName) return { ok: false, error: "目标已经不在场上" };
    state.market[option.row][option.index] = null;
    refill(state, option.row);
  } else {
    target = person.reserved[option.index];
    if (!target || target.def.name !== option.toName) return { ok: false, error: "目标不在占牌里" };
    person.reserved.splice(option.index, 1);
  }
  const old = person.tableau[fromIndex];
  target.secret = false;
  person.tucked.push(old);
  person.tableau.splice(fromIndex, 1, target);
  state.log.unshift(`${person.name} 将 ${old.def.name} 进化为 ${target.def.name}`);
  return { ok: true, state };
}

function finishTurn(state) {
  const seat = state.current;
  const person = player(state, seat);
  if (scoreOf(person) >= 18) state.ending = true;
  const count = state.players.length;
  state.played += 1;
  if (state.ending && state.played % count === 0) {
    state.over = true;
    state.log.unshift("本轮结束");
    return { ok: true, state };
  }
  state.current = (seat + 1) % count;
  if (state.current === state.start) state.round += 1;
  return { ok: true, state };
}

function ranking(state) {
  return state.players
    .map((person) => ({
      name: person.name,
      score: scoreOf(person),
      cards: person.tableau.length,
    }))
    .sort((a, b) => b.score - a.score || b.cards - a.cards);
}

function costList(cost) {
  return COLORS.filter((color) => cost[color]).map((color) => ({
    k: color,
    n: cost[color],
    hex: HEX[color],
  }));
}

function payList(plan) {
  if (!plan) return [];
  const list = costList(plan);
  if (plan.息) list.push({ k: "息", n: plan.息, hex: HEX.息 });
  return list;
}

function pixelStyle(sprite) {
  if (!sprite || !data.sheet) return "";
  const sheet = data.sheet;
  const scale = sheet.tw >= 64 ? 2 : 2;
  return [
    `background-image:url(${sheet.src})`,
    `background-size:${sheet.w * scale}px ${sheet.h * scale}px`,
    `background-position:-${sprite.x * scale}px -${sprite.y * scale}px`,
  ].join(";");
}

function viewCard(card, hide) {
  if (!card) return null;
  if (hide) {
    return { uid: card.uid, hidden: true, name: "暗牌", points: "?", costs: [], bonus: [], evolve: [] };
  }
  return {
    uid: card.uid,
    hidden: false,
    name: card.def.name,
    sprite: card.def.sprite,
    pixel: pixelStyle(card.def.sprite),
    points: card.def.points,
    feature: card.def.feature,
    source: card.def.source,
    next: card.def.next,
    xirang: card.def.xirang,
    tier: card.def.tier,
    costs: costList(card.def.cost),
    evolve: costList(card.def.evolve || {}),
    bonus: card.def.bonus.map((color) => ({ k: color, hex: HEX[color] })),
  };
}

function present(state, viewer) {
  const ready = evolutionOptions(state, state.current);
  const fromIds = {};
  const toIds = {};
  ready.forEach((option) => {
    fromIds[option.from] = true;
    toIds[option.target] = true;
  });
  const me = state.players[state.current];
  const rows = [
    { id: "legend", label: "大神" },
    { id: "rare", label: "稀有" },
    { id: "3", label: "三级" },
    { id: "2", label: "二级" },
    { id: "1", label: "一级" },
  ].map((row) => ({
    id: row.id,
    label: row.label,
    left: state.decks[row.id].length,
    slots: state.market[row.id].map((card, index) => {
      const view = viewCard(card, false);
      if (view && card) {
        view.afford = canBuy(me, card.def);
        view.evolveTo = !!toIds[card.uid];
        view.pay = payList(paymentPlan(me, card.def));
      }
      return { index, card: view };
    }),
  }));
  return {
    rows,
    supply: ALL.map((key) => ({ key, n: state.supply[key], hex: HEX[key] })),
    players: state.players.map((person, index) => ({
      index,
      name: person.name,
      score: scoreOf(person),
      active: index === state.current,
      total: tokenTotal(person.tokens),
      tokens: ALL.filter((key) => person.tokens[key] > 0).map((key) => ({
        key,
        n: person.tokens[key],
        hex: HEX[key],
      })),
      bonus: COLORS.filter((key) => bonusesOf(person)[key] > 0).map((key) => ({
        key,
        n: bonusesOf(person)[key],
        hex: HEX[key],
      })),
      tableau: person.tableau.map((card) => {
        const view = viewCard(card, false);
        view.evolveFrom = !!fromIds[card.uid];
        return view;
      }),
      reserved: person.reserved.map((card) => {
        const view = viewCard(card, card.secret && index !== viewer);
        if (view && !view.hidden && index === state.current) {
          view.afford = canBuy(me, card.def);
          view.pay = payList(paymentPlan(me, card.def));
        }
        return view;
      }),
    })),
    current: state.current,
    currentName: state.players[state.current].name,
    ending: state.ending,
    over: state.over,
    round: state.round,
    log: state.log.slice(0, 6),
    ranking: ranking(state),
  };
}

const api = {
  COLORS,
  ALL,
  HEX,
  createGame,
  takeThree,
  takeTwo,
  reserveMarket,
  reserveDeck,
  buyMarket,
  buyReserved,
  canBuy,
  mustDiscard,
  discardDown,
  evolutionOptions,
  evolve,
  finishTurn,
  scoreOf,
  tokenTotal,
  bonusesOf,
  present,
  paymentPlan,
  colorsInSupply,
  payList,
};

if (typeof module !== "undefined" && module.exports) module.exports = api;
if (typeof window !== "undefined") window.SHANHAI = api;
