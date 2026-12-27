export const C = {
  ink: 0x12213a,
  deep: 0x0a1327,
  base: 0x1e3352,
  slate: 0x345073,
  white: 0xf4faff,
  muted: 0x94afcb,
  mint: 0x4ae3af,
  cyan: 0x4ccff6,
  blue: 0x547ffc,
  pink: 0xff709b,
  red: 0xff6456,
  gold: 0xffcd54,
  purple: 0xb799ff,
  orange: 0xff9243,
}
export const palette = [C.cyan, C.gold, C.mint, C.red, C.purple, C.pink, C.orange, C.blue]
export const range = (n) => Array.from({ length: n }, (_, i) => i)
export const clamp = (x, low, high) => Math.max(low, Math.min(x, high))
export const mod = (a, n) => ((a % n) + n) % n
export const dirs = [
  [1, 0],
  [0, 1],
  [-1, 0],
  [0, -1],
]
export const arrows = ['ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp']
export const dpad = arrows.map((k, i) => [k, '→↓←↑'[i]])
export function rng(seed) {
  let a = seed >>> 0
  const r = () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t ^= t + Math.imul(t ^ (t >>> 7), 61 | t)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
  r.int = (n) => Math.floor(r() * n)
  r.pick = (a) => a[r.int(a.length)]
  r.shuffle = (a) => {
    for (let i = a.length - 1; i > 0; i--) {
      let j = r.int(i + 1)
      ;[a[i], a[j]] = [a[j], a[i]]
    }
    return a
  }
  return r
}
export function base(w, h, seed) {
  return { w, h, random: rng(seed), score: 0, status: '', result: '', buttons: [], auto: false }
}
export function timer(period, fn) {
  let t = 0
  return (dt) => {
    t += dt
    const p = typeof period === 'function' ? period() : period
    if (t >= p) {
      t %= p
      fn()
    }
  }
}
export function stars(d, w, h) {
  for (let i = 0; i < 75; i++)
    d.dot(mod(i * i * 7.53, w), mod(i * 3.816, h), i % 7 ? 0.021 : 0.04, i % 4 ? C.slate : C.muted, -0.08)
}
export function grid(d, w, h, color = C.base) {
  for (let i = 1; i < w; i++) d.box(i, h / 2, 0.025, h, color, -0.09)
  for (let j = 1; j < h; j++) d.box(w / 2, j, w, 0.025, color, -0.09)
}
