/**
 * 区块时间戳格式化。
 * 后端（Block.js）用的是毫秒时间戳，例如创世块 1508270000000。
 * 历史上有人直接把这个值当秒再乘 1000，结果年份变成 49765 年——这里做了兼容判断：
 * 小于 1e11 视为秒级时间戳，否则视为毫秒。
 */
export function toDate(timestamp) {
  const value = Number(timestamp)
  if (!Number.isFinite(value) || value <= 0) return null
  const ms = value < 1e11 ? value * 1000 : value
  const date = new Date(ms)
  return Number.isNaN(date.getTime()) ? null : date
}

const pad = (n) => String(n).padStart(2, '0')

export function formatTimestamp(timestamp) {
  const date = toDate(timestamp)
  if (!date) return '时间未知'
  const y = date.getFullYear()
  const m = pad(date.getMonth() + 1)
  const d = pad(date.getDate())
  const hh = pad(date.getHours())
  const mm = pad(date.getMinutes())
  const ss = pad(date.getSeconds())
  return `${y}-${m}-${d} ${hh}:${mm}:${ss}`
}

/** 相对时间，例如「3 分钟前」 */
export function fromNow(timestamp) {
  const date = toDate(timestamp)
  if (!date) return ''
  const diff = Date.now() - date.getTime()
  if (diff < 0) return '刚刚'
  const sec = Math.floor(diff / 1000)
  if (sec < 60) return `${sec} 秒前`
  const min = Math.floor(sec / 60)
  if (min < 60) return `${min} 分钟前`
  const hour = Math.floor(min / 60)
  if (hour < 24) return `${hour} 小时前`
  return `${Math.floor(hour / 24)} 天前`
}
