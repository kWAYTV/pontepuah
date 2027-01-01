import { expect, test } from 'vitest'
import { HEIGHTS_PER_SIDE } from '../../city-format/area.ts'
import { toSteps } from '../../city-format/steps.ts'
import { BarrierMesh } from '../barriers/barrier-mesh.ts'
import { buildBuildings } from './build-buildings.ts'

const flatGround = new Float32Array(HEIGHTS_PER_SIDE ** 2).fill(12)
const square = [100, 100, 200, 100, 200, 200, 100, 200]

function build(ring: number[], floors = 2) {
  return buildBuildings([{ style: 'house', floors, height: floors * 30, roof: 'c86', tiled: 1, rings: [toSteps(ring, 2)] }], flatGround, new BarrierMesh())
}

function facesPointOutwards(ring: number[]) {
  const { mesh } = build(ring)
  const positions = mesh.vertices.position.array
  const normals = mesh.vertices.normal.array
  for (let i = 0; i < mesh.index.length; i += 3) {
    const [a, b, c] = [...mesh.index.slice(i, i + 3)].map((v) => [...positions.slice(v * 3, v * 3 + 3)])
    const u = b.map((value, k) => value - a[k])
    const v = c.map((value, k) => value - a[k])
    const cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    const normal = normals.slice(mesh.index[i] * 4, mesh.index[i] * 4 + 3)
    expect(cross[0] * normal[0] + cross[1] * normal[1] + cross[2] * normal[2]).toBeGreaterThan(0)
    const outward = (a[0] + b[0] + c[0] - 45) * normal[0] + (a[2] + b[2] + c[2] - 45) * normal[2]
    expect(outward).toBeGreaterThanOrEqual(-1)
  }
}

test('walls and roofs face outwards whichever way the ring runs', () => {
  facesPointOutwards(square)
  facesPointOutwards([100, 100, 100, 200, 200, 200, 200, 100])
  facesPointOutwards([100, 100, 200, 100, 220, 150, 200, 200, 100, 200])
})

test('walls stand on the ground and reach the roof', () => {
  const { walls } = build(square)
  expect(walls.length).toBe(4 * 6)
  expect(walls[4]).toBeCloseTo(18)
})
