// Three-dimensional stills for the game shelf. Rendered once by npm run covers.
import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
const ink = 0x232847,
  blue = 0x3261ee,
  red = 0xff4935,
  green = 0x12b979,
  yellow = 0xffbc22,
  orange = 0xff7728,
  white = 0xfffaf1,
  purple = 0x9554ed,
  pink = 0xff5787
const palette = [red, yellow, blue, green, purple, orange, pink]
let renderer
export function cover(id) {
  renderer ??= new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true })
  renderer.setSize(720, 420)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFShadowMap
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-6, 6, 3.5, -3.5, 0.1, 100)
  camera.position.set(0, 0, 22)
  const group = new T.Group()
  scene.add(group)
  const key = new T.DirectionalLight(0xfff8e8, 2.25)
  key.position.set(-5, 8, 10)
  key.castShadow = true
  Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7 })
  key.shadow.mapSize.set(1024, 1024)
  key.shadow.normalBias = 0.03
  scene.add(key, new T.HemisphereLight(0xfffaff, 0xb5bbff, 1.67))
  const ground = new T.Mesh(new T.PlaneGeometry(30, 20), new T.ShadowMaterial({ opacity: 0.16 }))
  ground.receiveShadow = true
  ground.position.z = -1.7
  scene.add(ground)
  function add(geometry, c, x, y, z, parent = group) {
    const mesh = new T.Mesh(geometry, new T.MeshStandardMaterial({ color: c, roughness: 0.52 }))
    mesh.position.set(x, y, z)
    mesh.castShadow = true
    mesh.receiveShadow = true
    parent.add(mesh)
    return mesh
  }
  const box = (x, y, z, w, h, t, c, r = 0.11, parent) =>
    add(new RoundedBoxGeometry(w, h, t, 3, r), c, x, y, z, parent)
  const ball = (x, y, z, r, c) => add(new T.SphereGeometry(r, 32, 24), c, x, y, z)
  function label(text, x, y, z, s, c = white, parent = group) {
    const cv = document.createElement('canvas')
    cv.width = 512
    cv.height = 256
    const ctx = cv.getContext('2d')
    ctx.font = '1000 180px Arial, sans-serif'
    ctx.fillStyle = '#fff'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(text, 256, 135, 490)
    const map = new T.CanvasTexture(cv)
    const m = new T.Mesh(
      new T.PlaneGeometry(2.8 * s, 1.4 * s),
      new T.MeshBasicMaterial({ map, color: c, transparent: true, depthWrite: false }),
    )
    m.position.set(x, y, z)
    parent.add(m)
  }
  group.rotation.set(0.32, -0.37, 0.08)
  function tile(x, y, z, c, text) {
    box(x, y, z, 2.06, 2.06, 0.85, c, 0.19)
    label(text, x, y, z + 0.44, 1.45)
  }
  if (id === '2048') {
    tile(-1.14, 1.02, 0, yellow, '2')
    tile(1.02, 1.02, 0, orange, '4')
    tile(-1.14, -1.13, 0, red, '8')
    tile(1.02, -1.13, 0, purple, '16')
  } else if (id === 'bricks') {
    group.rotation.set(0.28, -0.32, -0.11)
    for (let j = 0; j < 3; j++)
      for (let i = 0; i < 5; i++)
        if (j !== 2 || i !== 2)
          box((i - 2) * 1.38, 1.85 - j * 0.86, 0, 1.31, 0.78, 0.78, [red, orange, yellow][j])
    box(0.1, -2.05, 0, 3.45, 0.51, 0.8, blue, 0.24)
    ball(-0.17, -0.74, 0.1, 0.48, white)
  } else if (id.startsWith('rubiks')) {
    group.rotation.set(0.49, -0.65, -0.11)
    for (let i = -1; i <= 1; i++)
      for (let j = -1; j <= 1; j++)
        for (let k = -1; k <= 1; k++) {
          if (id === 'rubiks' && k !== 0) continue
          box(i * 1.29, j * 1.29, k * 1.29, 1.27, 1.27, 1.27, ink, 0.13)
          const col = (n) => palette[(n * 3 + 11 + i * 2 + j + 2 * k) % 6]
          if (k === 1 || id === 'rubiks')
            box(i * 1.29, j * 1.29, k * 1.29 + 0.64, 1.11, 1.11, 0.095, id === 'rubiks' ? col(2) : red)
          if (i === 1) box(1.94, j * 1.29, k * 1.29, 0.095, 1.11, 1.11, blue)
          if (j === 1) box(i * 1.29, 1.94, k * 1.29, 1.11, 0.095, 1.11, yellow)
        }
  } else if (id.includes('snake')) {
    const path = [
      [-3, -1],
      [-2, -1],
      [-1, -1],
      [-1, 0],
      [-1, 1],
      [0, 1],
      [1, 1],
    ]
    for (const [i, [x, y]] of path.entries())
      box(x, y, 0, 0.98, 0.98, 0.98, id === 'snake' ? green : palette[i % 3], 0.22)
    for (let y of [0.78, 1.26]) {
      ball(1.2, y, 0.52, 0.153, white)
      ball(1.24, y, 0.64, 0.09, ink)
    }
    ball(3, -0.83, 0, 0.74, red)
    box(3, 0.03, 0, 0.22, 0.49, 0.2, ink).rotation.z = -0.25
    box(3.32, 0.16, 0, 0.62, 0.3, 0.25, green).rotation.z = 0.43
  } else if (id === 'tetris') {
    const forms = [
      [-2, -1, 1],
      [-2, 0, 1],
      [-2, 1, 1],
      [-1, -1, 1],
      [-1, 0, 4],
      [0, 0, 4],
      [0, 1, 4],
      [1, 0, 4],
      [0, -1, 0],
      [1, -1, 0],
      [1, -2, 0],
      [2, -2, 0],
      [2, 1, 2],
      [2, 2, 2],
      [1, 2, 2],
      [1, 1, 2],
    ]
    for (const [x, y, c] of forms) box(x * 1.01, y * 1.01, 0, 0.99, 0.99, 1, palette[c], 0.115)
  } else if (id.startsWith('chess')) {
    group.rotation.set(0.14, -0.26, 0)
    for (let y = 0; y < 3; y++)
      for (let x = 0; x < 5; x++)
        box((x - 2) * 1.35, -1.75, (y - 1) * 1.35, 1.35, 0.29, 1.35, (x + y) % 2 ? 0x6870bf : white, 0.035)
    for (let side of [-1, 1]) {
      let x = side * 1.17,
        c = side < 0 ? ink : white
      const pts = [
        [0, 0],
        [1, 0],
        [0.99, 0.26],
        [0.76, 0.37],
        [0.82, 0.58],
        [0.51, 0.66],
        [0.37, 1.6],
        [0.71, 1.83],
        [0.72, 2.04],
        [0.35, 2.12],
        [0, 2.12],
      ].map(([x, y]) => new T.Vector2(x, y))
      add(new T.LatheGeometry(pts, 40), c, x, -1.59, 0)
      if ((id === 'chess-game' && side < 0) || id === 'chess') {
        box(x, 1.15, 0, 0.38, 1.5, 0.4, c)
        box(x, 1.35, 0, 1.13, 0.36, 0.39, c)
      } else ball(x, 1.12, 0, 0.73, c)
    }
  } else if (['blackjack', 'solitaire', 'klondike'].includes(id)) {
    const num = id === 'blackjack' ? 2 : 3
    for (let i = 0; i < num; i++) {
      const p = new T.Group()
      group.add(p)
      p.position.set((i - (num - 1) / 2) * 1.97, 0, i * 0.34)
      p.rotation.z = (num / 2 - i - 0.5) * 0.4
      box(0, 0, 0, 2.98, 4.22, 0.3, white, 0.14, p)
      label(
        id === 'blackjack' ? ['A', 'K'][i] : id === 'klondike' ? ['K', 'Q', 'J'][i] : ['3', '2', 'A'][i],
        -0.88,
        1.4,
        0.17,
        0.72,
        i % 2 ? ink : red,
        p,
      )
      label(i % 2 ? '♠' : '♥', 0, -0.14, 0.17, 1.86, i % 2 ? ink : red, p)
    }
  } else if (id === 'grid-maze' || id === 'hex-maze') {
    box(0, 0, -0.38, 6.55, 4.67, 0.52, 0x3652b9)
    if (id === 'grid-maze') {
      for (const [x, y, w, h] of [
        [0, 2, 6, 0.28],
        [0, -2, 6, 0.28],
        [-3, 0.55, 0.3, 3],
        [3, -0.55, 0.3, 3],
        [-1.8, 1, 0.28, 2],
        [0.6, 1.08, 2.6, 0.28],
        [1.75, 0.2, 0.28, 1.8],
        [-0.75, -0.16, 2.6, 0.28],
        [-0.55, -1.2, 0.28, 1.55],
        [1.77, -0.65, 1.96, 0.28],
      ])
        box(x, y, 0.19, w, h, 0.66, white)
    } else
      for (let y = -2; y <= 2; y++)
        for (let x = -3; x <= 3; x++)
          if ((13 + x + y * 2) % 4 > 0)
            add(
              new T.CylinderGeometry(0.45, 0.45, 0.6, 6),
              white,
              x * 0.8 + (y % 2) * 0.38,
              y * 0.7,
              0.18,
            ).rotation.x = Math.PI / 2
    ball(-2.47, -1.38, 0.6, 0.4, yellow)
    ball(2.49, 1.49, 0.6, 0.4, red)
  } else if (id === 'flappybird') {
    ball(0, 0, 0, 1.79, yellow)
    ball(-1.24, -0.24, 0.76, 1, orange)
    ball(0.73, 0.63, 1.19, 0.78, white)
    ball(1, 0.61, 1.89, 0.28, ink)
    box(1.8, -0.43, 0.72, 1.64, 0.64, 1.18, red, 0.27)
    for (const [x, y] of [
      [-3.55, 3],
      [3.83, -3],
    ]) {
      box(x, y, 0, 1.4, 3.95, 1.4, green)
      box(x, y * 0.4, 0, 1.83, 0.59, 1.68, green)
    }
  } else if (id.startsWith('mine')) {
    for (let i = -1; i <= 1; i++)
      for (let j = -1; j <= 1; j++) {
        box(i * 1.56, j * 1.56, -0.34, 1.49, 1.49, 0.47, white)
        if (i || j)
          label(
            id === 'minesweeper-probability' ? (i + j + 3) * 10 + '%' : String(((4 + i + j) % 3) + 1),
            i * 1.56,
            j * 1.56,
            -0.08,
            0.91,
            palette[(4 + i + j) % 4],
          )
      }
    if (id === 'minesweeper-solver') {
      box(0, 0, 0.3, 0.3, 3.72, 0.3, ink)
      box(0.84, 1.27, 0.34, 1.8, 1.13, 0.38, red)
    } else {
      ball(0, 0, 0.86, 1.14, ink)
      for (let i = 0; i < 8; i++) {
        let a = (i * Math.PI) / 4
        ball(Math.cos(a) * 1.26, Math.sin(a) * 1.26, 0.84, 0.19, ink)
      }
      ball(-0.3, 0.45, 1.88, 0.19, white)
    }
  } else if (id === 'sudoku' || id === 'slidergame') {
    for (let i = 0; i < 9; i++) {
      if (i === 8 && id === 'slidergame') continue
      const x = ((i % 3) - 1) * 1.57,
        y = (1 - Math.floor(i / 3)) * 1.57
      box(x, y, 0, 1.5, 1.5, 0.58, id === 'sudoku' ? white : palette[i % 7])
      label(
        id === 'sudoku' ? [1, 6, 8, 2, 4, 7, 9, 3, 5][i] : i + 1,
        x,
        y,
        0.32,
        1.14,
        id === 'sudoku' ? blue : white,
      )
    }
  } else if (id === 'pong') {
    for (let i of [-1, 1]) box(i * 3, i * 0.65, 0, 0.57, 3.54, 0.71, i === 1 ? pink : blue, 0.24)
    ball(0.56, 0.28, 0, 0.65, white)
    for (let i = 0; i < 5; i++) box(-0.45 - i * 0.5, 0.28 - i * 0.2, 0, 0.28, 0.23, 0.3, yellow)
  } else if (id === 'spaceinvaders' || id === 'gameoflife') {
    const form =
      id === 'spaceinvaders'
        ? [
            '00100000100',
            '00010001000',
            '00111111100',
            '01101110110',
            '11111111111',
            '10111111101',
            '10100000101',
            '00011011000',
          ]
        : ['000110010', '011001011', '001101001', '100000100', '110110010', '010010110', '110011000']
    form.forEach((row, i) =>
      [...row].forEach((s, j) => {
        if (s === '1')
          box(
            (j - row.length / 2 + 0.5) * 0.64,
            (form.length / 2 - i - 0.5) * 0.64,
            0,
            0.63,
            0.63,
            0.75,
            id === 'gameoflife' ? palette[(j + i) % 4] : purple,
          )
      }),
    )
  } else if (id === 'genetic-car') {
    box(0, 0, 0, 5.86, 1.42, 2.16, red, 0.39)
    box(-0.25, 0.9, 0, 3.18, 1.46, 2, red, 0.39)
    for (let i of [-1, 1]) {
      box(-0.25 + i * 0.71, 1, 1, 1.15, 0.87, 0.1, ink)
      for (let z of [-1, 1]) {
        ball(i * 1.85, -0.76, z, 0.88, ink)
        ball(i * 1.85, -0.76, z * 1.58, 0.42, white)
      }
    }
  } else {
    group.rotation.z = -0.55
    add(new T.CylinderGeometry(0.65, 0.95, 2.9, 20), white, 0, 0, 0)
    add(new T.ConeGeometry(0.69, 1.37, 20), red, 0, 2.11, 0)
    for (const i of [-1, 1]) box(i * 0.97, -0.72, 0, 0.53, 1.72, 0.8, blue).rotation.z = i * 0.29
    ball(0, 0.29, 0.65, 0.46, blue)
    add(new T.ConeGeometry(0.48, 1.23, 20), orange, 0, -2.03, 0).rotation.z = Math.PI
    for (const i of [-1, 1]) add(new T.IcosahedronGeometry(0.72), ink, i * 2.9, 0.5, 0)
  }
  renderer.render(scene, camera)
  const image = renderer.domElement.toDataURL('image/webp', 0.94)
  scene.traverse((o) => {
    o.geometry?.dispose()
    o.material?.map?.dispose()
    o.material?.dispose()
  })
  key.shadow.dispose()
  return image
}
