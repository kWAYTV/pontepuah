import type { Bounds } from '../geometry/spatial-grid.ts'
import { SpatialGrid } from '../geometry/spatial-grid.ts'
import { NUMBERS_PER_WALL, type WallSegments } from './wall-segments.ts'

interface Wall {
  ax: number
  az: number
  bx: number
  bz: number
  top: number
  foot: number
}

interface Contact {
  x: number
  z: number
  /** Points away from the wall. */
  normalX: number
  normalZ: number
}

const CELL = 12
/** Walls higher than this above someone's knees don't touch them. */
const HEADROOM = 1.6

export class WallCollisions {
  private readonly grid = new SpatialGrid<Wall>(CELL)
  private readonly groups = new Map<string, Wall[]>()

  add(group: string, segments: WallSegments, left: number, top: number) {
    const walls: Wall[] = []
    for (let i = 0; i < segments.length; i += NUMBERS_PER_WALL) {
      const [ax, az, bx, bz, height, foot] = segments.subarray(i, i + NUMBERS_PER_WALL)
      const wall = { ax: ax + left, az: az + top, bx: bx + left, bz: bz + top, top: height, foot }
      this.grid.add(wall, boundsOf(wall))
      walls.push(wall)
    }
    this.groups.set(group, walls)
  }

  remove(group: string) {
    for (const wall of this.groups.get(group) ?? []) this.grid.remove(wall, boundsOf(wall))
    this.groups.delete(group)
  }

  /** Moves a circle out of the walls it overlaps. Returns the last wall touched. */
  pushOut(x: number, z: number, radius: number, y: number): Contact | undefined {
    let contact: Contact | undefined
    for (const wall of this.grid.near(x, z, radius)) {
      if (wall.top < y || wall.foot > y + HEADROOM) continue
      const { closestX, closestZ } = closestPoint(wall, x, z)
      const distance = Math.hypot(x - closestX, z - closestZ)
      if (distance >= radius || distance < 1e-6) continue
      const normalX = (x - closestX) / distance
      const normalZ = (z - closestZ) / distance
      x = closestX + normalX * radius
      z = closestZ + normalZ * radius
      contact = { x, z, normalX, normalZ }
    }
    return contact
  }

  /** How far a ray travels before a wall that is taller than it, from 0 to 1 of the way. */
  clearFraction(fromX: number, fromY: number, fromZ: number, toX: number, toY: number, toZ: number): number {
    const middleX = (fromX + toX) / 2
    const middleZ = (fromZ + toZ) / 2
    const reach = Math.hypot(toX - fromX, toZ - fromZ) / 2
    let nearest = 1
    for (const wall of this.grid.near(middleX, middleZ, reach)) {
      const t = crossing(wall, fromX, fromZ, toX, toZ)
      if (t < nearest && isBetween(fromY + (toY - fromY) * t, wall)) nearest = t
    }
    return nearest
  }
}

function isBetween(y: number, { foot, top }: Wall): boolean {
  return y < top && y > foot
}

function closestPoint({ ax, az, bx, bz }: Wall, x: number, z: number) {
  const dx = bx - ax
  const dz = bz - az
  const t = Math.min(Math.max(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1), 0), 1)
  return { closestX: ax + dx * t, closestZ: az + dz * t }
}

function crossing({ ax, az, bx, bz }: Wall, fromX: number, fromZ: number, toX: number, toZ: number): number {
  const rayX = toX - fromX
  const rayZ = toZ - fromZ
  const wallX = bx - ax
  const wallZ = bz - az
  const determinant = rayX * wallZ - rayZ * wallX
  if (Math.abs(determinant) < 1e-9) return 1
  const t = ((ax - fromX) * wallZ - (az - fromZ) * wallX) / determinant
  const along = ((ax - fromX) * rayZ - (az - fromZ) * rayX) / determinant
  return t >= 0 && t <= 1 && along >= 0 && along <= 1 ? t : 1
}

function boundsOf({ ax, az, bx, bz }: Wall): Bounds {
  return { minX: Math.min(ax, bx), minZ: Math.min(az, bz), maxX: Math.max(ax, bx), maxZ: Math.max(az, bz) }
}
