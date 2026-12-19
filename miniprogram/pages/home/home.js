const DEFAULTS = ["甲", "乙", "丙", "丁"];

Page({
  data: {
    counts: [2, 3, 4],
    count: 2,
    names: ["甲", "乙"],
  },

  onLoad() {
    const saved = wx.getStorageSync("shanhai-players");
    if (saved && saved.length >= 2 && saved.length <= 4) {
      this.setData({ count: saved.length, names: saved });
    }
  },

  setCount(event) {
    const count = Number(event.currentTarget.dataset.n);
    const names = this.data.names.slice();
    while (names.length < count) names.push(DEFAULTS[names.length]);
    this.setData({ count, names: names.slice(0, count) });
  },

  rename(event) {
    const index = Number(event.currentTarget.dataset.i);
    const names = this.data.names.slice();
    names[index] = event.detail.value;
    this.setData({ names });
  },

  start() {
    const names = this.data.names.map((name, index) => name.trim() || DEFAULTS[index]);
    wx.setStorageSync("shanhai-players", names);
    wx.redirectTo({ url: "/pages/game/game" });
  },

  openRules() {
    wx.navigateTo({ url: "/pages/rules/rules" });
  },
});
