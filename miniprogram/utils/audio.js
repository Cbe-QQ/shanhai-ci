const manifest = require("../audio/manifest.js");

let bgm = null;
let cue = null;
let enabled = true;

function ensure() {
  if (bgm) return;
  try {
    enabled = wx.getStorageSync("shanhai-music") !== "off";
  } catch (error) {
    enabled = true;
  }
  bgm = wx.createInnerAudioContext();
  bgm.src = "/" + manifest.bgm;
  bgm.loop = true;
  bgm.volume = 0.38;
}

function start() {
  ensure();
  if (!enabled) return;
  bgm.play();
}

function toggle() {
  ensure();
  enabled = !enabled;
  wx.setStorageSync("shanhai-music", enabled ? "on" : "off");
  if (enabled) bgm.play();
  else {
    bgm.pause();
    if (cue) cue.stop();
  }
  return enabled;
}

function playEvolve(name) {
  ensure();
  if (!enabled) return;
  const src = manifest.evolve[name];
  if (!src) return;
  if (cue) cue.stop();
  bgm.volume = 0.16;
  cue = wx.createInnerAudioContext();
  cue.src = "/" + src;
  cue.volume = 0.85;
  cue.onEnded(function () {
    bgm.volume = 0.38;
  });
  cue.play();
}

function stop() {
  if (bgm) bgm.stop();
  if (cue) cue.stop();
}

module.exports = { start, toggle, playEvolve, stop, isEnabled: function () { ensure(); return enabled; } };
