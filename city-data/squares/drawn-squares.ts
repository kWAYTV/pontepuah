import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { LandKind, SurfaceKind } from '../../city-format/city.ts'
import type { FurniturePiece } from '../furniture/surveyed-furniture.ts'
import { byArea, type LandArea } from '../ground/land.ts'
import { area, contains } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Tree } from '../plants/trees.ts'

type Pair = [x: number, z: number]

/** A square traced from the aerial photo, where the map only knows its outline and the laser missed its trees. */
export interface DrawnSquare {
  outline: Point[]
  land: LandArea[]
  /** Where the survey measured the bottom of a ramp instead of the ground beside it. The ramps are models. */
  pits: Point[][]
  /** Where only the drawn trees stand. It reaches the houses around, whose walls look like tall trees to the laser. */
  planted: Point[]
  trees: Tree[]
  benches: FurniturePiece[]
}

interface SquareFile {
  outline: Pair[]
  land: { kind: LandKind; surface?: SurfaceKind; ring: Pair[] }[]
  pits: Pair[][]
  planted: Pair[]
  trees: [...Pair, height: number][]
  /** Where each bench looks is in degrees: 0 is east and 90 is south. */
  benches: [...Pair, heading: number][]
}

const SQUARES = ['praza-de-barcelos']

export async function readDrawnSquares(): Promise<DrawnSquare[]> {
  return Promise.all(SQUARES.map(async (name) => parseSquare(JSON.parse(await readFile(join(import.meta.dirname, `${name}.json`), 'utf8')))))
}

export function parseSquare({ outline, land, pits, planted, trees, benches }: SquareFile): DrawnSquare {
  return {
    outline: outline.map(toPoint),
    land: land.map((piece) => ({ ...piece, ring: piece.ring.map(toPoint) })),
    pits: pits.map((ring) => ring.map(toPoint)),
    planted: planted.map(toPoint),
    trees: trees.map(([x, z, height]) => ({ x, z, height, kind: 'broadleaf' })),
    benches: benches.map(([x, z, heading]) => ({ x, z, heading: (heading * Math.PI) / 180, kind: 'bench' })),
  }
}

/** Lays the ground over the pits, between the heights at their corners. */
export function fillPits(groundAt: (point: Point) => number, squares: DrawnSquare[]): (point: Point) => number {
  const pits = squares.flatMap(({ pits }) => pits).map((ring) => ({ ring, corners: ring.map((corner) => ({ ...corner, height: groundAt(corner) })) }))
  return (point) => {
    const pit = pits.find(({ ring }) => contains(ring, point))
    if (!pit) return groundAt(point)
    const weights = pit.corners.map(({ x, z }) => 1 / ((x - point.x) ** 2 + (z - point.z) ** 2 + 0.01))
    const total = weights.reduce((sum, weight) => sum + weight, 0)
    return pit.corners.reduce((sum, { height }, i) => sum + height * weights[i], 0) / total
  }
}

/** Drawn lawns, courts and paving take the place of whatever the map has in the square. */
export function redrawLand(land: LandArea[], squares: DrawnSquare[]): LandArea[] {
  const isRedrawn = ({ ring }: LandArea) => squares.some(({ outline }) => area(ring) <= area(outline) * 1.01 && contains(outline, middleOf(ring)))
  return [...land.filter((piece) => !isRedrawn(piece)), ...squares.flatMap((square) => square.land)].sort(byArea)
}

export function replantSquares(trees: Tree[], squares: DrawnSquare[]): Tree[] {
  return [...trees.filter((tree) => !squares.some(({ planted }) => contains(planted, tree))), ...squares.flatMap((square) => square.trees)]
}

function middleOf(ring: Point[]): Point {
  return {
    x: ring.reduce((sum, { x }) => sum + x, 0) / ring.length,
    z: ring.reduce((sum, { z }) => sum + z, 0) / ring.length,
  }
}

function toPoint([x, z]: Pair): Point {
  return { x, z }
}
