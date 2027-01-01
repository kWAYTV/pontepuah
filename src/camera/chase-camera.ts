import { PerspectiveCamera, Vector3 } from 'three'
import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { Controls } from '../controls/controls.ts'
import type { LandmarkRooms } from '../landmarks/landmark-rooms.ts'
import type { Terrain } from '../ground/terrain.ts'
import type { Player } from '../player/player.ts'

interface View {
  distance: number
  height: number
}

const WALKING_VIEWS: View[] = [
  { distance: 4.2, height: 1.65 },
  { distance: 8, height: 1.8 },
]
const DRIVING_VIEWS: View[] = [
  { distance: 1.5, height: 0.75 },
  { distance: 2.6, height: 1 },
]
const LOWEST_PITCH = -0.35
const HIGHEST_PITCH = 1.25
const SECONDS_BEFORE_FOLLOWING = 1.4
const WALKING_TURN = 0.5
const FROM_WALLS = 0.3
const FIELD_OF_VIEW = 62

/** Follows the player from behind and never goes through a wall. */
export class ChaseCamera extends PerspectiveCamera {
  yaw = 0
  private tilt = 0.22
  private viewIndex = 0
  private sinceLook = 0
  private distance = 5
  private readonly target = new Vector3()
  private readonly walls: WallCollisions
  private readonly terrain: Terrain
  private readonly rooms: LandmarkRooms

  constructor(walls: WallCollisions, terrain: Terrain, rooms: LandmarkRooms, farthest: number) {
    super(FIELD_OF_VIEW, 1, 0.15, farthest)
    this.walls = walls
    this.terrain = terrain
    this.rooms = rooms
  }

  /** Goes straight behind the player, without gliding there. */
  snapTo({ x, y, z, heading }: Player) {
    this.yaw = heading
    this.target.set(x, y + 1.6, z)
  }

  update(seconds: number, controls: Controls, player: Player) {
    if (controls.take('camera')) this.viewIndex = (this.viewIndex + 1) % WALKING_VIEWS.length
    this.look(seconds, controls, player)

    const { vehicle } = player
    const { distance, height } = (vehicle ? DRIVING_VIEWS : WALKING_VIEWS)[this.viewIndex]
    const wantedDistance = vehicle ? vehicle.spec.length * distance + 1.5 + player.speed * 0.06 : distance
    const wantedHeight = vehicle ? vehicle.spec.height * 0.7 + height : height
    const targetY = player.y + wantedHeight
    this.target.set(player.x, this.target.y + (targetY - this.target.y) * Math.min(seconds * 14, 1), player.z)
    this.placeBehind(wantedDistance, seconds)

    const wantedView = FIELD_OF_VIEW + Math.min(player.speed * 0.45, 16)
    this.fov += (wantedView - this.fov) * Math.min(seconds * 3, 1)
    this.updateProjectionMatrix()
  }

  private look(seconds: number, controls: Controls, player: Player) {
    const { x, y } = controls.takeLook()
    this.yaw += x
    this.tilt = Math.min(Math.max(this.tilt + y, LOWEST_PITCH), HIGHEST_PITCH)
    this.sinceLook = x === 0 && y === 0 ? this.sinceLook + seconds : 0
    if (this.sinceLook < SECONDS_BEFORE_FOLLOWING || player.speed < 1) return
    if (!player.vehicle) {
      // Gently, and not at all when they walk towards the camera.
      this.yaw += Math.sin(player.heading - this.yaw) * Math.min(seconds * WALKING_TURN, 1)
      return
    }
    const isReversing = player.vehicle.forwardSpeed < -1
    const behind = player.heading + (isReversing ? Math.PI : 0)
    const turn = Math.atan2(Math.sin(behind - this.yaw), Math.cos(behind - this.yaw))
    this.yaw += turn * Math.min(seconds * 3.2, 1)
    this.tilt += (0.2 - this.tilt) * Math.min(seconds * 1.5, 1)
  }

  private placeBehind(wanted: number, seconds: number) {
    const { target } = this
    const flat = Math.cos(this.tilt)
    const direction = { x: -Math.cos(this.yaw) * flat, y: Math.sin(this.tilt), z: -Math.sin(this.yaw) * flat }
    const at = (distance: number) =>
      [target.x + direction.x * distance, target.y + direction.y * distance, target.z + direction.z * distance] as const
    const clear = this.walls.clearFraction(target.x, target.y, target.z, ...at(wanted + FROM_WALLS))
    const allowed = Math.max(Math.min(clear * (wanted + FROM_WALLS) - FROM_WALLS, this.underRoof(direction.y)), 0.6)
    const isBlocked = allowed < this.distance
    this.distance += (allowed - this.distance) * (isBlocked ? 1 : Math.min(seconds * 4, 1))

    const [x, y, z] = at(this.distance)
    const isIndoors = this.rooms.at(target.x, target.y, target.z) !== undefined
    this.position.set(x, isIndoors ? y : Math.max(y, this.terrain.heightAt(x, z) + 0.35), z)
    this.lookAt(target)
  }

  /** How far the camera can go before the ceiling or the floor of the room the player is in. */
  private underRoof(climb: number): number {
    const { x, y, z } = this.target
    const room = this.rooms.at(x, y, z)
    if (!room || climb === 0) return Infinity
    return ((climb > 0 ? room.ceiling - FROM_WALLS : room.floor + FROM_WALLS) - y) / climb
  }
}
