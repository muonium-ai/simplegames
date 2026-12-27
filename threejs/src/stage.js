import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { C } from './common.js'

// Use logical game coordinates, with (0,0) at the top left. Geometry and text
// are retained across frames, including the many hundreds of cells in Life.
const tmp = new T.Object3D(),
  shade = new T.Color()
export class Stage {
  constructor(canvas) {
    this.renderer = new T.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      preserveDrawingBuffer: true,
    })
    this.scene = new T.Scene()
    this.material = new T.MeshStandardMaterial({ roughness: 0.74 })
    this.camera = new T.OrthographicCamera(0, 20, 0, -14, 0.1, 180)
    this.camera.position.z = 80
    this.scene.add(new T.HemisphereLight(0xffffff, 0xbcc6fa, 1.86))
    let light = new T.DirectionalLight(0xfff8e9, 1.88)
    light.position.set(-4, 8, 9)
    this.scene.add(light)
    this.batches = {}
    this.textures = new Map()
    this.labels = []
    this.flat = new T.PlaneGeometry()
    this.shapes = {
      tile: new RoundedBoxGeometry(1, 1, 1, 2, 0.12),
      block: new T.BoxGeometry(),
      disk: new T.CircleGeometry(0.5, 32),
      ball: new T.SphereGeometry(0.5, 20, 14),
      hex: new T.CircleGeometry(0.5, 6, Math.PI / 6),
      triangle: new T.CircleGeometry(0.5, 3, Math.PI / 2),
    }
  }
  resize(width, height) {
    let scale = Math.min(2, window.devicePixelRatio || 1)
    const x = Math.round(width * scale),
      y = Math.round(height * scale)
    const el = this.renderer.domElement
    if (x > 0 && y > 0 && (el.width !== x || el.height !== y)) this.renderer.setSize(x, y, false)
  }
  begin(w, h, bg = C.deep) {
    this.scene.background = new T.Color(bg)
    this.camera.right = w
    this.camera.bottom = -h
    this.camera.updateProjectionMatrix()
    this.used = 0
    for (const b of Object.values(this.batches)) b.count = 0
    if (this.model) this.model.visible = false
  }
  shape(kind, x, y, w, h, color, z = 0, depth = 0.16, angle = 0) {
    if (w <= 0 || h <= 0) return
    let b = this.batches[kind]
    if (!b || b.count === b.instanceMatrix.count) {
      let next = new T.InstancedMesh(this.shapes[kind], this.material, b ? b.count * 2 : 128)
      next.count = b?.count || 0
      next.frustumCulled = false
      if (b) {
        next.instanceMatrix.array.set(b.instanceMatrix.array)
        next.setColorAt(0, shade)
        next.instanceColor.array.set(b.instanceColor.array)
        this.scene.remove(b)
        b.dispose()
      }
      b = this.batches[kind] = next
      this.scene.add(b)
    }
    tmp.position.set(x, -y, z)
    tmp.rotation.set(0, 0, -angle)
    tmp.scale.set(w, h, depth)
    tmp.updateMatrix()
    b.setMatrixAt(b.count, tmp.matrix)
    b.setColorAt(b.count++, shade.set(color))
  }
  box(x, y, w, h, c, z = 0, a = 0) {
    this.shape('block', x, y, w, h, c, z, 0.07, a)
  }
  tile(x, y, w, h, c, z = 0, a = 0) {
    this.shape('tile', x, y, w, h, c, z, 0.23, a)
  }
  dot(x, y, r, c, z = 0.2) {
    this.shape('disk', x, y, r * 2, r * 2, c, z, 0.08)
  }
  ball(x, y, r, c, z = 0.4) {
    this.shape('ball', x, y, r * 2, r * 2, c, z, r * 2)
  }
  line(x, y, u, v, width, c, z = 0.2) {
    this.box((x + u) / 2, (y + v) / 2, Math.hypot(v - y, u - x) + 0.01, width, c, z, Math.atan2(v - y, u - x))
  }
  text(value, x, y, size, color = C.white, z = 0.65, max = Infinity) {
    let key = String(value)
    let tex = this.textures.get(key)
    if (!tex) {
      const canvas = document.createElement('canvas'),
        ctx = canvas.getContext('2d')
      const font = 'bold 84px Arial, "Apple Symbols","DejaVu Sans", sans-serif'
      ctx.font = font
      canvas.width = Math.ceil(ctx.measureText(key).width) + 14
      canvas.height = 128
      ctx.font = font
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillStyle = 'white'
      ctx.fillText(key, canvas.width / 2, 68)
      tex = new T.CanvasTexture(canvas)
      tex.colorSpace = T.SRGBColorSpace
      this.textures.set(key, tex)
    }
    let sprite = this.labels[this.used++]
    if (!sprite) {
      sprite = new T.Mesh(this.flat, new T.MeshBasicMaterial({ transparent: true, depthWrite: false }))
      this.scene.add(sprite)
      this.labels.push(sprite)
    }
    sprite.visible = true
    sprite.material.map = tex
    sprite.material.color.set(color)
    const height = size * 1.52
    sprite.scale.set(Math.min(max, (height * tex.image.width) / 128), height, 1)
    sprite.position.set(x, -y, z)
    sprite.renderOrder = this.used
  }
  object(group) {
    if (this.model !== group) {
      this.clearModel()
      this.model = group
      this.scene.add(group)
    }
    group.visible = true
  }
  clearModel() {
    if (!this.model) return
    this.scene.remove(this.model)
    this.model.traverse((o) => {
      o.geometry?.dispose()
      o.material?.dispose()
    })
    this.model = null
  }
  end() {
    for (const b of Object.values(this.batches)) {
      b.instanceMatrix.needsUpdate = true
      if (b.instanceColor) b.instanceColor.needsUpdate = true
    }
    for (let i = this.used; i < this.labels.length; i++) this.labels[i].visible = false
    this.renderer.render(this.scene, this.camera)
    if (this.textures.size > 512) {
      const live = new Set(this.labels.slice(0, this.used).map((s) => s.material.map))
      for (const [key, tex] of this.textures)
        if (!live.has(tex)) {
          this.textures.delete(key)
          tex.dispose()
        }
    }
  }
}
