import type { Corner, LandmarkRecord } from '../../city-format/city.ts'
import { SpatialGrid } from '../geometry/spatial-grid.ts'

const CELL = 10
/** Points right on the seam between two triangles belong to both. */
const SEAM = 0.001
/** How much higher than someone's feet the next floor can be. */
const STEP = 0.6

interface Floor {
  triangle: Corner[]
  /** Has rooms above or below, instead of solid ground. */
  isStorey: boolean
}

/** The terraces and stairs of the landmarks, which people walk on instead of the ground. */
export class LandmarkFloors {
  private readonly grid = new SpatialGrid<Floor>(CELL)

  constructor(landmarks: LandmarkRecord[]) {
    for (const { floors = [], rooms, y: foot } of landmarks) {
      for (const floor of floors) {
        const triangle = floor.map(([x, z, y]): Corner => [x, z, y + foot])
        const [xs, zs] = [triangle.map(([x]) => x), triangle.map(([, z]) => z)]
        this.grid.add({ triangle, isStorey: rooms !== undefined }, { minX: Math.min(...xs), maxX: Math.max(...xs), minZ: Math.min(...zs), maxZ: Math.max(...zs) })
      }
    }
  }

  /** Height of the floor that holds someone at a point with their feet at `y`. Only storeys can be over their head. */
  heightAt(x: number, z: number, y: number): number | undefined {
    let highest: number | undefined
    let lowestStorey: number | undefined
    for (const { triangle, isStorey } of this.grid.near(x, z, 0)) {
      const height = heightOn(triangle, x, z)
      if (height === undefined) continue
      if (isStorey) lowestStorey = Math.min(height, lowestStorey ?? Infinity)
      if (!isStorey || height <= y + STEP) highest = Math.max(height, highest ?? -Infinity)
    }
    return highest ?? lowestStorey
  }
}

function heightOn([a, b, c]: Corner[], x: number, z: number): number | undefined {
  const area = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
  if (area === 0) return undefined
  const shareA = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (z - c[1])) / area
  const shareB = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (z - c[1])) / area
  const shareC = 1 - shareA - shareB
  if (Math.min(shareA, shareB, shareC) < -SEAM) return undefined
  return a[2] * shareA + b[2] * shareB + c[2] * shareC
}
