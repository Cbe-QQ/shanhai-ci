const board = document.querySelector("#board");

function esc(text) {
  return String(text == null ? "" : text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function pips(list) {
  return (list || []).map((item) => `<span class="pip" style="background:${item.hex}">${esc(item.k)}${item.n ? item.n : ""}</span>`).join("");
}

function card(item) {
  if (!item) return `<div class="slot empty">空</div>`;
  const evo = item.next ? `<div class="evo"><span>→${esc(item.next)}</span>${pips(item.evolve)}</div>` : "";
  return `<div class="slot">
    <div class="top"><b>${item.points}</b>${evo}</div>
    <div class="px" style="${esc(item.pixel)}"></div>
    <div class="nm">${esc(item.name)}</div>
    <div class="bot"><div>${pips(item.costs)}${item.xirang ? '<span class="pip" style="background:#6c4884">息</span>' : ""}</div><div>${pips(item.bonus)}</div></div>
  </div>`;
}

function render(state) {
  const market = state.market.map((row) => `
    <div class="row">
      <div class="row-label">${esc(row.label)} · 牌库剩 ${row.deck}</div>
      <div class="minirow">${row.faceUp.map(card).join("")}</div>
    </div>`).join("");
  const players = state.players.map((person) => `
    <section class="seat ${person.active ? "on" : ""}">
      <h2>${esc(person.name)} · ${person.score} 分 · 手里 ${person.total}</h2>
      <div>${pips(person.tokens)}</div>
      <div class="tiny">食性 ${person.bonus.map((item) => item.key + item.n).join(" ") || "无"}</div>
      <div class="minirow">${person.tableau.map(card).join("") || "<span class='tiny'>尚未迎入</span>"}</div>
      <div class="tiny">预留 ${person.reserved.map((item) => esc(item.name)).join("、") || "无"}</div>
    </section>`).join("");
  board.innerHTML = `
    <div class="watch-top">
      <h1 style="margin:0;font-size:32px;letter-spacing:4px;">山海祠</h1>
      <div>${state.over ? "对局结束" : `第 ${state.round} 轮 · 轮到 ${esc(state.current)}`}${state.ending && !state.over ? " · 最后一轮" : ""}</div>
    </div>
    <div class="supply" style="margin-top:12px">${state.supply.map((item) => `<div class="gem" style="background:${item.hex}">${esc(item.key)}<small>${item.n}</small></div>`).join("")}</div>
    ${market}
    <div class="players">${players}</div>
    <div class="log">${(state.log || []).map((line) => `<div>${esc(line)}</div>`).join("")}</div>`;
}

async function tick() {
  try {
    const response = await fetch("playtest-public.json?t=" + Date.now());
    if (response.ok) render(await response.json());
  } catch (error) {
    board.textContent = "还没有对局";
  }
}

tick();
setInterval(tick, 800);
