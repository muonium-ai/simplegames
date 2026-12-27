import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { base, C, range, clamp } from './common.js'

// Each sticker has a lattice position and an outward normal. Both views read
// these same coordinates. Right and down are in the local frame of each face.
const vec = (...a) => new T.Vector3(...a)
const faces = {
  U: [vec(0, 1, 0), vec(1, 0, 0), vec(0, 0, 1), 1, 0, C.white],
  F: [vec(0, 0, 1), vec(1, 0, 0), vec(0, -1, 0), 1, 1, C.mint],
  R: [vec(1, 0, 0), vec(0, 0, -1), vec(0, -1, 0), 2, 1, C.red],
  B: [vec(0, 0, -1), vec(-1, 0, 0), vec(0, -1, 0), 3, 1, C.blue],
  L: [vec(-1, 0, 0), vec(0, 0, 1), vec(0, -1, 0), 0, 1, C.orange],
  D: [vec(0, -1, 0), vec(1, 0, 0), vec(0, 0, -1), 1, 2, C.gold],
}
export const letters = Object.keys(faces)
export const stickers = () =>
  Object.values(faces).flatMap(([n, r, d, , , color]) =>
    range(9).map((i) => ({
      n: n.clone(),
      p: n
        .clone()
        .addScaledVector(r, (i % 3) - 1)
        .addScaledVector(d, Math.floor(i / 3) - 1),
      color,
    })),
  )
function rotate(p, axis, angle) {
  return p.clone().applyAxisAngle(axis, angle)
}
export function turn(list, key) {
  const axis = faces[key[0]][0],
    angle = key.length > 1 ? Math.PI / 2 : -Math.PI / 2
  for (const s of list)
    if (s.p.dot(axis) === 1) {
      s.p = rotate(s.p, axis, angle).round()
      s.n = rotate(s.n, axis, angle).round()
    }
}
export function solved(list) {
  return Object.values(faces).every(([n, , , , , c]) =>
    list.filter((s) => s.n.equals(n)).every((s) => s.color === c),
  )
}
const inverse = (key) => (key.length === 1 ? key + "'" : key[0])

export function cube(seed, solid) {
  const g = base(12.6, 9.6, seed),
    list = stickers(),
    path = []
  let active = null,
    solving = false,
    reverse = false,
    drag
  const group = new T.Group()
  group.position.set(6.3, -4.8, 0)
  group.scale.setScalar(1.76)
  group.rotation.set(0.51, -0.61, 0, 'XYZ')
  const blocks = []
  if (solid) {
    const geom = new RoundedBoxGeometry(0.978, 0.978, 0.978, 2, 0.08)
    const black = new T.MeshStandardMaterial({ color: 0x131c30 })
    for (let x = -1; x <= 1; x++)
      for (let y = -1; y <= 1; y++)
        for (let z = -1; z <= 1; z++) {
          const obj = new T.Mesh(geom, black)
          blocks.push({ obj, p: vec(x, y, z) })
          group.add(obj)
        }
    const faceGeom = new RoundedBoxGeometry(0.89, 0.89, 0.046, 2, 0.024)
    for (const s of list) {
      s.obj = new T.Mesh(faceGeom, new T.MeshStandardMaterial({ color: s.color }))
      group.add(s.obj)
    }
  }
  function render() {
    const axis = active && faces[active.key[0]][0]
    const angle = active
      ? (((active.key.length > 1 ? 1 : -1) * Math.PI) / 2) * (0.5 - 0.5 * Math.cos(active.t * Math.PI))
      : 0
    const q = active ? new T.Quaternion().setFromAxisAngle(axis, angle) : new T.Quaternion()
    for (const { p, obj } of blocks) {
      obj.quaternion.identity()
      obj.position.copy(p)
      if (axis && p.dot(axis) === 1) {
        obj.position.applyQuaternion(q)
        obj.quaternion.copy(q)
      }
    }
    for (const { p, n, obj } of list) {
      obj.position.copy(p).addScaledVector(n, 0.5)
      obj.quaternion.setFromUnitVectors(vec(0, 0, 1), n)
      if (axis && p.dot(axis) === 1) {
        obj.position.applyQuaternion(q)
        obj.quaternion.premultiply(q)
      }
    }
  }
  function scramble() {
    active = null
    solving = false
    while (path.length) turn(list, inverse(path.pop()))
    for (let i = 0; i < 20; i++) {
      let a = g.random.pick(letters.filter((l) => l !== path.at(-1)?.[0])) + (g.random() < 0.5 ? "'" : '')
      turn(list, a)
      path.push(a)
    }
    g.score = 0
  }
  function start(k) {
    if (!active) active = { key: k, t: 0 }
  }
  g.press = (k, shift) => {
    const key = k.toUpperCase()
    if (letters.includes(key) && !solving) start(key + (shift || reverse ? "'" : ''))
    if (k === 'i') {
      reverse = !reverse
      g.buttons[6][1] = reverse ? 'Inverse on' : 'Inverse off'
    }
    if (k === 's') solving = !solving
    if (k === 'x') scramble()
  }
  g.buttons = [
    ...letters.map((k) => [k.toLowerCase(), k]),
    ['i', 'Inverse off'],
    ['x', 'Mix'],
    ['s', 'Solve'],
  ]
  g.tap = (x, y) => {
    if (solid) drag = [x, y]
    else
      for (const [k, [, , , i, j]] of Object.entries(faces))
        if (Math.floor(x / 3.15) === i && Math.floor(y / 3.15) === j) g.press(k)
  }
  g.drag = (x, y) => {
    if (drag) {
      group.rotation.y += (x - drag[0]) * 0.43
      group.rotation.x = clamp(group.rotation.x + (y - drag[1]) * 0.43, -1.52, 1.52)
      drag = [x, y]
    }
  }
  g.up = () => (drag = null)
  g.update = (dt) => {
    if (solving && !active && path.length) start(inverse(path.at(-1)))
    if (active) {
      active.t += dt / (solid ? 0.22 : 0.15)
      if (active.t >= 1) {
        const k = active.key
        turn(list, k)
        if (path.at(-1) === inverse(k)) path.pop()
        else path.push(k)
        active = null
        g.score++
        if (solved(list)) {
          solving = false
          g.result = 'Cube solved!'
        }
      }
    }
    g.status =
      (solving ? 'Solving · ' : '') + (active?.key || 'Ready') + ' · ' + path.length + ' turns in history'
  }
  g.paint = (d) => {
    if (solid) {
      render()
      d.object(group)
      return
    }
    for (const { p, n, color } of list) {
      const [, right, down, x, y] = Object.values(faces).find(([v]) => v.equals(n))
      d.tile(x * 3.15 + 1.575 + p.dot(right), y * 3.15 + 1.65 + p.dot(down), 0.93, 0.93, color)
    }
  }
  scramble()
  return g
}
