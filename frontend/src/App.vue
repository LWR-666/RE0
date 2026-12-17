<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import BlockCard from './components/BlockCard.vue'
import {
  DEFAULT_API_BASE,
  api,
  initialActive,
  loadNodes,
  normalizeBase,
  parsePeerAddress,
  portOf,
  saveNodes,
} from './api'

const AUTO_REFRESH_MS = 2000

const nodes = ref(loadNodes())
const nodeStates = ref([])
const activeBase = ref(initialActive(nodes.value) || DEFAULT_API_BASE)

const chain = ref([])
const nodeInfo = ref(null)
const peers = ref([])
const online = ref(false)
const loading = ref(false)

const refreshingNodes = ref(false)
const mining = ref(false)
const connecting = ref(false)

const error = ref('')
const notice = ref('')
const mineData = ref('')
const peerInput = ref('')
const newNodeInput = ref('')
const autoRefresh = ref(true)
const lastUpdated = ref('')

const activePort = computed(() => portOf(activeBase.value))
const activeNode = computed(() => nodeStates.value.find((node) => node.base === activeBase.value))
const statusText = computed(() => {
  if (online.value) return 'CONNECTED'
  return loading.value ? 'CONNECTING' : 'OFFLINE'
})
const statusClass = computed(() => ({
  online: online.value,
  offline: !online.value && !loading.value,
  pending: !online.value && loading.value,
}))
const p2pPort = computed(() => nodeInfo.value?.p2pPort ?? activeNode.value?.p2pPort ?? '--')
const blockCount = computed(() => chain.value.length)

let autoTimer = null
let noticeTimer = null

function clock() {
  const now = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return `${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`
}

function flash(message) {
  notice.value = message
  if (noticeTimer) clearTimeout(noticeTimer)
  noticeTimer = setTimeout(() => (notice.value = ''), 3200)
}

function patchNodeState(base, patch) {
  const index = nodeStates.value.findIndex((node) => node.base === base)
  if (index >= 0) {
    nodeStates.value[index] = { ...nodeStates.value[index], ...patch }
  } else {
    nodeStates.value.push({ base, online: false, blockCount: 0, apiPort: portOf(base), ...patch })
  }
}

async function probeNode(base) {
  try {
    const info = await api.nodeInfo(base)
    return {
      base,
      online: true,
      blockCount: Number(info?.blockCount) || 0,
      p2pPort: info?.p2pPort ?? null,
      apiPort: info?.apiPort ?? portOf(base),
    }
  } catch {
    return { base, online: false, blockCount: 0, p2pPort: null, apiPort: portOf(base) }
  }
}

async function refreshNodes({ selectIfOffline = true } = {}) {
  refreshingNodes.value = true
  try {
    const states = await Promise.all(nodes.value.map(probeNode))
    nodeStates.value = states.sort((a, b) => Number(a.apiPort) - Number(b.apiPort))
    const activeIsOnline = nodeStates.value.some(
      (node) => node.base === activeBase.value && node.online,
    )
    if (selectIfOffline && !activeIsOnline) {
      const fallback = nodeStates.value.find((node) => node.online)
      if (fallback) {
        activeBase.value = fallback.base
        await refreshChain({ silent: true })
      }
    }
  } finally {
    refreshingNodes.value = false
  }
}

async function refreshChain({ silent = false } = {}) {
  if (!silent) loading.value = true
  try {
    const [blocks, info, peerList] = await Promise.all([
      api.blocks(activeBase.value),
      api.nodeInfo(activeBase.value),
      api.peers(activeBase.value),
    ])
    chain.value = Array.isArray(blocks) ? blocks : []
    nodeInfo.value = info
    peers.value = Array.isArray(peerList) ? peerList : []
    online.value = true
    error.value = ''
    lastUpdated.value = clock()
    patchNodeState(activeBase.value, {
      online: true,
      blockCount: chain.value.length,
      p2pPort: info?.p2pPort ?? null,
      apiPort: info?.apiPort ?? activePort.value,
    })
  } catch (err) {
    online.value = false
    error.value = `无法访问 ${activeBase.value}：${err.message}`
    patchNodeState(activeBase.value, { online: false })
  } finally {
    loading.value = false
  }
}

