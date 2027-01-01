import { TILE_SIZE } from '../../city-format/area.ts'
import { SURFACE_KINDS, type SurfaceKind } from '../../city-format/city.ts'
import type { LandArea } from '../city/land.ts'
import type { Path } from '../geometry/path.ts'
import { isShared, type Street } from '../streets/street.ts'
import { YARDS } from './paint-yards.ts'

/** Four numbers per cell: the surface for walking, the surface of the roadway, which way its pieces are laid, and the surface of a yard, counted from 1. */
export type SurfacePlan = Uint8Array<ArrayBuffer>

const NUMBERS_PER_CELL = 4
const [WALKING, ROADWAY, DIRECTION, YARD] = [0, 1, 2, 3]
/** Surfaces go on past their street, so the edges are always the ones that are painted, and yards are laid like it. */
const MARGIN = 9
/** Every roadway keeps this much past its edge, where the kerb is drawn. */
const KERB = 1

/** Decides what every spot of a tile is laid with: whatever belongs to the closest street, or to the square or yard it is in. */
export function laySurfaces(streets: Street[], land: LandArea[], left: number, top: number, cells: number): SurfacePlan {
  const plan = new Uint8Array(cells * cells * NUMBERS_PER_CELL)
  const scale = cells / TILE_SIZE
  const closest = new Float32Array(cells * cells).fill(Infinity)
  const isPavement = new Uint8Array(cells * cells)
  const onGround = streets.filter(({ deck }) => !deck)
  // Footways along a pavement are part of it, so streets with pavements go first and keep them.
  const laid = [...onGround.filter((street) => !isShared(street)), ...onGround.filter(isShared)]
  for (const street of laid) {
    const walking = codeOf(isShared(street) ? street.surface : street.sidewalkSurface)
    const roadway = codeOf(street.surface)
    const half = street.width / 2
    const reach = half + Math.max(street.sidewalks.left, street.sidewalks.right) + MARGIN
    for (let i = 2; i < street.path.length; i += 2) {
      const segment = street.path.subarray(i - 2, i + 2)
      const direction = directionOf(segment)
      eachCellNear(segment, reach, left, top, cells, (cell, distance) => {
        if (distance - half >= closest[cell] || (isShared(street) && isPavement[cell])) return
        closest[cell] = distance - half
        isPavement[cell] = !isShared(street) && distance - half < Math.max(street.sidewalks.left, street.sidewalks.right, KERB) ? 1 : 0
        plan.set([walking, roadway, direction], cell * NUMBERS_PER_CELL)
      })
    }
  }
  for (const { kind, points } of land) {
    if (kind === 'stream') continue
    const yard = YARDS[kind]
    eachCellInside(points, left, top, cells, (cell) => {
      plan[cell * NUMBERS_PER_CELL + YARD] = yard ? codeOf(yard) + 1 : 0
    })
  }
  for (const { points, surface } of land.filter(({ kind }) => kind === 'plaza')) {
    const walking = codeOf(surface ?? 'slabs')
    const direction = directionOf(longestSide(points))
    eachCellInside(points, left, top, cells, (cell) => {
      if (isPavement[cell]) return
      plan[cell * NUMBERS_PER_CELL + WALKING] = walking
      // Streets with their own kerb keep their direction across a square.
      if (closest[cell] > 0) plan[cell * NUMBERS_PER_CELL + DIRECTION] = direction
      if (closest[cell] === Infinity) plan[cell * NUMBERS_PER_CELL + ROADWAY] = walking
    })
  }
  return plan

  function eachCellNear([ax, az, bx, bz]: Path, reach: number, left: number, top: number, cells: number, visit: (cell: number, distance: number) => void) {
    const first = (metres: number) => Math.max(Math.floor(metres * scale), 0)
    const last = (metres: number) => Math.min(Math.ceil(metres * scale), cells - 1)
    const [dx, dz] = [bx - ax, bz - az]
    const lengthSquared = dx * dx + dz * dz || 1
    for (let row = first(Math.min(az, bz) - reach - top); row <= last(Math.max(az, bz) + reach - top); row++) {
      const z = top + (row + 0.5) / scale
      for (let column = first(Math.min(ax, bx) - reach - left); column <= last(Math.max(ax, bx) + reach - left); column++) {
        const x = left + (column + 0.5) / scale
        const t = Math.min(Math.max(((x - ax) * dx + (z - az) * dz) / lengthSquared, 0), 1)
        const distance = Math.hypot(ax + dx * t - x, az + dz * t - z)
        if (distance < reach) visit(row * cells + column, distance)
      }
    }
  }

  function eachCellInside(ring: Path, left: number, top: number, cells: number, visit: (cell: number) => void) {
    for (let row = 0; row < cells; row++) {
      const z = top + (row + 0.5) / scale
      const crossings = crossingsAt(ring, z).map((x) => Math.ceil((x - left) * scale - 0.5))
      for (let i = 1; i < crossings.length; i += 2) {
        for (let column = Math.max(crossings[i - 1], 0); column < Math.min(crossings[i], cells); column++) visit(row * cells + column)
      }
    }
  }
}

function codeOf(surface: SurfaceKind): number {
  return SURFACE_KINDS.indexOf(surface)
}

/** A quarter turn in 256 steps: slabs look the same after it. */
function directionOf([ax, az, bx, bz]: Path): number {
  const quarters = Math.atan2(bz - az, bx - ax) / (Math.PI / 2)
  return Math.floor((quarters - Math.floor(quarters)) * 256) % 256
}

function longestSide(ring: Path): Path {
  let longest = ring.subarray(0, 4)
  for (let i = 2; i < ring.length; i += 2) {
    const side = ring.subarray(i - 2, i + 2)
    if (Math.hypot(side[2] - side[0], side[3] - side[1]) > Math.hypot(longest[2] - longest[0], longest[3] - longest[1])) longest = side
  }
  return longest
}

/** Where a line from west to east enters and leaves a ring. */
function crossingsAt(ring: Path, z: number): number[] {
  const found: number[] = []
  for (let i = 0, j = ring.length - 2; i < ring.length; j = i, i += 2) {
    const [ax, az, bx, bz] = [ring[j], ring[j + 1], ring[i], ring[i + 1]]
    if (az > z !== bz > z) found.push(ax + ((bx - ax) * (z - az)) / (bz - az))
  }
  return found.sort((a, b) => a - b)
}
