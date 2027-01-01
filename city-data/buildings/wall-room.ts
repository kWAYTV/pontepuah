import { boundsOf, contains } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { BuildingOutline } from './building-outlines.ts'

interface Wall {
  a: Point
  b: Point
  ring: Point[]
}

interface Room {
  /** Metres to the closest wall, or `reach` when none is that close. */
  distance: number
  isInside: boolean
  /** From the point to the closest wall. */
  x: number
  z: number
}

const CELL = 20

/** How much room there is around a point, looking no farther than `reach`. */
export class WallRoom {
  private readonly cells = new Map<string, Wall[]>()
  private readonly reach: number

  constructor(buildings: Pick<BuildingOutline, 'rings'>[], reach: number) {
    this.reach = reach
    for (const { rings } of buildings) {
      for (const ring of rings) ring.forEach((a, i) => this.add({ a, b: ring[(i + 1) % ring.length], ring: rings[0] }))
    }
  }

  isNear(point: Point): boolean {
    return this.cells.has(cellOf(point))
  }

  at(point: Point): Room {
    const room: Room = { distance: this.reach, isInside: false, x: 0, z: 0 }
    const walls = this.cells.get(cellOf(point))
    if (!walls) return room
    for (const { a, b } of walls) {
      const [dx, dz] = [b.x - a.x, b.z - a.z]
      const t = Math.min(Math.max(((point.x - a.x) * dx + (point.z - a.z) * dz) / (dx * dx + dz * dz || 1), 0), 1)
      const [x, z] = [a.x + dx * t - point.x, a.z + dz * t - point.z]
      const distance = Math.hypot(x, z)
      if (distance < room.distance) Object.assign(room, { x, z, distance })
    }
    for (const ring of new Set(walls.map(({ ring }) => ring))) room.isInside ||= contains(ring, point)
    return room
  }

  private add(wall: Wall) {
    const { minX, minZ, maxX, maxZ } = boundsOf([wall.a, wall.b])
    for (let x = Math.floor((minX - this.reach) / CELL); x <= (maxX + this.reach) / CELL; x++) {
      for (let z = Math.floor((minZ - this.reach) / CELL); z <= (maxZ + this.reach) / CELL; z++) {
        const walls = this.cells.get(`${x},${z}`)
        if (walls) walls.push(wall)
        else this.cells.set(`${x},${z}`, [wall])
      }
    }
  }
}

function cellOf({ x, z }: Point): string {
  return `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`
}
