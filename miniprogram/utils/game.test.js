const game = require("./game.js");
const data = require("./cards.js");

function assert(cond, msg) {
  if (!cond) throw new Error(msg);
}

function fresh(names) {
  const created = game.createGame(names || ["甲", "乙"]);
  assert(created.ok, created.error);
  created.state.current = 0;
  created.state.start = 0;
  created.state.played = 0;
  return created.state;
}

function defOf(name) {
  return data.cards.find((card) => card.name === name);
}

function put(person, name) {
  person.tableau.push({ uid: Math.random(), def: defOf(name), secret: false });
}

assert(data.colors.join("") === "金木水火土", "祭材应是金木水火土");
assert(data.cards.length === 55, "应有 55 种");
assert(data.cards.reduce((sum, card) => sum + card.copies, 0) === 90, "应有 90 张");
assert(data.cards.filter((card) => card.tier === "1").reduce((sum, card) => sum + card.copies, 0) === 35, "一级应有 35 张");

const two = fresh();
assert(two.supply.金 === 4, "2人每种祭材应为 4");
assert(two.supply.木 === 4, "2人木应为 4");
assert(two.supply.息 === 5, "息壤应为 5");
assert(two.market["1"].filter(Boolean).length === 4, "一级应亮 4 张");
assert(two.market.legend.filter(Boolean).length === 1, "大神应亮 1 张");

const blocked = game.takeTwo(two, 0, "金");
assert(blocked.ok, blocked.error);
assert(game.takeTwo(two, 0, "金").ok === false, "少于 4 枚不能再拿两枚");

const three = fresh(["甲", "乙", "丙"]);
assert(three.supply.水 === 5, "3人每种应为 5");
const four = fresh(["甲", "乙", "丙", "丁"]);
assert(four.supply.火 === 7, "4人每种应为 7");

const cheap = defOf("雏鹤");
assert(cheap.copies === 3 && cheap.points === 0 && cheap.evolve.火 === 2, "廉价线一级应是 3 张、0 分、同色 2");
assert(Object.values(cheap.cost).reduce((sum, n) => sum + n, 0) === 2, "廉价线一级费用应为 2");
const mid = defOf("华蛇");
assert(mid.points === 0 && Object.values(mid.evolve).reduce((sum, n) => sum + n, 0) === 3, "中线一级进化应看 3 个食性");
const high = defOf("丹雏");
assert(high.points === 1 && high.copies === 2, "凤皇线一级应有 1 分");
assert(defOf("凤皇").points === 5, "凤皇应是 5 分");
assert(defOf("开明").bonus.length === 2 && defOf("开明").xirang, "稀有应有双食性并要息壤");
assert(defOf("烛龙").points >= 3 && defOf("烛龙").bonus.length === 2, "大神应更高分且双食性");

const pay = fresh();
pay.current = 0;
const buyer = pay.players[0];
buyer.tokens.土 = 2;
const slot = pay.market["1"].findIndex((card) => card && card.def.name === "雏鹤");
if (slot >= 0) {
  const bought = game.buyMarket(pay, 0, "1", slot);
  assert(bought.ok, bought.error);
  assert(buyer.tableau[0].def.name === "雏鹤", "应迎入雏鹤");
  assert(buyer.tokens.土 === 0, "应付清费用");
}

const discount = fresh();
discount.players[0].tableau.push({
  uid: 1,
  secret: false,
  def: { bonus: ["土"], points: 0, cost: {}, evolve: {}, next: "", xirang: false, name: "垫" },
});
discount.players[0].tokens.土 = 2;
const chick = discount.market["1"].findIndex((card) => card && card.def.name === "雏鹤");
if (chick >= 0) {
  const bought = game.buyMarket(discount, 0, "1", chick);
  assert(bought.ok, bought.error);
  assert(discount.players[0].tokens.土 === 1, "一枚土折扣后应只付一枚土");
}

const rare = fresh();
const legendCard = rare.market.legend[0];
rare.players[0].tokens = { 金: 9, 木: 9, 水: 9, 火: 9, 土: 9, 息: 0 };
assert(game.paymentPlan(rare.players[0], legendCard.def) === null, "没有息壤不能迎大神");
rare.players[0].tokens.息 = 1;
assert(game.paymentPlan(rare.players[0], legendCard.def), "有息壤且颜色够就应能付");

const evo = fresh();
const me = evo.players[0];
put(me, "雏鹤");
put(me, "白马");
const target = evo.market["2"].findIndex((card) => card && card.def.name === "赤鹤");
if (target < 0) {
  evo.market["2"][0] = { uid: 99, secret: false, def: defOf("赤鹤") };
}
assert(game.evolutionOptions(evo, 0).length === 0, "只有 1 点火食性时不能进化雏鹤");
put(me, "华蛇");
const options = game.evolutionOptions(evo, 0);
assert(options.some((item) => item.fromName === "雏鹤" && item.toName === "赤鹤"), "两火应能进化雏鹤");
const chosen = options.find((item) => item.fromName === "雏鹤");
const evolved = game.evolve(evo, 0, chosen);
assert(evolved.ok, evolved.error);
assert(me.tableau.some((card) => card.def.name === "赤鹤"), "场上应换成赤鹤");
assert(me.tucked.some((card) => card.def.name === "雏鹤"), "雏鹤应扣下");
assert(game.scoreOf(me) === 1, "扣下的雏鹤不计分，赤鹤计 1 分");

const end = fresh(["甲", "乙", "丙"]);
end.start = 1;
end.current = 1;
end.played = 0;
end.players[1].tableau.push({ uid: 7, secret: false, def: { points: 18, bonus: [], name: "满" } });
game.finishTurn(end);
assert(end.ending && !end.over && end.current === 2, "先手下一位还应继续");
game.finishTurn(end);
assert(!end.over && end.current === 0, "本轮还没走完");
game.finishTurn(end);
assert(end.over, "三人走齐后应结束");

const plan = game.paymentPlan(
  { tokens: { 金: 0, 木: 0, 水: 0, 火: 0, 土: 0, 息: 3 }, tableau: [] },
  { cost: { 金: 2, 土: 1 }, xirang: true, bonus: [] }
);
assert(plan && plan.息 === 3, "息壤应同时充当必付和万能");

console.log("game tests ok");
