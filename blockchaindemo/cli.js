const P2p = require("./P2p");
const Blockchain = require("./Blockchain");
const express = require("express");
const cors = require("cors");
const blockchain = new Blockchain();
const p2p = new P2p(blockchain);
// 主函数：初始化cli命令行页面
function cli(vorpal) {
  vorpal
    .use(welcome)
    .use(connectCommand)
    .use(discoverCommand)
    .use(blockchainCommand)
    .use(peersCommand)
    .use(mineCommand)
    .use(openCommand)
    .use(apiCommand)
    .delimiter("blockchain>>>>>>>>> ")
    .show();
}
module.exports = cli;
// 欢迎指令
function welcome(vorpal) {
  vorpal.log("欢迎来到blockchain命令行界面");
  // 等所有命令注册完成后再打印帮助，否则首屏只能看到 help/exit 两条
  setImmediate(() => vorpal.exec("help"));
}
// 连接节点指令
function connectCommand(vorpal) {
  vorpal
    .command(
      "connect <host> <port>",
      "Connect to a new peer.eg: connect localhost 2727",
    )
    .alias("c")
    .action(function (args, callback) {
      if (args.host && args.port) {
        try {
          p2p.connectToPeer(args.host, args.port);
        } catch (err) {
          this.log(err.message);
        }
      }
      callback();
    });
}
// 发现节点指令，发现网络中的其他节点
function discoverCommand(vorpal) {
  vorpal
    .command("discover", "Discover new peers from your connected peers.")
    .alias("d")
    .action(function (args, callback) {
      try {
        p2p.discoverPeers();
      } catch (err) {
        this.log(err.message);
      }
      callback();
    });
}
// 区块链查看指令，显示当前区块链的所有完整信息
function blockchainCommand(vorpal) {
  vorpal
    .command("blockchain", "Show the current blockchain.")
    .alias("bc")
    .action(function (args, callback) {
      this.log(blockchain);
      callback();
    });
}
// 节点查看指令
function peersCommand(vorpal) {
  vorpal
    .command("peers", "Show the current peers.")
    .alias("p")
    .action(function (args, callback) {
      if (p2p.peers.length === 0) {
        this.log("No peers connected.");
      } else {
        this.log(`已连接的节点数量: ${p2p.peers.length}`);
        p2p.peers.forEach((peer, index) => {
          const host = normalizeHost(peer.peerInfo?.host || peer.remoteAddress || "Unknown");
          const port = peer.peerInfo?.port || peer.remotePort || "Unknown";
          this.log(`Node ${index + 1}: ${host}:${port}`);
        }, this);
      }
      callback();
    });
}
// 挖矿指令
function mineCommand(vorpal) {
  vorpal
    .command("mine <data>", "Mine a new block. eg. mine 'hello111111'")
    .alias("m")
    .action(function (args, callback) {
      if (args.data) {
        blockchain.mine(args.data);
        p2p.broadcastLatest();
      }
      callback();
    });
}
// 开启端口指令
function openCommand(vorpal) {
  vorpal
    .command("open <port>", "Open a port for P2P communication. eg. open 2727")
    .alias("o")
    .action(function (args, callback) {
      const port = Number(args.port);
      if (!Number.isInteger(port) || port <= 0 || port > 65535) {
        this.log("Port not xing.");
        callback();
        return;
      }
      p2p.startServer(port);
      this.log(`Server is running on port ${port}`);
      callback();
    });
}
// 开启api指令
function apiCommand(vorpal) {
  vorpal
    .command("api <port>", "Start api server. eg. api 3001")
    .alias("a")
    .action(function (args, callback) {
      const port = Number(args.port);
      if (!Number.isInteger(port) || port <= 0 || port > 65535) {
        this.log("Port not xing.");
        callback();
        return;
      }
      try {
        initHttpServer(port);
      } catch (err) {
        this.log(`Failed to start api server on port ${port}: ${err.message}`);
      }
      callback();
    });
}

// 与 P2p.js 保持一致：把 "::ffff:127.0.0.1" 还原成 "127.0.0.1"
function normalizeHost(host) {
  if (typeof host !== "string") return host;
  return host.startsWith("::ffff:") ? host.slice(7) : host;
}

// 解析 "host:port" 形式的节点地址，也兼容 { host, port } 对象
function parsePeer(peer) {
  if (peer && typeof peer === "object") {
    const port = Number(peer.port);
    const host = peer.host;
    if (typeof host === "string" && host && Number.isInteger(port) && port > 0 && port <= 65535) {
      return { host, port };
    }
    return null;
  }
  if (typeof peer !== "string") return null;
  const address = peer.trim();
  const index = address.lastIndexOf(":");
  if (index <= 0) return null;
  const host = address.slice(0, index).trim();
  const port = Number(address.slice(index + 1).trim());
  if (!host || !Number.isInteger(port) || port <= 0 || port > 65535) return null;
  return { host, port };
}

function initHttpServer(port) {
  const app = express();
  app.use(cors());
  app.use(express.json());

  app.get("/blocks", (req, res) => {
    res.send(blockchain.blockchain);
  });

  app.post("/mineBlock", (req, res) => {
    const data = req.body.data;
    if (data == null) {
      res.status(400).send("data parameter is missing.");
      return;
    }
    blockchain.mine(data);
    const newBlock = blockchain.latestBlock;
    p2p.broadcastLatest();
    res.send(newBlock);
  });

  app.get("/peers", (req, res) => {
    res.send(
      p2p.peers.map((s) => {
        const host = normalizeHost(s.peerInfo?.host || s.remoteAddress);
        const port = s.peerInfo?.port || s.remotePort;
        return `${host}:${port}`;
      }),
    );
  });

  app.get("/nodeInfo", (req, res) => {
    res.send({
      p2pPort: p2p.serverPort,
      apiPort: port,
      blockCount: blockchain.blockchain.length,
    });
  });

  app.post("/addPeer", (req, res) => {
    // req.body.peer 是 "host:port" 字符串，connectToPeer 需要 (host, port) 两个参数
    const target = parsePeer(req.body && req.body.peer);
    if (!target) {
      res.status(400).json({
        error: 'peer is missing or invalid, expected "host:port", eg. {"peer": "127.0.0.1:2727"}',
      });
      return;
    }

    let socket;
    try {
      socket = p2p.connectToPeer(target.host, target.port);
    } catch (err) {
      res.status(500).json({ error: err.message });
      return;
    }

    const address = `${target.host}:${target.port}`;
    let timer = null;
    const finish = (status, body) => {
      if (timer) clearTimeout(timer);
      if (res.headersSent) return;
      res.status(status).json(body);
    };
    socket.once("connect", () => finish(200, { peer: address, connected: true }));
    socket.once("error", (err) => finish(502, { peer: address, connected: false, error: err.message }));
    // 兜底：避免客户端永久挂起
    timer = setTimeout(() => finish(504, { peer: address, connected: false, error: "connect timeout" }), 5000);
  });

  // 统一错误处理：请求体不是合法 JSON 时返回 JSON 而不是 HTML 堆栈页
  app.use((err, req, res, next) => {
    if (res.headersSent) return next(err);
    const status = err.status || err.statusCode || 500;
    res.status(status).json({ error: err.message });
  });

  const server = app.listen(port, () => {
    console.log(`listening http on port ${port}`);
  });
  server.on("error", (err) => {
    console.error(`API server error on port ${port}: ${err.message}`);
  });
}
