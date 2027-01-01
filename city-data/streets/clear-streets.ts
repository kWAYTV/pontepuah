import type { BuildingOutline } from '../buildings/building-outlines.ts'
import { WallRoom } from '../buildings/wall-room.ts'
import { densify } from '../geography/densify.ts'
import type { Point } from '../geography/projection.ts'
import { simplify } from '../geography/simplify.ts'
import type { Street } from './streets.ts'

/** Room between the middle of a street and the walls beside it: enough for a car, or for a person. */
const CAR_ROOM = 1.35
const FOOT_ROOM = 0.7
const NARROW = 3
const SPACING = 1
/** How far aside a street can be moved, and in which steps. */
const FARTHEST = 3
const STEP = 0.25
const OFFSETS = Array.from({ length: (FARTHEST / STEP) * 2 + 1 }, (_, i) => i * STEP - FARTHEST)
/** The most steps that a street moves aside in each metre. */
const SHARPEST = 2
/** What a metre of street costs for going through a building, for each missing metre of room, for being moved and for bending. */
const COST = { indoors: 12, tight: 10, moved: 0.1, bent: 1.5 }
/** Metres over which a street bends towards a junction that was moved. */
const BEND = 6
const ROUNDS = 6
/** A junction farther than this inside a building is there on purpose. */
const DEEPEST = 1.6
const PRECISION = 0.08

/**
 * The map and the Cadastre disagree by a metre or so, which leaves narrow streets grazing the walls.
 * Moves streets to where there is room for them. Junctions go first, all by the same rule, so streets stay together.
 */
export function clearStreets(streets: Street[], buildings: Pick<BuildingOutline, 'rings'>[]): Street[] {
  const walls = new WallRoom(buildings, CAR_ROOM + 0.3)
  const onBridge = new Set(streets.filter(({ bridge }) => bridge).flatMap(({ from, to }) => [from, to]))
  const junction = (node: number, point: Point) => (onBridge.has(node) ? point : clearJunction(point, walls))
  return streets.map((street) => {
    if (street.bridge) return street
    const room = street.width < NARROW ? FOOT_ROOM : CAR_ROOM
    const points = bendTo(street.points, junction(street.from, street.points[0]), junction(street.to, street.points.at(-1)!))
    const dense = densify(points, SPACING)
    const isClear = dense.every((point) => !walls.isNear(point) || walls.at(point).distance >= room)
    return { ...street, points: isClear ? points : simplify(clearestLine(dense, room, walls), PRECISION) }
  })
}

function clearJunction(start: Point, walls: WallRoom): Point {
  let point = start
  for (let round = 0; round < ROUNDS; round++) {
    const { distance, isInside, x, z } = walls.at(point)
    const missing = isInside ? CAR_ROOM + distance : CAR_ROOM - distance
    if (missing < 0.02 || distance === 0 || (isInside && distance > DEEPEST)) break
    // Between two walls each push is halved, so the junction settles in the middle.
    const push = ((isInside ? 1 : -1) * missing * (round === 0 ? 1 : 0.5)) / distance
    point = { x: point.x + x * push, z: point.z + z * push }
  }
  return point
}

/** Moves both ends of a path, and what is close to them a little less. */
function bendTo(points: Point[], start: Point, end: Point): Point[] {
  if (start === points[0] && end === points.at(-1)) return points
  const dense = densify(points, SPACING)
  const last = dense.length - 1
  return dense.map((point, i) => {
    const [near, far] = [Math.max(1 - (i * SPACING) / Math.min(BEND, last), 0), Math.max(1 - ((last - i) * SPACING) / Math.min(BEND, last), 0)]
    return {
      x: point.x + (start.x - points[0].x) * near + (end.x - points.at(-1)!.x) * far,
      z: point.z + (start.z - points[0].z) * near + (end.z - points.at(-1)!.z) * far,
    }
  })
}

/** The line beside a path, or on it, with the most room and the fewest bends. Both ends stay. */
function clearestLine(path: Point[], room: number, walls: WallRoom): Point[] {
  const middle = OFFSETS.indexOf(0)
  const aside = path.map((point, i) => {
    const [before, after] = [path[Math.max(i - 1, 0)], path[Math.min(i + 1, path.length - 1)]]
    const length = Math.hypot(after.x - before.x, after.z - before.z) || 1
    const across = { x: -(after.z - before.z) / length, z: (after.x - before.x) / length }
    return (offset: number) => ({ x: point.x + across.x * offset, z: point.z + across.z * offset })
  })
  let costs = OFFSETS.map((_, k) => (k === middle ? 0 : Infinity))
  const cameFrom = aside.slice(1).map((place) => {
    const previous = costs
    const from: number[] = []
    costs = OFFSETS.map((offset, k) => {
      let [best, source] = [Infinity, k]
      for (let j = Math.max(k - SHARPEST, 0); j <= Math.min(k + SHARPEST, OFFSETS.length - 1); j++) {
        const cost = previous[j] + COST.bent * (j - k) ** 2 * STEP
        if (cost < best) [best, source] = [cost, j]
      }
      from.push(source)
      return best === Infinity ? Infinity : best + costOf(walls, place(offset), room) + COST.moved * offset ** 2
    })
    return from
  })
  let k = middle
  const line = [path.at(-1)!]
  for (let i = path.length - 2; i >= 0; i--) {
    k = cameFrom[i][k]
    line.unshift(k === middle ? path[i] : aside[i](OFFSETS[k]))
  }
  return line
}

function costOf(walls: WallRoom, point: Point, room: number): number {
  const { distance, isInside } = walls.at(point)
  return isInside ? COST.indoors : Math.max(room - distance, 0) * COST.tight
}
