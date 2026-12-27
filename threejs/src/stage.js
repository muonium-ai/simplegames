import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { C } from './common.js'
import { defaultView, frameCamera } from './camera.js'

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
    this.material = new T.MeshStandardMaterial({ roughness: 0.85 })
    this.baseMaterial = new T.MeshLambertMaterial()
    this.renderer.localClippingEnabled = true
    this.camera = new T.OrthographicCamera(0, 20, 0, -14, 0.1, 180)
    this.viewState = { ...defaultView }
    this.ray = new T.Raycaster()
    this.surface = new T.Plane(new T.Vector3(0, 0, 1), -0.1)
    this.renderer.shadowMap.enabled = true
    this.renderer.shadowMap.type = T.PCFShadowMap
    this.scene.background = new T.Color(0x0a1327)
    this.scene.add(new T.HemisphereLight(0xffffff, 0xbcc6fa, 1.63))
    let light = new T.DirectionalLight(0xfff8e9, 1.88)
    this.sun = light
    light.castShadow = true
    light.shadow.mapSize.set(1024, 1024)
    light.shadow.bias = -0.0003
    this.scene.add(light.target)
    this.scene.add(light)
    this.batches = {}
    this.textures = new Map()
    this.labels = []
    this.flat = new T.PlaneGeometry()
    const prism = (sides) => new T.CylinderGeometry(0.5, 0.5, 1, sides).rotateX(Math.PI / 2)
    this.shapes = {
      tile: new RoundedBoxGeometry(1, 1, 1, 2, 0.12),
      block: new T.BoxGeometry(),
      disk: prism(24),
      ball: new T.SphereGeometry(0.5, 20, 14),
      hex: prism(6),
      triangle: prism(3),
    }
    this.shapes.rim = this.shapes.tile
    this.shapes.floor = this.shapes.block
  }
  resize(width, height, recording) {
    let scale = Math.min(2, window.devicePixelRatio || 1)
    const x = recording ? 1920 : Math.round(width * scale),
      y = recording ? 1080 : Math.round(height * scale)
    const el = this.renderer.domElement
    if (x > 0 && y > 0 && (el.width !== x || el.height !== y)) this.renderer.setSize(x, y, false)
  }
  // Match pointer input to the tilted board, independent of the backing resolution.
  point(u, v) {
    this.ray.setFromCamera(new T.Vector2(2 * u - 1, 1 - 2 * v), this.camera)
    const p = this.ray.ray.intersectPlane(this.surface, new T.Vector3())
    return p ? [p.x, -p.y] : null
  }
  begin(w, h, bg = 0x152743, id = '') {
    this.used = 0
    for (const b of Object.values(this.batches)) b.count = 0
    if (this.model) this.model.visible = false
    const { width, height } = this.renderer.domElement
    const key = [id, w, h, width, height, ...Object.values(this.viewState)].join('/')
    const cube = id === 'rubiks-3d'
    if (this.view !== key) {
      this.view = key
      const span = Math.max(w, h),
        aspect = width / height
      const center = new T.Vector3(w / 2, -h / 2, 0)
      frameCamera(this.camera, this.viewState, w, h, aspect, cube)
      this.sun.position.set(-span * 0.55, span * 0.73, span * 1.25).add(center)
      this.sun.target.position.copy(center)
      const r = span * 0.8
      Object.assign(this.sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, far: span * 3 })
      this.sun.shadow.camera.updateProjectionMatrix()
      this.sun.shadow.normalBias = span * 0.00045
      // Keep scrolling scenery inside its diorama.
      const landscape = id === 'genetic-car' || id === 'flappybird'
      this.material.clippingPlanes = landscape
        ? [
            new T.Plane(new T.Vector3(1, 0, 0), 0),
            new T.Plane(new T.Vector3(-1, 0, 0), w),
            new T.Plane(new T.Vector3(0, -1, 0), 0),
            new T.Plane(new T.Vector3(0, 1, 0), h),
          ]
        : []
      this.surface.constant = id.startsWith('chess') ? -0.45 : -0.1
      this.floor = landscape ? -1.12 : id === 'solitaire' || id === 'klondike' ? -0.56 : -0.14
    }
    if (!cube) {
      const rim = Math.min(w, h) * 0.018,
        depth = rim * 2
      this.shape(
        'rim',
        w / 2,
        h / 2,
        w + 2 * rim,
        h + 2 * rim,
        0x5079a4,
        this.floor - depth - 0.045,
        depth * 1.7,
      )
      this.shape('floor', w / 2, h / 2, w, h, bg, this.floor - depth / 2, depth)
    }
  }
  shape(kind, x, y, w, h, color, z = 0, depth = 0.16, angle = 0) {
    if (w <= 0 || h <= 0) return
    let b = this.batches[kind]
    if (!b || b.count === b.instanceMatrix.count) {
      let next = new T.InstancedMesh(
        this.shapes[kind],
        ['floor', 'rim'].includes(kind) ? this.baseMaterial : this.material,
        b ? b.count * 2 : 128,
      )
      next.count = b?.count || 0
      next.frustumCulled = false
      next.castShadow = next.receiveShadow = true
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
  wall(x, y, u, v, width, c) {
    this.shape(
      'block',
      (x + u) / 2,
      (y + v) / 2,
      Math.hypot(v - y, u - x) + 0.02,
      width,
      c,
      0.09,
      0.46,
      Math.atan2(v - y, u - x),
    )
  }
  line(x, y, u, v, width, c, z = 0.2) {
    this.box((x + u) / 2, (y + v) / 2, Math.hypot(v - y, u - x) + 0.01, width, c, z, Math.atan2(v - y, u - x))
  }
  text(value, x, y, size, color = C.white, z = 0.15, max = Infinity) {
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
      group.traverse((o) => {
        if (o.isMesh) o.castShadow = o.receiveShadow = true
      })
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
