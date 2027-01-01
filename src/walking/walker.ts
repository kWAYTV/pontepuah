import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { Controls } from '../controls/controls.ts'
import type { Footing } from '../ground/footing.ts'

const WALK_SPEED = 3.4
const RUN_SPEED = 7.6
const ACCELERATION = 12
const TURN_SPEED = 12
const JUMP_SPEED = 4.6
const GRAVITY = 13
const RADIUS = 0.32
const STEP_DOWN = 0.6

/** The player on foot. */
export class Walker {
  x = 0
  y = 0
  z = 0
  heading = 0
  speed = 0
  private fallSpeed = 0
  private isAirborne = false
  private readonly footing: Footing
  private readonly walls: WallCollisions

  constructor(footing: Footing, walls: WallCollisions) {
    this.footing = footing
    this.walls = walls
  }

  standAt(x: number, z: number, y = 0) {
    this.x = x
    this.z = z
    this.y = this.footing.heightAt(x, z, y)
    this.speed = this.fallSpeed = 0
    this.isAirborne = false
  }

  /** `cameraYaw` is the direction that counts as forward. */
  update(seconds: number, controls: Controls, cameraYaw: number) {
    const push = Math.min(Math.hypot(controls.moveX, controls.moveY), 1)
    if (push > 0.05) {
      const wanted = cameraYaw + Math.atan2(controls.moveX, controls.moveY)
      const turn = Math.atan2(Math.sin(wanted - this.heading), Math.cos(wanted - this.heading))
      this.heading += turn * Math.min(seconds * TURN_SPEED, 1)
    }
    const wantedSpeed = push * (controls.isRunning ? RUN_SPEED : WALK_SPEED)
    this.speed += Math.min(Math.max(wantedSpeed - this.speed, -ACCELERATION * 2 * seconds), ACCELERATION * seconds)
    this.x += Math.cos(this.heading) * this.speed * seconds
    this.z += Math.sin(this.heading) * this.speed * seconds

    const contact = this.walls.pushOut(this.x, this.z, RADIUS, this.y + 0.3)
    if (contact) Object.assign(this, { x: contact.x, z: contact.z })
    this.fall(seconds, controls.take('jump'))
  }

  private fall(seconds: number, wantsToJump: boolean) {
    const ground = this.footing.heightAt(this.x, this.z, this.y)
    if (!this.isAirborne && wantsToJump) {
      this.fallSpeed = JUMP_SPEED
      this.isAirborne = true
    }
    if (!this.isAirborne && this.y - ground < STEP_DOWN) {
      this.y = ground
      return
    }
    this.isAirborne = true
    this.fallSpeed -= GRAVITY * seconds
    this.y += this.fallSpeed * seconds
    if (this.y <= ground && this.fallSpeed < 0) {
      this.y = ground
      this.fallSpeed = 0
      this.isAirborne = false
    }
  }
}
