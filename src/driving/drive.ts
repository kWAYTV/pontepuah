import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { Controls } from '../controls/controls.ts'
import type { Footing } from '../ground/footing.ts'
import type { Vehicle } from './vehicle.ts'

type Pedals = Pick<Controls, 'moveX' | 'moveY' | 'isBraking'>

const IDLE: Pedals = { moveX: 0, moveY: 0, isBraking: false }

const BRAKING = 17
const ROLLING_DRAG = 0.9
const REVERSE_SPEED = 7
const HANDBRAKE_GRIP = 1.1
const HANDBRAKE_DRAG = 7
const STEERING_SPEED = 4.5
const LONGEST_MOVE = 0.4
const GRAVITY = 16
const BOUNCE = 0.25

export function drive(vehicle: Vehicle, pedals: Pedals, seconds: number, footing: Footing, walls: WallCollisions) {
  steer(vehicle, pedals, seconds)
  accelerate(vehicle, pedals, seconds)
  move(vehicle, seconds, walls)
  restOnGround(vehicle, seconds, footing)
}

/** Lets a vehicle nobody drives roll to a stop. */
export function coast(vehicle: Vehicle, seconds: number, footing: Footing, walls: WallCollisions) {
  drive(vehicle, IDLE, seconds, footing, walls)
}

/** The faster it goes, the less the wheels turn. */
function steer(vehicle: Vehicle, { moveX }: Pedals, seconds: number) {
  const { spec } = vehicle
  const limit = spec.steering / (1 + Math.abs(vehicle.forwardSpeed) * 0.085)
  const wanted = moveX * limit
  vehicle.steering += (wanted - vehicle.steering) * Math.min(seconds * STEERING_SPEED * 2, 1)
  const wheelbase = spec.length * 0.62
  vehicle.heading += (vehicle.forwardSpeed / wheelbase) * Math.tan(vehicle.steering) * seconds
}

function accelerate(vehicle: Vehicle, { moveY, isBraking }: Pedals, seconds: number) {
  const { spec, heading } = vehicle
  const directionX = Math.cos(heading)
  const directionZ = Math.sin(heading)
  let forward = vehicle.forwardSpeed
  const sideways = -vehicle.velocityX * directionZ + vehicle.velocityZ * directionX

  const isStopping = moveY !== 0 && Math.sign(moveY) !== Math.sign(forward) && Math.abs(forward) > 0.5
  if (isStopping) forward = towardsZero(forward, BRAKING * Math.abs(moveY) * seconds)
  else if (moveY > 0) forward += spec.acceleration * moveY * (1 - forward / spec.topSpeed) * seconds
  else if (moveY < 0) forward = Math.max(forward + spec.acceleration * 0.6 * moveY * seconds, -REVERSE_SPEED)
  else forward = towardsZero(forward, (ROLLING_DRAG + Math.abs(forward) * 0.06) * seconds)
  if (isBraking) forward = towardsZero(forward, HANDBRAKE_DRAG * seconds)

  const slide = sideways * Math.exp(-(isBraking ? HANDBRAKE_GRIP : spec.grip) * seconds)
  vehicle.velocityX = directionX * forward - directionZ * slide
  vehicle.velocityZ = directionZ * forward + directionX * slide
  vehicle.wheelTurn += (forward / spec.wheelRadius) * seconds
}

/** Moves in short steps, so nothing goes through a wall however fast it is. */
function move(vehicle: Vehicle, seconds: number, walls: WallCollisions) {
  const distance = Math.hypot(vehicle.velocityX, vehicle.velocityZ) * seconds
  const steps = Math.max(Math.ceil(distance / LONGEST_MOVE), 1)
  for (let i = 0; i < steps; i++) {
    vehicle.x += (vehicle.velocityX * seconds) / steps
    vehicle.z += (vehicle.velocityZ * seconds) / steps
    const reach = Math.max(vehicle.spec.length / 2 - vehicle.radius, 0)
    bump(vehicle, reach, walls)
    if (reach > 0) bump(vehicle, -reach, walls)
  }
}

/** Checks one end of the vehicle against the walls. */
function bump(vehicle: Vehicle, offset: number, walls: WallCollisions) {
  const x = vehicle.x + Math.cos(vehicle.heading) * offset
  const z = vehicle.z + Math.sin(vehicle.heading) * offset
  const contact = walls.pushOut(x, z, vehicle.radius, vehicle.y + 0.5)
  if (!contact) return
  const pushX = contact.x - x
  const pushZ = contact.z - z
  vehicle.x += pushX
  vehicle.z += pushZ
  if (offset !== 0) {
    const sideways = -pushX * Math.sin(vehicle.heading) + pushZ * Math.cos(vehicle.heading)
    vehicle.heading += (sideways / offset) * 0.6
  }
  const into = vehicle.velocityX * contact.normalX + vehicle.velocityZ * contact.normalZ
  if (into < 0) {
    vehicle.velocityX -= contact.normalX * into * (1 + BOUNCE)
    vehicle.velocityZ -= contact.normalZ * into * (1 + BOUNCE)
  }
}

function restOnGround(vehicle: Vehicle, seconds: number, footing: Footing) {
  const { x, z, y, heading, spec } = vehicle
  const halfLength = spec.length * 0.35
  const halfWidth = spec.width * 0.4
  const [dx, dz] = [Math.cos(heading), Math.sin(heading)]
  const front = footing.heightAt(x + dx * halfLength, z + dz * halfLength, y)
  const back = footing.heightAt(x - dx * halfLength, z - dz * halfLength, y)
  const right = footing.heightAt(x - dz * halfWidth, z + dx * halfWidth, y)
  const left = footing.heightAt(x + dz * halfWidth, z - dx * halfWidth, y)
  const ground = Math.max((front + back) / 2, footing.heightAt(x, z, y))

  vehicle.fallSpeed -= GRAVITY * seconds
  vehicle.y += vehicle.fallSpeed * seconds
  if (vehicle.y - ground < 0.12) {
    vehicle.y = ground
    vehicle.fallSpeed = 0
    const settle = Math.min(seconds * 12, 1)
    vehicle.pitch += (Math.atan2(front - back, halfLength * 2) - vehicle.pitch) * settle
    vehicle.roll += (Math.atan2(left - right, halfWidth * 2) - vehicle.roll) * settle
  }
}

function towardsZero(value: number, amount: number): number {
  return Math.sign(value) * Math.max(Math.abs(value) - amount, 0)
}
