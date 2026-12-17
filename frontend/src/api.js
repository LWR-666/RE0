// 与 blockchaindemo 后端（cli.js 里的 express 服务）对接的 API 客户端
// 后端接口：
//   GET  /blocks      -> [{ index, previousHash, timestamp, data, hash, nonce }]
//   GET  /nodeInfo    -> { p2pPort, apiPort, blockCount }
//   GET  /peers       -> ["host:p2pPort", ...]
//   POST /mineBlock   -> 新区块 JSON；缺 data 时 400 纯文本
//   POST /addPeer     -> { peer, connected }；参数错误 400，连不上 502

export const STORAGE_KEY = 'blockchain-visualizer/nodes'

// 默认后端地址，可用 .env 里的 VITE_API_BASE 覆盖
export const DEFAULT_API_BASE =
  (import.meta.env && import.meta.env.VITE_API_BASE) || 'http://127.0.0.1:3001'

const REQUEST_TIMEOUT = 4000

/**
 * 把用户输入规范成 http://host:port 形式的 base 地址。
 * 支持：3001 / 127.0.0.1:3001 / http://127.0.0.1:3001 / localhost:3001
 */
export function normalizeBase(input) {
  if (typeof input !== 'string') return null
  let value = input.trim()
  if (!value) return null

  // 纯端口号
  if (/^\d+$/.test(value)) {
    const port = Number(value)
    if (!isValidPort(port)) return null
    return `http://127.0.0.1:${port}`
  }

  if (!/^https?:\/\//i.test(value)) value = `http://${value}`

  let url
  try {
    url = new URL(value)
  } catch {
    return null
  }
  if (!url.port) url.port = '80'
  if (!isValidPort(Number(url.port))) return null
  return `${url.protocol}//${url.hostname}:${url.port}`
}

function isValidPort(port) {
  return Number.isInteger(port) && port > 0 && port < 65536
}

/** 从 base 地址里取出端口，用于「节点 3939」这种标题 */
export function portOf(base) {
  try {
    return new URL(base).port || '80'
  } catch {
    return '--'
  }
}

/** 校验 "host:port" 形式的 P2P 地址（后端 /addPeer 只接受这种格式） */
export function parsePeerAddress(input) {
  if (typeof input !== 'string') return null
  const value = input.trim()
  const index = value.lastIndexOf(':')
  if (index <= 0) return null
  const host = value.slice(0, index).trim()
  const port = Number(value.slice(index + 1).trim())
  if (!host || !isValidPort(port)) return null
  return `${host}:${port}`
}

async function request(base, path, options = {}) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT)
  try {
    const response = await fetch(`${base}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      signal: controller.signal,
      ...options,
    })
    const text = await response.text()
    let body = null
    if (text) {
      try {
        body = JSON.parse(text)
      } catch {
        body = text
      }
    }
    if (!response.ok) {
      // 后端 400 返回纯文本，其余（addPeer 的 502 等）返回 { error }
      const message =
        (body && typeof body === 'object' && body.error) ||
        (typeof body === 'string' && body) ||
        `HTTP ${response.status}`
      throw new Error(message)
    }
    return body
  } catch (err) {
    if (err.name === 'AbortError') throw new Error('请求超时')
    if (err instanceof TypeError) throw new Error('连接被拒绝（后端可能没启动）')
    throw err
  } finally {
    clearTimeout(timer)
  }
}

export const api = {
  blocks: (base) => request(base, '/blocks'),
  nodeInfo: (base) => request(base, '/nodeInfo'),
  peers: (base) => request(base, '/peers'),
  mineBlock: (base, data) =>
    request(base, '/mineBlock', { method: 'POST', body: JSON.stringify({ data }) }),
  addPeer: (base, peer) =>
    request(base, '/addPeer', { method: 'POST', body: JSON.stringify({ peer }) }),
}

/** 支持 ?nodes=3001,3002 直接指定要连的节点，便于分享或演示 */
function nodesFromQuery() {
  try {
    const raw = new URLSearchParams(window.location.search).get('nodes')
    if (!raw) return []
    return [...new Set(raw.split(',').map(normalizeBase).filter(Boolean))]
  } catch {
    return []
  }
}

export function loadNodes() {
  const fromQuery = nodesFromQuery()
  if (fromQuery.length) return fromQuery
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    const list = raw ? JSON.parse(raw) : []
    if (Array.isArray(list) && list.length) {
      return [...new Set(list.map(normalizeBase).filter(Boolean))]
    }
  } catch {
    // 忽略损坏的本地存储
  }
  return [DEFAULT_API_BASE]
}

/** 初始选中的节点：?active=3002 优先，否则用节点列表第一个 */
export function initialActive(list) {
  try {
    const raw = new URLSearchParams(window.location.search).get('active')
    const base = normalizeBase(raw)
    if (base && list.includes(base)) return base
  } catch {
    // 忽略
  }
  return list[0]
}

export function saveNodes(list) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list))
  } catch {
    // 忽略写入失败（隐私模式等）
  }
}
