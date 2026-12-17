// 开发/演示用的常驻启动器：一次拉起 P2P 监听 + HTTP API 监听，保持进程存活。
// 用法：P2P_PORT=2727 API_PORT=3001 node _serve.js
const vorpal = require("vorpal")();
require("./cli")(vorpal);

const p2pPort = Number(process.env.P2P_PORT || 2727);
const apiPort = Number(process.env.API_PORT || 3001);

(async () => {
  await vorpal.exec(`open ${p2pPort}`);
  await vorpal.exec(`api ${apiPort}`);
  console.log(`[serve] p2p=${p2pPort} api=${apiPort}`);
})();
