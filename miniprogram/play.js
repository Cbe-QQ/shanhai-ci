const engine = window.SHANHAI;
const app = document.querySelector("#app");
const defaults = ["甲", "乙", "丙", "丁"];

let G = null;
let mode = "home";
let count = 2;
let names = ["甲", "乙"];
let pick = [];
let drop = {};
let options = [];
let viewSeat = 0;
let sheet = null;
let showRules = false;

function esc(text) {
  return String(text == null ? "" : text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function toast(message) {
  const node = document.createElement("div");
  node.textContent = message;
  node.style.cssText = "position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#3a221c;color:#fff8ef;padding:10px 16px;border-radius:999px;z-index:20;";
  document.body.appendChild(node);
  setTimeout(() => node.remove(), 1600);
}

function hint() {
  const person = G.players[G.current];
  if (mode === "handoff") return "把这一轮交给 " + person.name;
  if (mode === "pick3") return pick.length ? "已选 " + pick.join("、") : "点三种不同颜色";
  if (mode === "pick2") return "点一种不少于 4 枚的祭材";
  if (mode === "discard") return person.name + " 手里有 " + engine.tokenTotal(person.tokens) + " 枚，点祭材弃到正好 10 枚" + (dropText() ? "（将弃 " + dropText() + "）" : "");
  if (mode === "evolve") return "可以进化一次，也可以跳过";
  if (mode === "over") return "对局结束";
  return "只能迎入或预留亮着的牌。点左侧牌背，是盲抽该级最上面一张";
}

function dropText() {
  return engine.ALL.filter((key) => drop[key]).map((key) => key + drop[key]).join(" ");
}

function act(result) {
  if (!result.ok) {
    toast(result.error);
    render();
    return;
  }
  pick = [];
  sheet = null;
  afterAction();
}

function afterAction() {
  if (engine.mustDiscard(G, G.current)) {
    mode = "discard";
    drop = {};
    viewSeat = G.current;
    render();
    return;
  }
  toEvolve();
}

function toEvolve() {
  options = engine.evolutionOptions(G, G.current);
  viewSeat = G.current;
  if (options.length) {
    mode = "evolve";
    render();
    return;
  }
  endTurn();
}

function endTurn() {
  engine.finishTurn(G);
  pick = [];
  drop = {};
  options = [];
  sheet = null;
  if (G.over) {
    mode = "over";
    viewSeat = 0;
  } else {
    mode = "handoff";
    viewSeat = -1;
  }
  render();
}

function pips(list) {
  return (list || []).map((item) => `<span class="pip" style="background:${item.hex}">${esc(item.k)}${item.n ? item.n : ""}</span>`).join("");
}

function pixel(card) {
  return `<div class="px" style="${esc(card.pixel)}"></div>`;
}

function cardFace(card, attrs) {
  if (!card) return `<div class="slot empty">空</div>`;
  const marks = [
    card.afford ? "afford" : "",
    card.evolveFrom ? "from" : "",
    card.evolveTo ? "to" : "",
  ].filter(Boolean).join(" ");
  const evo = card.next
    ? `<div class="evo"><span>→${esc(card.next)}</span>${pips(card.evolve)}</div>`
    : `<div class="evo"></div>`;
  return `<button class="slot ${marks}" ${attrs}>
    <div class="top"><b>${card.points}</b>${evo}</div>
    ${pixel(card)}
    <div class="nm">${esc(card.name)}</div>
    <div class="bot">
      <div>${pips(card.costs)}${card.xirang ? '<span class="pip" style="background:#6c4884">息</span>' : ""}</div>
      <div>${pips(card.bonus)}</div>
    </div>
  </button>`;
}

function renderHome() {
  app.innerHTML = `<div class="home">
    <h1>山海祠</h1>
    <p class="lead">同一台电脑上轮流玩。拿金木水火土，把兽迎到面前。食性够了，就能免费进化。先到 18 分后打完这一轮。</p>
    <p class="tiny">人数</p>
    <div class="counts">
      ${[2, 3, 4].map((n) => `<button class="count ${count === n ? "on" : ""}" data-act="count" data-n="${n}">${n} 人</button>`).join("")}
    </div>
    <p class="tiny">姓名</p>
    ${names.map((name, index) => `<input class="name" data-act="name" data-i="${index}" value="${esc(name)}" maxlength="6" />`).join("")}
    <p><button data-act="start">开始</button> <button class="ghost" data-act="rules">规则</button> <button class="ghost" data-act="music">${window.SHANHAI_MUSIC.enabled() ? "音乐开" : "音乐关"}</button></p>
  </div>`;
}

function renderBoard() {
  const view = engine.present(G, viewSeat < 0 ? -1 : viewSeat);
  const shown = view.players[viewSeat < 0 ? G.current : viewSeat];
  const rows = view.rows.map((row) => `
    <div class="table-row ${row.slots.length === 1 ? "single" : ""}">
      <button class="deck" data-act="deck" data-row="${row.id}" ${row.id === "rare" || row.id === "legend" ? "disabled" : ""}>
        <span class="deck-back">${esc(row.label)}</span>
        <span>剩 ${row.left}</span>
      </button>
      ${row.slots.map((slot) => slot.card ? cardFace(slot.card, `data-act="market" data-row="${row.id}" data-index="${slot.index}"`) : `<div class="slot empty">空位</div>`).join("")}
    </div>`).join("");

  let center = "";
  if (mode === "handoff") {
    center = `<div class="handoff"><h1>${esc(view.currentName)}</h1><p class="lead">${esc(hint())}</p><button data-act="begin">开始我的回合</button></div>`;
  } else if (mode === "over") {
    center = `<div class="over"><h1>祠成</h1>${view.ranking.map((item, index) => `<p>${index + 1}. ${esc(item.name)}　${item.score} 分</p>`).join("")}<button data-act="again">再来一局</button></div>`;
  } else {
    center = `<div class="board">
      <div class="main">
        <div class="roundline">第 ${view.round} 轮 · ${esc(view.currentName)} <button class="ghost" data-act="rules">规则</button> <button class="ghost" data-act="music">${window.SHANHAI_MUSIC.enabled() ? "音乐开" : "音乐关"}</button></div>
        <div class="scores">${view.players.map((item) => `<button class="score ${item.active ? "on" : ""}" data-act="player" data-index="${item.index}">${esc(item.name)} ${item.score}</button>`).join("")}</div>
        <div class="hint">${esc(hint())}${view.ending && !view.over ? " · 已有人到 18 分，打完这一轮" : ""}</div>
        <div class="supply">
          ${view.supply.map((item) => `<button class="gem ${pick.indexOf(item.key) >= 0 ? "picked" : ""}" style="background:${item.hex}" data-act="supply" data-color="${item.key}">${esc(item.key)}<small>${item.n}</small></button>`).join("")}
        </div>
        ${rows}
        <div class="log">${view.log.map((line) => `<div>${esc(line)}</div>`).join("")}</div>
      </div>
      <aside class="side">
        <div class="who">${esc(shown.name)} · ${shown.score} 分 · 手里 ${shown.total} 枚</div>
        <div class="tiny">食性 ${shown.bonus.map((item) => item.key + item.n).join(" ") || "无"}</div>
        <div class="owned">
          ${shown.tokens.map((item) => `<button class="gem" style="background:${item.hex}" data-act="owned" data-color="${item.key}">${esc(item.key)}<small>${item.n}</small></button>`).join("")}
        </div>
        <div class="tiny">已迎入</div>
        <div class="strip">${shown.tableau.map((item) => cardFace(item, `data-act="none"`)).join("") || "<span class='tiny'>还没有</span>"}</div>
        <div class="tiny">预留</div>
        <div class="strip">${shown.reserved.map((item, index) => item.hidden ? `<button class="mini" data-act="reserved" data-index="${index}"><span class="hidden">暗</span><span>暗牌</span></button>` : cardFace(item, `data-act="reserved" data-index="${index}"`)).join("") || "<span class='tiny'>没有预留</span>"}</div>
        <div class="actions">${actionsHtml()}</div>
      </aside>
    </div>`;
  }
  app.innerHTML = center + sheetHtml();
}

function actionsHtml() {
  if (mode === "action") {
    return `<button data-act="mode3">三种</button><button data-act="mode2">同色两枚</button>`;
  }
  if (mode === "pick3") return `<button data-act="confirm-take">确定</button><button class="ghost" data-act="cancel">取消</button>`;
  if (mode === "pick2") return `<button class="ghost" data-act="cancel">取消</button>`;
  if (mode === "discard") return `<button data-act="confirm-drop">确认弃回</button><button class="ghost" data-act="clear-drop">重选</button>`;
  if (mode === "evolve") {
    return options.map((item, index) => `<button data-act="evolve" data-index="${index}">${esc(item.fromName)} → ${esc(item.toName)}</button>`).join("") + `<button class="ghost" data-act="skip">不进化</button>`;
  }
  return "";
}

function payText(card) {
  if (!card) return "";
  if (!card.afford) return "现在还迎不起。食性会先抵同色费用，不够的再用手里的祭材。";
  if (!card.pay || !card.pay.length) return "食性已经够了，这次不用再付祭材。";
  return "这次要付：" + card.pay.map((item) => item.k + item.n).join("、");
}

function sheetHtml() {
  if (!sheet) return "";
  return `<div class="sheet"><div class="panel">
    <h2>${esc(sheet.name)}</h2>
    <p>${esc(sheet.feature)}<br />${esc(sheet.source)}</p>
    <p class="tiny">${esc(payText(sheet.card))}</p>
    <div class="actions">
      <button data-act="buy">迎入</button>
      ${sheet.canReserve ? '<button data-act="reserve">预留</button>' : ""}
      <button class="ghost" data-act="close-sheet">取消</button>
    </div>
  </div></div>`;
}

function rulesLayer() {
  if (!showRules) return "";
  return `<div class="rules-layer"><button class="close-rules" data-act="close-rules">关闭规则</button><iframe src="rules.html" title="山海祠规则"></iframe></div>`;
}

function render() {
  if (!G || mode === "home") renderHome();
  else renderBoard();
  app.insertAdjacentHTML("beforeend", rulesLayer());
}

function onClick(event) {
  const node = event.target.closest("[data-act]");
  if (!node) {
    if (event.target.classList.contains("sheet")) {
      sheet = null;
      render();
    }
    return;
  }
  const actName = node.dataset.act;
  if (actName === "rules") {
    showRules = true;
    render();
    return;
  }
  if (actName === "close-rules") {
    showRules = false;
    render();
    return;
  }
  if (actName === "count") {
    count = Number(node.dataset.n);
    while (names.length < count) names.push(defaults[names.length]);
    names = names.slice(0, count);
    render();
    return;
  }
  if (actName === "music") {
    window.SHANHAI_MUSIC.toggle();
    render();
    return;
  }
  if (actName === "start") {
    const inputs = Array.from(document.querySelectorAll(".name")).map((input, index) => input.value.trim() || defaults[index]);
    const created = engine.createGame(inputs);
    if (!created.ok) return toast(created.error);
    window.SHANHAI_MUSIC.start();
    G = created.state;
    mode = "handoff";
    viewSeat = -1;
    pick = [];
    drop = {};
    sheet = null;
    render();
    return;
  }
  if (actName === "again") {
    G = null;
    mode = "home";
    render();
    return;
  }
  if (actName === "begin") {
    window.SHANHAI_MUSIC.start();
    mode = "action";
    viewSeat = G.current;
    render();
    return;
  }
  if (actName === "player") {
    if (mode === "handoff" || mode === "over") return;
    viewSeat = Number(node.dataset.index);
    render();
    return;
  }
  if (actName === "mode3") {
    mode = "pick3";
    pick = [];
    render();
    return;
  }
  if (actName === "mode2") {
    mode = "pick2";
    render();
    return;
  }
  if (actName === "cancel") {
    mode = "action";
    pick = [];
    render();
    return;
  }
  if (actName === "supply") {
    const color = node.dataset.color;
    if (mode === "pick2") {
      act(engine.takeTwo(G, G.current, color));
      return;
    }
    if (mode !== "pick3") return;
    if (color === "息") return toast("息壤只能靠预留得到");
    const index = pick.indexOf(color);
    if (index >= 0) pick.splice(index, 1);
    else if (pick.length < 3) pick.push(color);
    render();
    return;
  }
  if (actName === "confirm-take") {
    act(engine.takeThree(G, G.current, pick));
    return;
  }
  if (actName === "market") {
    if (mode !== "action") return;
    const row = node.dataset.row;
    const index = Number(node.dataset.index);
    const card = G.market[row][index];
    if (!card) return;
    const view = engine.present(G, G.current).rows.find((item) => item.id === row).slots[index].card;
    sheet = {
      name: card.def.name,
      feature: card.def.feature,
      source: card.def.source,
      row,
      index,
      card: view,
      canReserve: row !== "rare" && row !== "legend",
    };
    render();
    return;
  }
  if (actName === "close-sheet") {
    sheet = null;
    render();
    return;
  }
  if (actName === "buy" && sheet) {
    const row = sheet.row;
    const index = sheet.index;
    sheet = null;
    act(engine.buyMarket(G, G.current, row, index));
    return;
  }
  if (actName === "reserve" && sheet) {
    const row = sheet.row;
    const index = sheet.index;
    sheet = null;
    act(engine.reserveMarket(G, G.current, row, index));
    return;
  }
  if (actName === "deck" || actName === "blind") {
    if (mode !== "action") return;
    const row = String(node.dataset.row);
    if (row === "rare" || row === "legend") return toast("稀有和大神不能从牌库预留");
    act(engine.reserveDeck(G, G.current, row));
    return;
  }
  if (actName === "reserved") {
    if (mode !== "action" || viewSeat !== G.current) return;
    const index = Number(node.dataset.index);
    const card = G.players[G.current].reserved[index];
    if (!card) return;
    if (window.confirm("迎入预留的「" + card.def.name + "」？")) act(engine.buyReserved(G, G.current, index));
    return;
  }
  if (actName === "owned") {
    if (mode !== "discard") return;
    const color = node.dataset.color;
    const owned = G.players[G.current].tokens[color];
    if ((drop[color] || 0) >= owned) return;
    drop[color] = (drop[color] || 0) + 1;
    render();
    return;
  }
  if (actName === "clear-drop") {
    drop = {};
    render();
    return;
  }
  if (actName === "confirm-drop") {
    const result = engine.discardDown(G, G.current, drop);
    if (!result.ok) return toast(result.error);
    drop = {};
    toEvolve();
    return;
  }
  if (actName === "evolve") {
    const option = options[Number(node.dataset.index)];
    const result = engine.evolve(G, G.current, option);
    if (!result.ok) return toast(result.error);
    window.SHANHAI_MUSIC.playEvolve(option.toName);
    endTurn();
    return;
  }
  if (actName === "skip") endTurn();
}

app.addEventListener("click", onClick);
app.addEventListener("input", (event) => {
  const node = event.target;
  if (node.dataset.act !== "name") return;
  names[Number(node.dataset.i)] = node.value;
});

render();
