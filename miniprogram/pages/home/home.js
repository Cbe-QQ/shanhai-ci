const net = require("../../utils/net.js");

Page({
  data: {
    counts: [2, 3, 4],
    count: 2,
    name: "玩家",
    room: "",
    server: net.url(),
    busy: false,
  },

  onLoad() {
    this.off = net.onMessage((message) => this.onNet(message));
    const savedName = wx.getStorageSync("shanhai-name");
    if (savedName) this.setData({ name: savedName });
  },

  onUnload() {
    if (this.off) this.off();
  },

  setCount(event) {
    this.setData({ count: Number(event.currentTarget.dataset.n) });
  },

  onName(event) {
    this.setData({ name: event.detail.value });
  },

  onRoom(event) {
    this.setData({ room: event.detail.value.toUpperCase() });
  },

  onServer(event) {
    this.setData({ server: event.detail.value.trim() });
  },

  remember() {
    const name = (this.data.name || "").trim() || "玩家";
    wx.setStorageSync("shanhai-name", name);
    net.setUrl(this.data.server || net.DEFAULT_URL);
    return name;
  },

  createRoom() {
    this.enter({ type: "create", name: this.remember(), count: this.data.count });
  },

  joinRoom() {
    const room = (this.data.room || "").trim().toUpperCase();
    if (room.length !== 4) {
      wx.showToast({ title: "请输入 4 位房间号", icon: "none" });
      return;
    }
    this.enter({ type: "join", name: this.remember(), room });
  },

  enter(payload) {
    if (this.data.busy) return;
    this.setData({ busy: true });
    net.connect().then(() => net.send(payload)).catch((error) => {
      this.setData({ busy: false });
      wx.showToast({ title: error.message || "连不上服务器", icon: "none" });
    });
  },

  onNet(message) {
    if (message.type === "error") {
      this.setData({ busy: false });
      wx.showToast({ title: message.error, icon: "none" });
      return;
    }
    if (message.type !== "state" || !message.room) return;
    wx.setStorageSync("shanhai-room", { code: message.room.code, playerId: message.you });
    wx.redirectTo({ url: "/pages/lobby/lobby" });
  },

  openRules() {
    wx.navigateTo({ url: "/pages/rules/rules" });
  },
});