async function selectNode(base) {
  if (base === activeBase.value && online.value) return refreshChain()
  activeBase.value = base
  nodeInfo.value = null
  await refreshChain()
}

async function addNode() {
  const base = normalizeBase(newNodeInput.value)
  if (!base) {
    error.value = '节点地址不合法：可填 3003、127.0.0.1:3003 或 http://127.0.0.1:3003'
    return
  }
  if (!nodes.value.includes(base)) {
    nodes.value = [...nodes.value, base]
    saveNodes(nodes.value)
  }
  newNodeInput.value = ''
  await refreshNodes({ selectIfOffline: false })
  const state = nodeStates.value.find((node) => node.base === base)
  if (state?.online) {
    await selectNode(base)
    flash(`已添加节点 ${portOf(base)}`)
  } else {
    error.value = `${base} 无响应：确认已在那个节点执行「api ${portOf(base)}」`
  }
}

async function removeNode(base) {
  if (nodes.value.length <= 1) return
  nodes.value = nodes.value.filter((item) => item !== base)
  saveNodes(nodes.value)
  nodeStates.value = nodeStates.value.filter((node) => node.base !== base)
  if (activeBase.value === base) {
    activeBase.value = nodes.value[0]
    await refreshChain()
  }
}

async function mine() {
  const data = mineData.value.trim()
  if (!data || mining.value) return
  mining.value = true
  error.value = ''
  try {
    const block = await api.mineBlock(activeBase.value, data)
    mineData.value = ''
    await refreshChain({ silent: true })
    // 同步刷新其它节点的区块数，避免左侧列表显示旧高度
    refreshNodes({ selectIfOffline: false })
    flash(`挖矿成功 #${block?.index ?? chain.value.length - 1}`)
  } catch (err) {
    error.value = `挖矿失败：${err.message}`
  } finally {
    mining.value = false
  }
}

async function connectPeer() {
  const peer = parsePeerAddress(peerInput.value)
  if (!peer) {
    error.value = 'P2P 地址格式应为 host:port，例如 127.0.0.1:2728'
    return
  }
  if (connecting.value) return
  connecting.value = true
  error.value = ''
  try {
    const result = await api.addPeer(activeBase.value, peer)
    peerInput.value = ''
    await refreshChain({ silent: true })
    refreshNodes({ selectIfOffline: false })
    flash(`已连接 ${result?.peer || peer}`)
  } catch (err) {
    error.value = `连接 ${peer} 失败：${err.message}`
  } finally {
    connecting.value = false
  }
}

function startAutoRefresh() {
  stopAutoRefresh()
  let tick = 0
  autoTimer = setInterval(() => {
    if (document.hidden) return
    refreshChain({ silent: true })
    // 每 3 次（约 6 秒）顺便刷新所有节点的区块数，保证列表和链上高度一致
    if (++tick % 3 === 0 && !refreshingNodes.value) {
      refreshNodes({ selectIfOffline: false })
    }
  }, AUTO_REFRESH_MS)
}

function stopAutoRefresh() {
  if (autoTimer) {
    clearInterval(autoTimer)
    autoTimer = null
  }
}

watch(autoRefresh, (enabled) => (enabled ? startAutoRefresh() : stopAutoRefresh()))

onMounted(async () => {
  await refreshNodes({ selectIfOffline: false })
  await refreshChain()
  if (autoRefresh.value) startAutoRefresh()
})

onBeforeUnmount(() => {
  stopAutoRefresh()
  if (noticeTimer) clearTimeout(noticeTimer)
})
</script>

