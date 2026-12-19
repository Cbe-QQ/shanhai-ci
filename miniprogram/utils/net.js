const DEFAULT_URL = "ws://127.0.0.1:8787";

let socket = null;
let listeners = [];

function url() {
  return wx.getStorageSync("shanhai-server") || DEFAULT_URL;
}

function setUrl(next) {
  wx.setStorageSync("shanhai-server", next || DEFAULT_URL);
}

function onMessage(handler) {
  listeners.push(handler);
  return function () {
    listeners = listeners.filter((item) => item !== handler);
  };
}

function emit(payload) {
  listeners.forEach((handler) => handler(payload));
}

function connect() {
  if (socket) return Promise.resolve();
  return new Promise((resolve, reject) => {
    const task = wx.connectSocket({ url: url() });
    socket = task;
    task.onOpen(() => resolve());
    task.onError(() => {
      socket = null;
      reject(new Error("连不上服务器"));
    });
    task.onClose(() => {
      socket = null;
      emit({ type: "close" });
    });
    task.onMessage((event) => {
      try {
        emit(JSON.parse(event.data));
      } catch (error) {
        emit({ type: "error", error: "服务器消息无法读取" });
      }
    });
  });
}

function send(payload) {
  if (!socket) return;
  socket.send({ data: JSON.stringify(payload) });
}

function close() {
  if (!socket) return;
  socket.close({});
  socket = null;
}

module.exports = { DEFAULT_URL, url, setUrl, connect, send, close, onMessage };
