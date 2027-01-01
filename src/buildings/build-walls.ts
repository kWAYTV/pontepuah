import type { BarrierMesh, Foot } from '../barriers/barrier-mesh.ts'
import type { Path } from '../geometry/path.ts'
import type { BuildingMesh, FloorShape, Surface } from './building-mesh.ts'
import { decorateFloor } from './decorate-floor.ts'
import { decorateTop } from './decorate-top.ts'
import type { FacadePlan } from './facade-plan.ts'

export interface WallShape {
  ring: Path
  isCourtyard: boolean
  /** Walls that stand against another building. */
  blind: ReadonlySet<number>
  /** Walls over a street or a venue, which start at `lintel`, above the floors that are open. */
  passages: ReadonlySet<number>
  openFloors: number
  lintel: number
  foot: number
  base: number
  top: number
}

export interface WallSide {
  a: Foot
  b: Foot
  length: number
  /** Points out of the building. */
  normal: [x: number, z: number]
}

type Side = WallSide & { isBlind: boolean; isPassage: boolean }

const SHORTEST_WITH_WINDOWS = 1.8

/** `trim` collects what sticks out of the walls: balconies, eaves and railings. */
export function buildWalls(mesh: BuildingMesh, trim: BarrierMesh, shape: WallShape, plan: FacadePlan, surface: Surface) {
  const sides = sidesOf(shape)
  const widest = Math.max(...sides.filter(({ isBlind }) => !isBlind).map(({ length }) => length), 0)
  const bay = plan.bays && widest > 0 ? Math.min(Math.max(widest / plan.bays, 1.5), 6) : plan.bay
  const floorHeight = (shape.top - shape.base) / plan.floors.length
  for (const { isBlind, isPassage, ...side } of sides) {
    const bays = side.length < SHORTEST_WITH_WINDOWS ? 0 : Math.max(Math.round(side.length / bay), 1)
    const hasWindows = !isBlind && bays > 0
    const bottomFloor = isPassage ? shape.openFloors : 0
    const start = isPassage ? shape.lintel : shape.base
    if (!isPassage && shape.foot < shape.base) {
      const foundation: FloorShape = { kind: 'blank', number: 0, bayWidth: side.length, height: shape.base - shape.foot }
      floorQuad(mesh, side, shape.foot, foundation, 1, surface)
    }
    if (!hasWindows || bottomFloor >= plan.floors.length) {
      floorQuad(mesh, side, start, { kind: 'blank', number: 1, bayWidth: side.length, height: shape.top - start }, 1, surface)
      continue
    }
    plan.floors.forEach((kind, number) => {
      if (number < bottomFloor) return
      const isPlainCourtyard = shape.isCourtyard && number > 0
      const floor: FloorShape = {
        kind: isPlainCourtyard ? 'windows' : kind,
        number,
        bayWidth: side.length / bays,
        height: floorHeight,
      }
      const bottom = shape.base + number * floorHeight
      floorQuad(mesh, side, bottom, floor, bays, surface)
      if (!shape.isCourtyard) decorateFloor(mesh, trim, side, bottom, floor, bays, surface)
    })
    if (!shape.isCourtyard) decorateTop(trim, side, shape.top, plan, surface)
  }
}

function floorQuad(mesh: BuildingMesh, { a, b, normal }: WallSide, bottom: number, floor: FloorShape, bays: number, surface: Surface) {
  const top = bottom + floor.height
  mesh.quad(
    [
      { position: [a.x, bottom, a.z], bay: [0, 0] },
      { position: [b.x, bottom, b.z], bay: [bays, 0] },
      { position: [b.x, top, b.z], bay: [bays, 1] },
      { position: [a.x, top, a.z], bay: [0, 1] },
    ],
    [normal[0], 0, normal[1]],
    surface,
    floor,
  )
}

function sidesOf({ ring, isCourtyard, blind, passages }: WallShape): Side[] {
  const clockwise = signedArea(ring) < 0
  const isForward = clockwise !== isCourtyard
  const count = ring.length / 2
  const sides: Side[] = []
  for (let i = 0; i < count; i++) {
    const next = (i + 1) % count
    const [from, to] = isForward ? [i, next] : [next, i]
    const a = { x: ring[from * 2], y: 0, z: ring[from * 2 + 1] }
    const b = { x: ring[to * 2], y: 0, z: ring[to * 2 + 1] }
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    if (length < 0.05) continue
    sides.push({ a, b, length, normal: [-(b.z - a.z) / length, (b.x - a.x) / length], isBlind: blind.has(i), isPassage: passages.has(i) })
  }
  return sides
}

function signedArea(ring: Path): number {
  let twice = 0
  for (let i = 0, j = ring.length - 2; i < ring.length; j = i, i += 2) {
    twice += ring[j] * ring[i + 1] - ring[i] * ring[j + 1]
  }
  return twice / 2
}