<template>
  <div class="shell">
    <header class="masthead">
      <div class="identity">
        <span class="glyph">▚</span>
        <div class="identity-text">
          <h1>ledger<span class="slash">/</span>view</h1>
          <p>blockchaindemo · 实时链浏览器</p>
        </div>
      </div>

      <div class="head-state">
        <span class="pill" :class="statusClass">
          <span class="led"></span>{{ statusText }}
        </span>
        <dl class="head-meta">
          <div>
            <dt>P2P</dt>
            <dd>{{ p2pPort }}</dd>
          </div>
          <div>
            <dt>API</dt>
            <dd>{{ activePort }}</dd>
          </div>
          <div>
            <dt>HEIGHT</dt>
            <dd>{{ blockCount }}</dd>
          </div>
        </dl>
      </div>
    </header>

    <div class="layout">
      <aside class="side">
        <section class="panel">
          <h2><em>01</em>节点<span class="count">{{ nodeStates.length }}</span></h2>
          <ul class="node-list">
            <li
              v-for="node in nodeStates"
              :key="node.base"
              class="node"
              :class="{ active: node.base === activeBase, down: !node.online }"
            >
              <button type="button" class="node-main" @click="selectNode(node.base)">
                <span class="dot"></span>
                <span class="node-port">:{{ node.apiPort }}</span>
                <span class="node-meta">{{ node.online ? `${node.blockCount} blk` : 'offline' }}</span>
              </button>
              <button
                v-if="nodes.length > 1"
                type="button"
                class="node-drop"
                title="移除节点"
                @click.stop="removeNode(node.base)"
              >
                ×
              </button>
            </li>
            <li v-if="!nodeStates.length" class="node-empty">没有节点</li>
          </ul>
          <div class="row">
            <input
              v-model="newNodeInput"
              class="field"
              placeholder="3003"
              aria-label="新节点端口"
              @keyup.enter="addNode"
            />
            <button type="button" class="btn square" title="添加节点" @click="addNode">+</button>
          </div>
          <button
            type="button"
            class="btn ghost wide"
            :disabled="refreshingNodes"
            @click="refreshNodes()"
          >
            {{ refreshingNodes ? '探测中…' : '重新探测' }}
          </button>
        </section>

        <section class="panel">
          <h2><em>02</em>P2P 连接<span class="count">{{ peers.length }}</span></h2>
          <div class="row">
            <input
              v-model="peerInput"
              class="field"
              placeholder="127.0.0.1:2728"
              aria-label="P2P 地址"
              @keyup.enter="connectPeer"
            />
            <button
              type="button"
              class="btn"
              :disabled="connecting"
              @click="connectPeer"
            >
              {{ connecting ? '…' : '连接' }}
            </button>
          </div>
          <ul v-if="peers.length" class="peer-list">
            <li v-for="peer in peers" :key="peer" class="peer">{{ peer }}</li>
          </ul>
          <p v-else class="hint">尚未与其他节点握手</p>
        </section>

        <section class="panel">
          <h2><em>03</em>挖矿</h2>
          <input
            v-model="mineData"
            class="field"
            placeholder="区块数据，例如 hello"
            aria-label="区块数据"
            @keyup.enter="mine"
          />
          <button
            type="button"
            class="btn primary wide"
            :disabled="mining || !mineData.trim()"
            @click="mine"
          >
            {{ mining ? '挖矿中…' : '挖出新区块' }}
          </button>
          <p class="hint">难度 3 · 出块后全网自动同步</p>
        </section>
      </aside>

      <main class="main">
        <div class="chain-bar">
          <button type="button" class="btn ghost" :disabled="loading" @click="refreshChain()">
            刷新链
          </button>
          <label class="switch">
            <input v-model="autoRefresh" type="checkbox" />
            <span>自动刷新 2s</span>
          </label>
          <span class="spacer"></span>
          <span class="stamp">{{ lastUpdated ? `更新于 ${lastUpdated}` : '—' }}</span>
        </div>

        <div v-if="error" class="banner error">
          <span>{{ error }}</span>
          <button type="button" class="banner-x" @click="error = ''">×</button>
        </div>
        <div v-else-if="notice" class="banner ok">{{ notice }}</div>

        <ol v-if="chain.length" class="chain">
          <li v-for="(block, index) in chain" :key="`${block.hash}-${index}`" class="chain-item">
            <BlockCard :block="block" />
          </li>
        </ol>
        <div v-else-if="loading" class="placeholder">读取区块中…</div>
        <div v-else class="placeholder">
          <p>这条链还是空的</p>
          <p class="hint">先在后端执行 <code>open {{ p2pPort }}</code> 与 <code>api {{ activePort }}</code>，再挖一条</p>
        </div>
      </main>
    </div>
  </div>
</template>
