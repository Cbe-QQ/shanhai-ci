const net = require("../../utils/net.js");

Page({
  data: {
    code: "",
    players: [],
    count: 2,
    host: false,
    ready: false,
  },

  onLoad() {
    this.off = net.onMessage((message) => this.onNet(message));
    const saved = wx.getStorageSync("shanhai-room");
    if (!saved) {
      wx.redirectTo({ url: "/pages/home/home" });
      return;
    }
    net.connect().then(() => {
      net.send({ type: "resume", room: saved.code, playerId: saved.playerId });
    }).catch((error) => {
      wx.showToast({ title: error.message, icon: "none" });
    });
  },

  onUnload() {
    if (this.off) this.off();
  },

  onNet(message) {
    if (message.type === "error") {
      wx.showToast({ title: message.error, icon: "none" });
      return;
    }
    if (message.type !== "state") return;
    const room = message.room;
    const saved = wx.getStorageSync("shanhai-room") || {};
    this.setData({
      ready: true,
      code: room.code,
      count: room.count,
      players: room.players,
      host: room.host === saved.playerId,
    });
    if (room.started) wx.redirectTo({ url: "/pages/game/game?remote=1" });
  },

  start() {
    net.send({ type: "start" });
  },
});
