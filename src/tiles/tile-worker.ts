import { TILE_SIZE, tileOrigin } from '../../city-format/area.ts'
import { BarrierMesh } from '../barriers/barrier-mesh.ts'
import { buildBarriers } from '../barriers/build-barriers.ts'
import { buildBuildings } from '../buildings/build-buildings.ts'
import { buildGround } from '../ground/ground-geometry.ts'
import { decodeHeights } from '../ground/height-patch.ts'
import { paintLand } from '../ground/paint-land.ts'
import { laySurfaces } from '../ground/lay-surfaces.ts'
import { paintSurfaces } from '../ground/paint-surfaces.ts'
import { placeParkedCars } from '../parking/placed-cars.ts'
import { buildShops } from '../shops/build-shops.ts'
import { paintSigns } from '../shops/paint-signs.ts'
import { readShops } from '../shops/shop.ts'
import { railBridge, wallsOfRails } from '../streets/bridge-rails.ts'
import { buildBridges } from '../streets/build-bridges.ts'
import { decodeCrossings } from '../streets/crossings.ts'
import { placeFurniture } from '../streets/place-furniture.ts'
import { decodeStreets, type Street } from '../streets/street.ts'
import { placeTrees } from '../trees/tree-placement.ts'
import { readLand, readStreets, readTile } from '../city/city-files.ts'
import { decodeLand } from '../city/land.ts'
import { buffersOf } from '../geometry/mesh-data.ts'
import type { Bounds } from '../geometry/spatial-grid.ts'
import type { TileParts, TileReply, TileRequest } from './tile-message.ts'

/** Of the surface texture, for each cell of the surface plan. */
const PIXELS_PER_CELL = 2

/** Builds everything a tile needs away from the main thread, so the game never stutters while loading. */
const city = Promise.all([readStreets(), readLand()]).then(([streets, land]) => {
  const areas = decodeLand(land)
  return {
    streets: decodeStreets(streets),
    crossings: decodeCrossings(streets.crossings),
    areas,
  }
})

self.onmessage = async ({ data }: MessageEvent<TileRequest>) => {
  try {
    const parts = await buildTile(data)
    reply({ parts }, transferablesOf(parts))
  } catch (error) {
    console.error(error)
    reply({ failed: data }, [])
  }
}

async function buildTile({ column, row, surfacePixels }: TileRequest): Promise<TileParts> {
  const [{ streets, crossings, areas }, file] = await Promise.all([city, readTile(column, row)])
  const left = tileOrigin(column)
  const top = tileOrigin(row)
  const heights = decodeHeights(file.heights)
  const nearby = streets.filter(({ bounds }) => touchesTile(bounds, left, top))
  const land = areas.filter(({ bounds }) => touchesTile(bounds, left, top))
  const trim = new BarrierMesh()
  const buildings = buildBuildings(file.buildings, heights, trim)
  const barrierWalls = buildBarriers(file.barriers, heights, trim)
  const shops = readShops(file.shopfronts, heights)
  const { picture, areas: signAreas } = paintSigns(shops)
  const railedBridges = nearby
    .filter((street) => street.deck && startsInTile(street, left, top))
    .map((bridge) => ({ bridge, rails: railBridge(bridge) }))
  const bridges = buildBridges(railedBridges, left, top, trim)
  const railWalls = railedBridges.flatMap(({ bridge, rails }) => wallsOfRails(rails, bridge, left, top))
  return {
    column,
    row,
    heights,
    ground: buildGround(heights),
    land: paintLand(land, left, top),
    surfaces: paintSurfaces(nearby, land, crossings, left, top, surfacePixels),
    surfacePlan: laySurfaces(nearby, land, left, top, surfacePixels / PIXELS_PER_CELL),
    buildings: buildings.mesh,
    barriers: trim.toMeshData(),
    shops: buildShops(shops, signAreas),
    signs: picture,
    walls: Float32Array.from([...buildings.walls, ...barrierWalls, ...bridges.walls, ...railWalls]),
    bridges: bridges.mesh,
    trees: placeTrees(file.trees, heights),
    furniture: placeFurniture(file.furniture, heights),
    parked: placeParkedCars(file.parked, heights),
  }
}

function touchesTile({ minX, minZ, maxX, maxZ }: Bounds, left: number, top: number): boolean {
  return maxX > left && minX < left + TILE_SIZE && maxZ > top && minZ < top + TILE_SIZE
}

function startsInTile({ path }: Street, left: number, top: number): boolean {
  return path[0] >= left && path[0] < left + TILE_SIZE && path[1] >= top && path[1] < top + TILE_SIZE
}

function transferablesOf({ heights, walls, land, surfaces, surfacePlan, ground, buildings, barriers, shops, signs, bridges, trees, furniture, parked }: TileParts) {
  return [
    ...[heights, walls, surfacePlan, ...Object.values(trees), ...Object.values(furniture), parked].map((array) => array.buffer),
    ...[ground, buildings, barriers, shops, bridges].flatMap(buffersOf),
    land,
    surfaces,
    signs,
  ] as Transferable[]
}

function reply(message: TileReply, transfer: Transferable[]) {
  self.postMessage(message, { transfer })
}
