<script setup>
import { computed, ref } from 'vue'
import { formatTimestamp, fromNow } from '../utils'

const props = defineProps({
  block: { type: Object, required: true },
})

const time = computed(() => formatTimestamp(props.block.timestamp))
const ago = computed(() => fromNow(props.block.timestamp))
const isGenesis = computed(() => Number(props.block.index) === 0)
const copied = ref(false)

async function copyHash() {
  try {
    await navigator.clipboard.writeText(props.block.hash || '')
    copied.value = true
    setTimeout(() => (copied.value = false), 1200)
  } catch {
    // 无剪贴板权限时忽略
  }
}
</script>

<template>
  <article class="blk">
    <div class="blk-side">
      <span class="blk-index">{{ block.index }}</span>
      <span class="blk-label">block</span>
    </div>

    <div class="blk-body">
      <header class="blk-head">
        <span class="blk-time">{{ time }}</span>
        <span class="blk-ago">{{ ago }}</span>
        <span v-if="isGenesis" class="blk-flag">genesis</span>
        <button type="button" class="blk-copy" @click="copyHash">
          {{ copied ? '已复制' : '复制 hash' }}
        </button>
      </header>

      <dl class="blk-fields">
        <div class="field wide">
          <dt>hash</dt>
          <dd class="hash">{{ block.hash }}</dd>
        </div>
        <div class="field wide">
          <dt>prev_hash</dt>
          <dd class="hash dim">{{ block.previousHash }}</dd>
        </div>
        <div class="field">
          <dt>data</dt>
          <dd class="data">{{ block.data }}</dd>
        </div>
        <div class="field">
          <dt>nonce</dt>
          <dd class="mono">{{ block.nonce }}</dd>
        </div>
      </dl>
    </div>
  </article>
</template>

<style scoped>
.blk {
  display: flex;
  background: var(--card);
  border: 1px solid var(--ink);
  transition: box-shadow 0.18s ease, transform 0.18s ease;
}

.blk:hover {
  transform: translateX(2px);
  box-shadow: -4px 0 0 0 var(--hazard), 0 10px 0 -6px rgba(18, 18, 15, 0.18);
}

.blk-side {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  width: 82px;
  flex: 0 0 82px;
  background: var(--ink);
  border-right: 1px solid var(--ink);
  padding: 10px 6px;
}

.blk-index {
  font-family: var(--mono);
  font-size: 26px;
  font-weight: 700;
  line-height: 1;
  color: var(--hazard);
  font-variant-numeric: tabular-nums;
}

.blk-label {
  font-family: var(--mono);
  font-size: 8.5px;
  letter-spacing: 0.28em;
  text-transform: uppercase;
  color: #9a9a8c;
}

.blk-body {
  flex: 1 1 auto;
  min-width: 0;
  padding: 0;
}

.blk-head {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 14px;
  font-size: 12px;
  border-bottom: 1px solid var(--ink);
  background: linear-gradient(180deg, #ffffff, #f4f4ec);
}

/* 头部左侧的黄色装饰块 */
.blk-head::before {
  content: "";
  width: 8px;
  height: 8px;
  background: var(--hazard);
  border: 1px solid var(--ink);
}

.blk-time {
  font-family: var(--mono);
  font-size: 11.5px;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}

.blk-ago {
  font-family: var(--mono);
  font-size: 10.5px;
  letter-spacing: 0.06em;
  color: var(--dim);
}

.blk-flag {
  font-family: var(--mono);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--ink);
  background: var(--hazard);
  border: 1px solid var(--ink);
  padding: 1px 6px;
}

.blk-copy {
  margin-left: auto;
  border: 1px solid var(--line);
  background: transparent;
  color: var(--ink-2);
  font-family: var(--mono);
  font-size: 10px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  padding: 3px 8px;
  cursor: pointer;
  transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}

.blk-copy:hover {
  background: var(--ink);
  border-color: var(--ink);
  color: #fff;
}

.blk-fields {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0;
  margin: 0;
}

.field {
  min-width: 0;
  padding: 11px 14px;
  border-right: 1px solid var(--line-2);
  border-bottom: 1px solid var(--line-2);
}

.field:nth-child(2n) {
  border-right: 0;
}

.field.wide {
  grid-column: 1 / -1;
  border-right: 0;
}

.field.wide + .field.wide {
  border-bottom: 1px solid var(--line-2);
}

.blk-fields > .field:last-child,
.blk-fields > .field:nth-last-child(2) {
  border-bottom: 0;
}

dt {
  display: flex;
  align-items: center;
  gap: 6px;
  font-family: var(--mono);
  font-size: 9px;
  letter-spacing: 0.22em;
  text-transform: uppercase;
  color: var(--dim);
  margin-bottom: 5px;
}

dt::before {
  content: "";
  width: 4px;
  height: 4px;
  background: var(--hazard);
  border: 1px solid rgba(18, 18, 15, 0.7);
  flex: 0 0 auto;
}

dd {
  margin: 0;
  font-size: 13px;
  color: var(--ink);
  word-break: break-all;
  line-height: 1.5;
}

.hash {
  font-family: var(--mono);
  font-size: 11.5px;
  letter-spacing: 0.01em;
  color: var(--ink);
  transition: background 0.15s ease;
}

.hash:hover {
  background: rgba(242, 226, 0, 0.55);
}

.hash.dim {
  color: #6f6f63;
}

.mono {
  font-family: var(--mono);
  font-weight: 600;
}

.data {
  font-weight: 600;
  color: var(--ink);
}

@media (max-width: 620px) {
  .blk-side {
    width: 58px;
    flex-basis: 58px;
  }

  .blk-index {
    font-size: 20px;
  }

  .blk-fields {
    grid-template-columns: 1fr;
  }

  .field {
    border-right: 0;
  }
}
</style>
