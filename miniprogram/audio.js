(function () {
  const manifest = window.SHANHAI_AUDIO;
  const bgm = new Audio(manifest.bgm);
  bgm.loop = true;
  bgm.volume = 0.38;
  let enabled = localStorage.getItem("shanhai-music") !== "off";
  let started = false;
  let cue = null;

  function apply() {
    bgm.muted = !enabled;
    if (cue) cue.muted = !enabled;
  }

  function start() {
    if (!enabled || started) return;
    const play = bgm.play();
    if (play && play.catch) play.catch(function () {});
    started = true;
  }

  function toggle() {
    enabled = !enabled;
    localStorage.setItem("shanhai-music", enabled ? "on" : "off");
    apply();
    if (enabled) {
      started = false;
      start();
    } else {
      bgm.pause();
    }
    return enabled;
  }

  function playEvolve(name) {
    if (!enabled) return;
    const src = manifest.evolve[name];
    if (!src) return;
    if (cue) {
      cue.pause();
      cue = null;
    }
    bgm.volume = 0.16;
    cue = new Audio(src);
    cue.volume = 0.8;
    cue.onended = function () {
      bgm.volume = 0.38;
    };
    const play = cue.play();
    if (play && play.catch) play.catch(function () {});
  }

  apply();
  window.SHANHAI_MUSIC = { start, toggle, playEvolve, enabled: function () { return enabled; } };
})();
