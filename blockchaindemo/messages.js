// 引入消息类型枚举
const messageType = require("./messages-type");

// 消息工厂类：负责创建节点之间通信用的各种消息对象
class Messages {
  // 请求最新的区块
  static getLatestBlock() {
    return {
      type: messageType.REQUEST_LATEST_BLOCK,
    };
  }

  // 响应最新的区块，把本节点最新的区块发送给请求方
  static sendLatestBlock(block) {
    return {
      type: messageType.RECEIVE_LATEST_BLOCK,
      data: block,
    };
  }

  // 请求整个区块链
  static getBlockchain() {
    return {
      type: messageType.REQUEST_LATEST_BLOCKCHAIN,
    };
  }

  // 响应整个区块链，把本节点的整条链发送给请求方
  static sendBlockchain(blockchain) {
    return {
      type: messageType.RECEIVE_LATEST_BLOCKCHAIN,
      data: blockchain,
    };
  }

  // 握手消息，交换节点的监听端口信息
  static sendHandshake(port) {
    return {
      type: messageType.HANDSHAKE,
      data: { port },
    };
  }
}

// 导出消息工厂类，让其他文件可以使用
module.exports = Messages;
