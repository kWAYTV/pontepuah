/** The playable square, in metres around A Peregrina: x grows east, z grows south. */
export const HALF_SIZE = 2500
export const TILE_SIZE = 250
export const TILES_PER_SIDE = (HALF_SIZE * 2) / TILE_SIZE

/** Distance between terrain samples, in metres. */
export const HEIGHT_STEP = 5
export const HEIGHTS_PER_SIDE = TILE_SIZE / HEIGHT_STEP + 1

/** Coordinates are stored as whole decimetres. */
export const UNITS_PER_METRE = 10

/** Mean level of the ría and the tidal Lérez, in metres. */
export const WATER_LEVEL = 0.4

export function tileIndex(metres: number): number {
  return Math.floor((metres + HALF_SIZE) / TILE_SIZE)
}

export function tileOrigin(index: number): number {
  return index * TILE_SIZE - HALF_SIZE
}

export function isInsideArea(x: number, z: number): boolean {
  return Math.abs(x) < HALF_SIZE && Math.abs(z) < HALF_SIZE
}
