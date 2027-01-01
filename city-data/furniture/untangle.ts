import type { FurnitureKind } from '../../city-format/city.ts'
import type { Point } from '../geography/projection.ts'
import type { Monument } from '../landmarks/monuments.ts'
import type { ParkedCar } from '../parking/parked-cars.ts'
import type { Tree } from '../plants/trees.ts'
import type { FurniturePiece } from './surveyed-furniture.ts'

const CELL = 5
const CAR = 2
const PIECE = 0.7
const TRUNK = 0.5
/** Clear ground around a monument, so that tables and parasols don't hide it. */
const VIEW = 3.5
/** Metres around the middle of each piece where nothing else fits. */
const ROOM: Partial<Record<FurnitureKind, number>> = {
  'bus-stop': 2.3, parasol: 1.7, 'cafe-table': 1.1, fountain: 1.7, recycling: 1.5, bench: 1.1, 'bike-rack': 1.3, horreo: 3,
}
/** Whoever puts these out looks for a place without trees. Everything else was there, and the survey missed the trunk. */
const MOVABLE = new Set<FurnitureKind>(['cafe-table', 'parasol'])

interface Untangled {
  trees: Tree[]
  furniture: FurniturePiece[]
  parked: ParkedCar[]
}

/** Each thing comes from a different source, so some would stand inside others. */
export function untangle(trees: Tree[], furniture: FurniturePiece[], parked: ParkedCar[], monuments: Monument[]): Untangled {
  const isClear = (point: Point, room: number) => monuments.every((monument) => distance(monument, point) > monument.radius + room)
  const pieces = withoutRepeated(furniture).filter((piece) => isClear(piece, MOVABLE.has(piece.kind) ? VIEW : roomOf(piece) / 2))
  const fixed = near(pieces.filter(({ kind }) => !MOVABLE.has(kind)))
  const standing = trees.filter((tree) => isClear(tree, TRUNK) && !fixed(tree).some((piece) => distance(tree, piece) < roomOf(piece)))
  const trunks = near(standing)
  return {
    trees: standing,
    furniture: pieces.filter((piece) => !MOVABLE.has(piece.kind) || !trunks(piece).some((tree) => distance(tree, piece) < roomOf(piece))),
    parked: parked.filter((car) => isClear(car, CAR) && !trunks(car).some((tree) => distance(tree, car) < CAR)),
  }
}

/** The map sometimes has one piece twice. */
function withoutRepeated(furniture: FurniturePiece[]): FurniturePiece[] {
  const around = near(furniture)
  const order = new Map(furniture.map((piece, i) => [piece, i]))
  return furniture.filter((piece, i) => MOVABLE.has(piece.kind) || !around(piece).some((other) => other.kind === piece.kind && order.get(other)! < i && distance(piece, other) < roomOf(piece)))
}

function roomOf({ kind }: FurniturePiece): number {
  return ROOM[kind] ?? PIECE
}

function near<T extends Point>(things: T[]): (point: Point) => T[] {
  const cells = Map.groupBy(things, ({ x, z }) => `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`)
  return ({ x, z }) => [-CELL, 0, CELL].flatMap((dx) => [-CELL, 0, CELL].flatMap((dz) => cells.get(`${Math.floor((x + dx) / CELL)},${Math.floor((z + dz) / CELL)}`) ?? []))
}

function distance(a: Point, b: Point): number {
  return Math.hypot(a.x - b.x, a.z - b.z)
}
