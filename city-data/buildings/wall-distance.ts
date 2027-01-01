import { boundsOf } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Building } from './buildings.ts'

const CELL = 20

/** Measures how far the closest wall is in any direction. */
export class WallDistance {
  private readonly cells = new Map<string, [Point, Point][]>()

  constructor(buildings: Pick<Building, 'rings'>[]) {
    for (const { rings } of buildings) for (const ring of rings) ring.forEach((a, i) => this.add([a, ring[(i + 1) % ring.length]]))
  }

  /** Metres from a point to the first wall towards `heading`, or undefined when there is none within `farthest`. */
  from({ x, z }: Point, heading: number, farthest: number): number | undefined {
    const [dx, dz] = [Math.cos(heading) * farthest, Math.sin(heading) * farthest]
    let nearest = 1
    for (const [a, b] of this.along(x, z, x + dx, z + dz)) {
      const [wallX, wallZ] = [b.x - a.x, b.z - a.z]
      const determinant = dx * wallZ - dz * wallX
      if (Math.abs(determinant) < 1e-9) continue
      const t = ((a.x - x) * wallZ - (a.z - z) * wallX) / determinant
      const along = ((a.x - x) * dz - (a.z - z) * dx) / determinant
      if (t > 0 && t < nearest && along >= 0 && along <= 1) nearest = t
    }
    return nearest < 1 ? nearest * farthest : undefined
  }

  private along(ax: number, az: number, bx: number, bz: number): Set<[Point, Point]> {
    const found = new Set<[Point, Point]>()
    for (let x = cell(Math.min(ax, bx)); x <= cell(Math.max(ax, bx)); x++) {
      for (let z = cell(Math.min(az, bz)); z <= cell(Math.max(az, bz)); z++) {
        for (const wall of this.cells.get(`${x},${z}`) ?? []) found.add(wall)
      }
    }
    return found
  }

  private add(wall: [Point, Point]) {
    const { minX, minZ, maxX, maxZ } = boundsOf(wall)
    for (let x = cell(minX); x <= cell(maxX); x++) {
      for (let z = cell(minZ); z <= cell(maxZ); z++) {
        const key = `${x},${z}`
        const walls = this.cells.get(key)
        if (walls) walls.push(wall)
        else this.cells.set(key, [wall])
      }
    }
  }
}

function cell(metres: number): number {
  return Math.floor(metres / CELL)
}
