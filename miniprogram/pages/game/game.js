const engine = require("../../utils/game.js");
const music = require("../../utils/audio.js");
const net = require("../../utils/net.js");

function toast(title) {
  wx.showToast({ title, icon: "none", duration: 1600 });
}

Page({
  data: {
    ready: false,
    remote: false,
    yourTurn: false,
  },

  onLoad(query) {
    this.remote = query.remote === "1";
    this.pick = [];
    this.drop = {};
    this.options = [];
    this.mode = "wait";
    if (!this.remote) {
      toast("请从房间进入对局");
      return;
    }
    music.start();
    this.off = net.onMessage((message) => this.onNet(message));
    const saved = wx.getStorageSync("shanhai-room");
    net.connect().then(() => {
      net.send({ type: "resume", room: saved.code, playerId: saved.playerId });
    }).catch((error) => toast(error.message));
  },

  onUnload() {
    if (this.off) this.off();
    music.stop();
  },

  onNet(message) {
    if (message.type === "error") {
      toast(message.error);
      return;
    }
    if (message.type === "evolved") {
      music.playEvolve(message.name);
      return;
    }
    if (message.type !== "state" || !message.game) return;
    this.applyRemote(message.game);
  },

  applyRemote(game) {
    const view = game.view;
    const yourTurn = !!game.yourTurn;
    let mode = "wait";
    if (view.over) mode = "over";
    else if (yourTurn) mode = game.phase === "action" ? (this.mode === "pick3" || this.mode === "pick2" ? this.mode : "action") : game.phase;
    this.mode = mode;
    this.yourTurn = yourTurn;
    this.seat = game.seat;
    this.options = game.options || [];
    const shown = view.players[game.seat];
    this.setData({
      ready: true,
      remote: true,
      yourTurn,
      mode,
      hint: this.hint(view, yourTurn, mode),
      pick: this.pick,
      picked: this.pick.reduce((map, color) => {
        map[color] = true;
        return map;
      }, {}),
      dropText: this.dropText(),
      options: this.options.map((item, index) => ({
        index,
        text: `${item.fromName} → ${item.toName}`,
      })),
      shown,
      shownIndex: game.seat,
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

  hint(view, yourTurn, mode) {
    if (mode === "over") return "对局结束";
    if (!yourTurn) return "等待 " + view.currentName;
    if (mode === "pick3") return this.pick.length ? `已选 ${this.pick.join("、")}` : "点三种不同颜色";
    if (mode === "pick2") return "点一种不少于 4 枚的祭材";
    if (mode === "discard") return "手里超过 10 枚，弃到正好 10 枚";
    if (mode === "evolve") return "食性够了就可以进化，也可以跳过";
    return "拿祭材、预留，或迎入";
  },

  dropText() {
    return engine.ALL.filter((key) => this.drop[key]).map((key) => `${key}${this.drop[key]}`).join(" ");
  },

  sendMove(move) {
    net.send({ type: "move", move });
    this.pick = [];
  },

  toggleMusic() {
    music.toggle();
    this.setData({ musicOn: music.isEnabled() });
  },

  mode3() {
    if (!this.yourTurn || this.mode !== "action") return;
    this.mode = "pick3";
    this.pick = [];
    this.setData({ mode: "pick3", pick: [], hint: "点三种不同颜色" });
  },

  mode2() {
    if (!this.yourTurn || this.mode !== "action") return;
    this.mode = "pick2";
    this.setData({ mode: "pick2", hint: "点一种不少于 4 枚的祭材" });
  },

  cancelMode() {
    this.mode = "action";
    this.pick = [];
    this.setData({ mode: "action", pick: [], picked: {}, hint: "拿祭材、预留，或迎入" });
  },

  tapSupply(event) {
    if (!this.yourTurn) return;
    const color = event.currentTarget.dataset.color;
    if (this.mode === "pick2") {
      this.sendMove({ type: "take2", color });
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
    this.setData({
      pick: this.pick,
      picked: this.pick.reduce((map, item) => {
        map[item] = true;
        return map;
      }, {}),
      hint: this.pick.length ? `已选 ${this.pick.join("、")}` : "点三种不同颜色",
    });
  },

  confirmTake() {
    this.sendMove({ type: "take3", colors: this.pick });
  },

  tapMarket(event) {
    if (!this.yourTurn || this.mode !== "action") return;
    const row = event.currentTarget.dataset.row;
    const index = Number(event.currentTarget.dataset.index);
    const slot = this.data.rows.find((item) => item.id === row).slots[index];
    const card = slot && slot.card;
    if (!card) return;
    const items = ["迎入"];
    if (row !== "rare" && row !== "legend") items.push("预留");
    items.push("看记载");
    wx.showActionSheet({
      itemList: items,
      success: (res) => {
        const choice = items[res.tapIndex];
        if (choice === "看记载") {
          wx.showModal({ title: card.name, content: `${card.feature || ""}\n${card.source || ""}`, showCancel: false });
          return;
        }
        if (choice === "预留") {
          this.sendMove({ type: "reserve", row, index });
          return;
        }
        wx.showModal({
          title: `迎入 ${card.name}`,
          content: card.xirang ? "要支付费用，并且至少一枚息壤。" : "按费用支付，已有食性会先抵掉。",
          success: (modal) => {
            if (modal.confirm) this.sendMove({ type: "buy", row, index });
          },
        });
      },
    });
  },

  blind(event) {
    if (!this.yourTurn || this.mode !== "action") return;
    this.sendMove({ type: "blind", row: String(event.currentTarget.dataset.row) });
  },

  tapReserved(event) {
    if (!this.yourTurn || this.mode !== "action") return;
    const index = Number(event.currentTarget.dataset.index);
    const card = this.data.shown.reserved[index];
    if (!card || card.hidden) return;
    wx.showModal({
      title: `迎入 ${card.name}`,
      content: "用预留的这张迎入。",
      success: (modal) => {
        if (modal.confirm) this.sendMove({ type: "buyReserved", index });
      },
    });
  },

  tapOwned(event) {
    if (this.mode !== "discard") return;
    const color = event.currentTarget.dataset.color;
    const owned = (this.data.shown.tokens.find((item) => item.key === color) || {}).n || 0;
    const used = this.drop[color] || 0;
    if (used >= owned) return;
    this.drop[color] = used + 1;
    this.setData({ dropText: this.dropText() });
  },

  clearDrop() {
    this.drop = {};
    this.setData({ dropText: "" });
  },

  confirmDiscard() {
    this.sendMove({ type: "discard", drop: this.drop });
    this.drop = {};
  },

  doEvolve(event) {
    this.sendMove({ type: "evolve", index: Number(event.currentTarget.dataset.index) });
  },

  skipEvolve() {
    this.sendMove({ type: "skip" });
  },

  showPlayer() {},

  openRules() {
    wx.navigateTo({ url: "/pages/rules/rules" });
  },

  again() {
    wx.reLaunch({ url: "/pages/home/home" });
  },
});
