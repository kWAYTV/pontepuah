import type { Scene } from 'three'
import { Figures, type Pose } from '../people/figures.ts'
import type { LandmarkRooms } from '../landmarks/landmark-rooms.ts'
import type { PeopleData } from '../people/people-file.ts'
import { playerOutfit } from '../people/wardrobe.ts'
import type { Player } from './player.ts'

const SCOOTER_DECK = 0.17
const RUNS_FROM = 4.4

/** Shows the player on foot or standing on a scooter. Cars hide who drives them. */
export class PlayerFigure {
  private readonly figure: Figures
  private readonly rooms: LandmarkRooms
  private last = { x: 0, z: 0 }

  constructor(scene: Scene, people: PeopleData, rooms: LandmarkRooms) {
    this.rooms = rooms
    this.figure = new Figures(people, 1)
    this.figure.dress(0, playerOutfit(people.people))
    scene.add(this.figure)
  }

  update(seconds: number, player: Player) {
    const pose = poseOf(player)
    this.figure.visible = pose !== undefined
    if (!pose) return
    const travelled = Math.hypot(pose.x - this.last.x, pose.z - this.last.z)
    this.last = { x: pose.x, z: pose.z }
    this.figure.draw([{ ...pose, travelled: Math.min(travelled, 1), light: this.rooms.at(pose.x, pose.y + 1, pose.z)?.light }], seconds, pose)
  }
}

function poseOf({ vehicle, walker }: Player): Omit<Pose, 'travelled'> | undefined {
  if (vehicle && vehicle.kind !== 'scooter') return undefined
  if (vehicle) {
    const { x, y, z, heading } = vehicle
    return { x: x - Math.cos(heading) * 0.12, y: y + SCOOTER_DECK, z: z - Math.sin(heading) * 0.12, heading, motion: 'ride', size: 1 }
  }
  const { x, y, z, heading, speed } = walker
  return { x, y, z, heading, motion: speed < 0.2 ? 'idle' : speed < RUNS_FROM ? 'walk' : 'run', size: 1 }
}
