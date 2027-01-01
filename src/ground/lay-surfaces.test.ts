import { expect, test } from 'vitest'
import { SURFACE_KINDS } from '../../city-format/city.ts'
import type { LandArea } from '../city/land.ts'
import { decodeStreets } from '../streets/street.ts'
import { laySurfaces } from './lay-surfaces.ts'

const CELLS = 250
const [street] = decodeStreets({
  names: ['Rúa da Oliva'],
  crossings: [],
  streets: [{ from: 0, to: 1, kind: 'residential', width: 60, name: 0, surface: 'sett', sidewalks: [20, 20], sidewalkSurface: 'slabs', path: [0, 1000, 2500, 0] }],
})
const at = (plan: Uint8Array, x: number, z: number) => plan.subarray((z * CELLS + x) * 4, (z * CELLS + x) * 4 + 3)

test('a street lays its roadway and its pavement along itself', () => {
  const [walking, roadway, direction] = at(laySurfaces([street], [], 0, 0, CELLS), 100, 100)
  expect(SURFACE_KINDS[walking]).toBe('slabs')
  expect(SURFACE_KINDS[roadway]).toBe('sett')
  expect(direction).toBe(0)
})

test('a square is laid with its own surface, and nothing changes beyond it', () => {
  const points = Float32Array.of(10, 10, 40, 10, 40, 40, 10, 40)
  const square = { kind: 'plaza' as const, points, surface: 'wood' as const, path: {} as Path2D, bounds: { minX: 10, minZ: 10, maxX: 40, maxZ: 40 } }
  const plan = laySurfaces([street], [square], 0, 0, CELLS)
  expect(SURFACE_KINDS[at(plan, 20, 20)[0]]).toBe('wood')
  expect(at(plan, 60, 20)[0]).toBe(0)
})

test('the ground around homes is a yard, and whatever is inside it is not', () => {
  const areaOf = (kind: LandArea['kind'], from: number, to: number): LandArea => ({
    kind, points: Float32Array.of(from, from, to, from, to, to, from, to), path: {} as Path2D, bounds: { minX: from, minZ: from, maxX: to, maxZ: to },
  })
  const plan = laySurfaces([street], [areaOf('urban', 0, 250), areaOf('garden', 40, 60)], 0, 0, CELLS)
  const yardAt = (x: number, z: number) => plan[(z * CELLS + x) * 4 + 3]
  expect(SURFACE_KINDS[yardAt(20, 20) - 1]).toBe('concrete')
  expect(yardAt(50, 50)).toBe(0)
})

test('a footway along a pavement does not change what it is laid with', () => {
  const [footway] = decodeStreets({
    names: [''], crossings: [], streets: [{ from: 2, to: 3, kind: 'footway', width: 20, name: 0, surface: 'tiles', path: [0, 1040, 2500, 0] }],
  })
  expect(SURFACE_KINDS[at(laySurfaces([footway, street], [], 0, 0, CELLS), 100, 104)[0]]).toBe('slabs')
})
