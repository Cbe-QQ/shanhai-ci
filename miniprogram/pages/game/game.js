const engine = require("../../utils/game.js");
const music = require("../../utils/audio.js");

function toast(title) {
  wx.showToast({ title, icon: "none", duration: 1600 });
}

Page({
  data: {
    ready: false,
  },

  onLoad() {
    const names = wx.getStorageSync("shanhai-players") || ["甲", "乙"];
    const created = engine.createGame(names);
    if (!created.ok) {
      toast(created.error);
      return;
    }
    this.G = created.state;
    this.mode = "handoff";
    this.viewSeat = -1;
    this.pick = [];
    this.drop = {};
    this.options = [];
    this.sync();
  },

  onUnload() {
    music.stop();
  },

  hint() {
    const person = this.G.players[this.G.current];
    if (this.mode === "handoff") return `把手机交给 ${person.name}`;
    if (this.mode === "pick3") return this.pick.length ? `已选 ${this.pick.join("、")}` : "点三种不同颜色";
    if (this.mode === "pick2") return "点一种不少于 4 枚的祭材";
    if (this.mode === "discard") return `${person.name} 手里有 ${engine.tokenTotal(person.tokens)} 枚，需要弃到 10 枚`;
    if (this.mode === "evolve") return "食性够了就可以进化，也可以跳过";
    if (this.mode === "over") return "对局结束";
    return "拿祭材、预留，或迎入";
  },

  sync() {
    const viewer = this.viewSeat < 0 ? -1 : this.viewSeat;
    const view = engine.present(this.G, viewer);
    const shownIndex = this.viewSeat < 0 ? this.G.current : this.viewSeat;
    this.setData({
      ready: true,
      mode: this.mode,
      hint: this.hint(),
      pick: this.pick,
      picked: this.pick.reduce((map, color) => {
        map[color] = true;
        return map;
      }, {}),
      dropText: this.dropText(),
      options: (this.options || []).map((item, index) => ({
        index,
        text: `${item.fromName} → ${item.toName}`,
      })),
      shown: view.players[shownIndex],
      shownIndex,
      rows: view.rows,
      supply: view.supply,
      players: view.players,
      currentName: view.currentName,
      round: view.round,
      ending: view.ending,
      over: view.over,
      log: view.log,
      ranking: view.ranking,
      musicOn: music.isEnabled(),
    });
  },

  dropText() {
    const parts = engine.ALL.filter((key) => this.drop[key]).map((key) => `${key}${this.drop[key]}`);
    return parts.join(" ");
  },

  act(result) {
    if (!result.ok) {
      toast(result.error);
      return;
    }
    this.pick = [];
    this.afterAction();
  },

  afterAction() {
    if (engine.mustDiscard(this.G, this.G.current)) {
      this.mode = "discard";
      this.drop = {};
      this.viewSeat = this.G.current;
      this.sync();
      return;
    }
    this.toEvolve();
  },

  toEvolve() {
    this.options = engine.evolutionOptions(this.G, this.G.current);
    this.viewSeat = this.G.current;
    if (this.options.length) {
      this.mode = "evolve";
      this.sync();
      return;
    }
    this.endTurn();
  },

  endTurn() {
    engine.finishTurn(this.G);
    this.pick = [];
    this.drop = {};
    this.options = [];
    if (this.G.over) {
      this.mode = "over";
      this.viewSeat = 0;
      this.sync();
      return;
    }
    this.mode = "handoff";
    this.viewSeat = -1;
    this.sync();
  },

  beginTurn() {
    music.start();
    this.mode = "action";
    this.viewSeat = this.G.current;
    this.sync();
  },

  toggleMusic() {
    music.toggle();
    this.sync();
  },

  mode3() {
    if (this.mode !== "action") return;
    this.mode = "pick3";
    this.pick = [];
    this.sync();
  },

  mode2() {
    if (this.mode !== "action") return;
    this.mode = "pick2";
    this.sync();
  },

  cancelMode() {
    this.mode = "action";
    this.pick = [];
    this.drop = {};
    this.sync();
  },

  tapSupply(event) {
    const color = event.currentTarget.dataset.color;
    if (this.mode === "pick2") {
      this.act(engine.takeTwo(this.G, this.G.current, color));
      return;
    }
    if (this.mode !== "pick3") return;
    if (color === "息") {
      toast("息壤只能靠预留得到");
      return;
    }
    const index = this.pick.indexOf(color);
    if (index >= 0) this.pick.splice(index, 1);
    else if (this.pick.length < 3) this.pick.push(color);
    this.sync();
  },

  confirmTake() {
    this.act(engine.takeThree(this.G, this.G.current, this.pick));
  },

  tapMarket(event) {
    if (this.mode !== "action") return;
    const row = event.currentTarget.dataset.row;
    const index = Number(event.currentTarget.dataset.index);
    const card = this.G.market[row][index];
    if (!card) return;
    const items = ["迎入"];
    if (row !== "rare" && row !== "legend") items.push("预留");
    items.push("看记载");
    wx.showActionSheet({
      itemList: items,
      success: (res) => {
        const choice = items[res.tapIndex];
        if (choice === "看记载") {
          this.showCard(card.def);
          return;
        }
        if (choice === "预留") {
          this.act(engine.reserveMarket(this.G, this.G.current, row, index));
          return;
        }
        wx.showModal({
          title: `迎入 ${card.def.name}`,
          content: card.def.xirang ? "要支付费用，并且至少一枚息壤。" : "按费用支付，已有食性会先抵掉。",
          success: (modal) => {
            if (!modal.confirm) return;
            this.act(engine.buyMarket(this.G, this.G.current, row, index));
          },
        });
      },
    });
  },

  showCard(def) {
    wx.showModal({
      title: def.name,
      content: `${def.feature}\n${def.source}`,
      showCancel: false,
    });
  },

  lookSlot(event) {
    const row = event.currentTarget.dataset.row;
    const index = Number(event.currentTarget.dataset.index);
    const card = this.G.market[row][index];
    if (card) this.showCard(card.def);
  },

  blind(event) {
    if (this.mode !== "action") return;
    const row = String(event.currentTarget.dataset.row);
    this.act(engine.reserveDeck(this.G, this.G.current, row));
  },

  tapReserved(event) {
    if (this.mode !== "action") return;
    if (this.viewSeat !== this.G.current) return;
    const index = Number(event.currentTarget.dataset.index);
    const card = this.G.players[this.G.current].reserved[index];
    if (!card) return;
    wx.showModal({
      title: `迎入 ${card.def.name}`,
      content: "用预留的这张迎入。",
      success: (modal) => {
        if (!modal.confirm) return;
        this.act(engine.buyReserved(this.G, this.G.current, index));
      },
    });
  },

  tapOwned(event) {
    if (this.mode !== "discard") return;
    const color = event.currentTarget.dataset.color;
    const owned = this.G.players[this.G.current].tokens[color];
    const used = this.drop[color] || 0;
    if (used >= owned) return;
    this.drop[color] = used + 1;
    this.sync();
  },

  clearDrop() {
    this.drop = {};
    this.sync();
  },

  confirmDiscard() {
    const result = engine.discardDown(this.G, this.G.current, this.drop);
    if (!result.ok) {
      toast(result.error);
      return;
    }
    this.drop = {};
    this.toEvolve();
  },

  doEvolve(event) {
    const index = Number(event.currentTarget.dataset.index);
    const option = this.options[index];
    const result = engine.evolve(this.G, this.G.current, option);
    if (!result.ok) {
      toast(result.error);
      return;
    }
    music.playEvolve(option.toName);
    this.endTurn();
  },

  skipEvolve() {
    this.endTurn();
  },

  showPlayer(event) {
    if (this.mode === "handoff" || this.mode === "over") return;
    this.viewSeat = Number(event.currentTarget.dataset.index);
    this.sync();
  },

  openRules() {
    wx.navigateTo({ url: "/pages/rules/rules" });
  },

  again() {
    wx.reLaunch({ url: "/pages/home/home" });
  },
});
