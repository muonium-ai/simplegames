import test from 'node:test'
import assert from 'node:assert/strict'
import { OrthographicCamera, Vector3 } from 'three'
import { defaultView, frameCamera } from '../src/camera.js'
import { Stage } from '../src/stage.js'
import { Raycaster, Plane } from 'three'

test('Orbit travels all the way around the board and tilt can cross overhead', () => {
  const camera = new OrthographicCamera(-1, 1, 1, -1, 0.1, 180)
  for (const [orbit, tilt, x, y, z] of [
    [0, 90, 0, -1, 0],
    [90, 90, 1, 0, 0],
    [180, 90, 0, 1, 0],
    [-90, 90, -1, 0, 0],
    [0, 0, 0, 0, 1],
    [0, 180, 0, 0, -1],
  ]) {
    frameCamera(camera, { ...defaultView, orbit, tilt }, 12, 8, 16 / 9, false)
    const position = camera.position
      .clone()
      .sub(new Vector3(6, -4, 0))
      .normalize()
    assert.ok(position.distanceTo(new Vector3(x, y, z)) < 1e-8)
  }
})

test('Rotated, panned and zoomed boards pick the original tile', () => {
  const stage = {
    camera: new OrthographicCamera(-1, 1, 1, -1, 0.1, 180),
    ray: new Raycaster(),
    surface: new Plane(new Vector3(0, 0, 1), -0.1),
  }
  for (const orbit of [-155, 0, 45, 120])
    for (const aspect of [0.6, 1, 16 / 9]) {
      frameCamera(
        stage.camera,
        { ...defaultView, tilt: 44, orbit, zoom: 135, roll: 21, x: 0.1, y: -0.05 },
        12,
        8,
        aspect,
        false,
      )
      const p = new Vector3(7.5, -3.5, 0.1).project(stage.camera)
      const [x, y] = Stage.prototype.point.call(stage, (1 + p.x) / 2, (1 - p.y) / 2)
      assert.ok(Math.hypot(x - 7.5, y - 3.5) < 1e-8)
    }
})
