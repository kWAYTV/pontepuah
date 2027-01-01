/** x1, z1, x2, z2 and the heights of the top and the foot of each wall. */
export type WallSegments = Float32Array

export const NUMBERS_PER_WALL = 6

export function addWallSegment(walls: number[], ends: [ax: number, az: number, bx: number, bz: number], top: number, foot: number) {
  walls.push(...ends, top, foot)
}
