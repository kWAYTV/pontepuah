import {
  HEIGHTS_PER_SIDE,
  TILES_PER_SIDE,
  tileIndex,
  tileOrigin,
} from '../../city-format/area.ts'
import type { TileFile } from '../../city-format/city.ts'
import { toSteps } from '../../city-format/steps.ts'
import type { Barrier } from '../barriers/barriers.ts'
import type { Building } from '../buildings/buildings.ts'
import type { Shopfront } from '../shops/shopfronts.ts'
import type { FurniturePiece } from '../furniture/surveyed-furniture.ts'
import type { ParkedCar } from '../parking/parked-cars.ts'
import type { Tree } from '../plants/trees.ts'
import { densify } from '../geography/densify.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import type { Point } from '../geography/projection.ts'
import { encodePath, toUnits } from './encode.ts'

const LONGEST_BARRIER_STEP = 8

interface NamedTile {
  column: number
  row: number
  file: TileFile
}

export function tileFiles(terrain: HeightGrid, buildings: Building[], blindWalls: Map<Building, number[]>, barriers: Barrier[], shopfronts: Shopfront[], trees: Tree[], furniture: FurniturePiece[], parked: ParkedCar[]): NamedTile[] {
  const buildingsByTile = groupByTile(buildings, ({ center }) => center)
  const barriersByTile = groupByTile(barriers.flatMap(cutAtTiles), ({ points }) => middle(points[0], points[1]))
  const shopfrontsByTile = groupByTile(shopfronts, (shopfront) => shopfront)
  const treesByTile = groupByTile(trees, (tree) => tree)
  const furnitureByTile = groupByTile(furniture, (piece) => piece)
  const parkedByTile = groupByTile(parked, (car) => car)
  const tiles: NamedTile[] = []
  for (let row = 0; row < TILES_PER_SIDE; row++) {
    for (let column = 0; column < TILES_PER_SIDE; column++) {
      const key = `${column}-${row}`
      const origin = { x: tileOrigin(column), z: tileOrigin(row) }
      tiles.push({
        column,
        row,
        file: {
          heights: tileHeights(terrain, column, row),
          buildings: (buildingsByTile.get(key) ?? []).map((building) => ({
            style: building.style,
            floors: building.floors,
            height: toUnits(building.height),
            wall: building.wall,
            roof: building.roof,
            facade: building.facade,
            ...(building.tiled && { tiled: 1 as const }),
            ...(blindWalls.get(building)!.length > 0 && { blind: blindWalls.get(building) }),
            ...(building.passages && { passages: building.passages }),
            rings: building.rings.map((ring) => encodePath(ring, origin)),
          })),
          barriers: (barriersByTile.get(key) ?? []).map(({ kind, height, points }) => ({
            kind,
            height: toUnits(height),
            path: encodePath(points, origin),
          })),
          shopfronts: (shopfrontsByTile.get(key) ?? []).map(({ name, trade, x, z, heading, width, background, letters }) => ({
            name,
            trade,
            background,
            letters,
            x: toUnits(x - origin.x),
            z: toUnits(z - origin.z),
            heading: Math.round((heading * 180) / Math.PI),
            width: toUnits(width),
          })),
          trees: tileTrees(treesByTile.get(key) ?? [], origin),
          furniture: placesByKind(furnitureByTile.get(key) ?? [], origin),
          parked: placesByKind(parkedByTile.get(key) ?? [], origin),
        },
      })
    }
  }
  return tiles
}

/** Barriers can be long, and a tile only knows the height of its own ground. */
function cutAtTiles({ points, ...barrier }: Barrier): Barrier[] {
  const pieces: Barrier[] = []
  let lastTile = ''
  const dense = densify(points, LONGEST_BARRIER_STEP)
  for (let i = 1; i < dense.length; i++) {
    const { x, z } = middle(dense[i - 1], dense[i])
    const tile = `${tileIndex(x)}-${tileIndex(z)}`
    if (tile === lastTile) pieces.at(-1)!.points.push(dense[i])
    else pieces.push({ ...barrier, points: [dense[i - 1], dense[i]] })
    lastTile = tile
  }
  return pieces
}

function middle(a: Point, b: Point): Point {
  return { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2 }
}

function tileHeights(terrain: HeightGrid, column: number, row: number): number[] {
  const cells = HEIGHTS_PER_SIDE - 1
  const heights: number[] = []
  for (let r = 0; r < HEIGHTS_PER_SIDE; r++) {
    for (let c = 0; c < HEIGHTS_PER_SIDE; c++) {
      heights.push(toUnits(terrain.sample(column * cells + c, row * cells + r)))
    }
  }
  return toSteps(heights, 1)
}

function tileTrees(trees: Tree[], origin: Point): TileFile['trees'] {
  const file: TileFile['trees'] = {}
  for (const { kind, x, z, height } of trees) {
    file[kind] ??= []
    file[kind].push(toUnits(x - origin.x), toUnits(z - origin.z), toUnits(height))
  }
  return file
}

function placesByKind<Kind extends string>(pieces: (Point & { kind: Kind; heading: number })[], origin: Point): Partial<Record<Kind, number[]>> {
  const file: Partial<Record<Kind, number[]>> = {}
  for (const piece of pieces) (file[piece.kind] ??= []).push(...encodePlace(piece, origin))
  return file
}

function encodePlace({ x, z, heading }: Point & { heading: number }, origin: Point): number[] {
  return [toUnits(x - origin.x), toUnits(z - origin.z), Math.round((heading * 180) / Math.PI)]
}

function groupByTile<T>(items: T[], positionOf: (item: T) => Point): Map<string, T[]> {
  return Map.groupBy(items, (item) => {
    const { x, z } = positionOf(item)
    return `${tileIndex(x)}-${tileIndex(z)}`
  })
}
