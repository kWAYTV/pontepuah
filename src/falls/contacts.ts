import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { Footing } from '../ground/footing.ts'
import { PARTS, type Points } from './body-parts.ts'
import type { FromVehicle, Push, StrikingVehicle } from './striking-vehicle.ts'

/** What a body can land on and bounce off. */
export interface Ground {
  footing: Footing
  walls: WallCollisions
}

const [NOTHING, GROUND, VEHICLE, WALL] = [0, 1, 2, 3]
const GROUND_FRICTION = 0.7
const VEHICLE_FRICTION = 0.45
const BOUNCE = 0.15
const HARD = 1.5
const WHEEL_HEIGHT = 0.35

const was: FromVehicle = { along: 0, up: 0, aside: 0 }
const now: FromVehicle = { along: 0, up: 0, aside: 0 }
const push: Push = { x: 0, y: 0, z: 0 }

/** What each part of a falling body is touching. */
export class Contacts {
  /** The hardest hit so far, in metres per second. */
  impact = 0
  private readonly touching = new Uint8Array(PARTS)
  private readonly touched = new Uint8Array(PARTS)
  private readonly floors = new Float64Array(PARTS)
  private readonly normals = new Float64Array(PARTS * 3)
  private readonly speeds = new Float64Array(PARTS * 3)
  private readonly vehicles: (StrikingVehicle | undefined)[] = new Array(PARTS).fill(undefined)
  private readonly ground: Ground

  constructor(ground: Ground) {
    this.ground = ground
  }

  begin(points: Points) {
    this.touched.set(this.touching)
    this.touching.fill(NOTHING)
    for (let o = 0; o < points.length; o += 3) this.floors[o / 3] = this.ground.footing.heightAt(points[o], points[o + 2], points[o + 1])
  }

  isOnGround = (part: number): boolean => this.touching[part] === GROUND || this.touched[part] === GROUND

  isOnVehicle(part: number): boolean {
    return this.touching[part] === VEHICLE
  }

  get partsOnGround(): number {
    return this.touching.reduce((count, kind) => count + (kind === GROUND ? 1 : 0), 0)
  }

  /** Moves every part out of vehicles, walls and the ground. */
  resolve(points: Points, before: Points, velocities: Points, radii: Float64Array, vehicles: StrikingVehicle[], start: number, end: number, isLast: boolean) {
    for (let part = 0; part < PARTS; part++) {
      const o = part * 3
      for (const vehicle of vehicles) this.leaveVehicle(vehicle, part, points, before, velocities, radii[part], start, end, isLast)
      if (isLast) this.leaveWalls(part, points, radii[part])
      const resting = this.floors[part] + radii[part]
      if (points[o + 1] >= resting) continue
      points[o + 1] = resting
      if (this.touching[part] !== VEHICLE) this.touch(part, GROUND, 0, 1, 0)
    }
  }

  /** Friction and bounce for the parts that touch something. */
  slow(part: number, velocities: Points, oldX: number, oldY: number, oldZ: number, lightness: number) {
    const kind = this.touching[part]
    if (kind === NOTHING) return
    const o = part * 3
    const [nx, ny, nz] = [this.normals[o], this.normals[o + 1], this.normals[o + 2]]
    const [sx, sy, sz] = [this.speeds[o], this.speeds[o + 1], this.speeds[o + 2]]
    const before = (oldX - sx) * nx + (oldY - sy) * ny + (oldZ - sz) * nz
    const [rx, ry, rz] = [velocities[o] - sx, velocities[o + 1] - sy, velocities[o + 2] - sz]
    const leaving = rx * nx + ry * ny + rz * nz
    const allowed = Math.min(leaving, before < -HARD ? -before * BOUNCE : Math.max(0, before))
    const [slideX, slideY, slideZ] = [rx - nx * leaving, ry - ny * leaving, rz - nz * leaving]
    const slide = Math.sqrt(slideX * slideX + slideY * slideY + slideZ * slideZ)
    const friction = kind === VEHICLE ? VEHICLE_FRICTION : GROUND_FRICTION
    const kept = slide > 1e-6 ? Math.max(0, 1 - (friction * Math.max(0, allowed - before)) / slide) : 0
    velocities[o] = sx + nx * allowed + slideX * kept
    velocities[o + 1] = sy + ny * allowed + slideY * kept
    velocities[o + 2] = sz + nz * allowed + slideZ * kept
    const vehicle = this.vehicles[part]
    if (!vehicle || kind !== VEHICLE) return
    vehicle.recoilX -= (velocities[o] - oldX) / lightness
    vehicle.recoilZ -= (velocities[o + 2] - oldZ) / lightness
  }

  private leaveVehicle(vehicle: StrikingVehicle, part: number, points: Points, before: Points, velocities: Points, radius: number, start: number, end: number, isLast: boolean) {
    const o = part * 3
    vehicle.see(points[o], points[o + 1], points[o + 2], end, now)
    vehicle.see(before[o], before[o + 1], before[o + 2], start, was)
    const isPushed = vehicle.pushOut(points, o, was, now, radius, end, push)
    const isRolledOver = !isPushed && isLast && this.touching[part] !== VEHICLE && now.up < WHEEL_HEIGHT && vehicle.shape.isUnderWheel(now.along, now.aside, radius)
    if (!isPushed && !isRolledOver) return
    this.touch(part, VEHICLE, isPushed ? push.x : 0, isPushed ? push.y : 1, isPushed ? push.z : 0)
    vehicle.speedAt(points[o], points[o + 2], push)
    const share = isPushed ? 1 : 0.3
    this.speeds[o] = push.x * share
    this.speeds[o + 2] = push.z * share
    this.vehicles[part] = vehicle
    if (isLast && isPushed && Math.hypot(push.x, push.z) > 1) {
      this.impact = Math.max(this.impact, Math.hypot(push.x - velocities[o], push.z - velocities[o + 2]))
    }
  }

  private leaveWalls(part: number, points: Points, radius: number) {
    const o = part * 3
    const contact = this.ground.walls.pushOut(points[o], points[o + 2], radius, points[o + 1])
    if (!contact) return
    points[o] = contact.x
    points[o + 2] = contact.z
    if (this.touching[part] !== VEHICLE) this.touch(part, WALL, contact.normalX, 0, contact.normalZ)
  }

  private touch(part: number, kind: number, x: number, y: number, z: number) {
    const o = part * 3
    this.touching[part] = kind
    this.normals[o] = x
    this.normals[o + 1] = y
    this.normals[o + 2] = z
    this.speeds[o] = this.speeds[o + 1] = this.speeds[o + 2] = 0
  }
}
