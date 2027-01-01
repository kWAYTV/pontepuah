import type { LandmarkRecord } from '../../city-format/city.ts'
import type { LandmarkRooms } from '../landmarks/landmark-rooms.ts'
import { Figures, type Pose } from './figures.ts'
import type { MotionName, PeopleData } from './people-file.ts'
import { randomOutfit } from './wardrobe.ts'

const DRAWN_WITHIN = 45
const MOTIONS: MotionName[] = ['talk', 'listen', 'idle', 'talk', 'look', 'listen', 'text']

interface Venue {
  x: number
  z: number
  inside: Pose[]
  onTheStreet: Pose[]
}

/** The people in the venue closest to the player and, by night, on the street outside. */
export class Patrons extends Figures {
  private readonly venues: Venue[]

  constructor(landmarks: LandmarkRecord[], rooms: LandmarkRooms, data: PeopleData) {
    const venues = landmarks.flatMap(({ x, y, z, patrons }) => {
      const poses = (patrons ?? []).map((patron, i) => {
        const pose = poseOf(patron, y, i)
        return { ...pose, light: rooms.at(pose.x, pose.y + 1, pose.z)?.light }
      })
      return poses.length ? [{ x, z, inside: poses.filter(({ light }) => light), onTheStreet: poses.filter(({ light }) => !light) }] : []
    })
    const most = Math.max(...venues.map(({ inside, onTheStreet }) => inside.length + onTheStreet.length), 1)
    super(data, most)
    this.venues = venues
    for (let i = 0; i < most; i++) this.dress(i, randomOutfit(data.people))
  }

  update(seconds: number, eye: { x: number; z: number }, isNight: boolean) {
    const venue = this.venues.find(({ x, z }) => Math.hypot(x - eye.x, z - eye.z) < DRAWN_WITHIN)
    this.visible = venue !== undefined
    if (venue) this.draw(isNight ? [...venue.inside, ...venue.onTheStreet] : venue.inside, seconds, eye)
  }
}

function poseOf([x, z, height, heading]: number[], foot: number, i: number): Pose {
  const size = 0.95 + ((i * 37) % 11) / 100
  return { x, y: foot + height, z, heading: (heading * Math.PI) / 180, motion: MOTIONS[i % MOTIONS.length], travelled: 0, size }
}
