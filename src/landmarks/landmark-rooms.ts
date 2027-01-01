import { Color } from 'three'
import type { LandmarkRecord } from '../../city-format/city.ts'

export interface Room {
  ring: [x: number, z: number][]
  floor: number
  ceiling: number
  light: Color
}

/** The rooms of the landmarks that people can go into. */
export class LandmarkRooms {
  private readonly rooms: Room[]

  constructor(landmarks: LandmarkRecord[]) {
    this.rooms = landmarks.flatMap(({ y, rooms = [] }) =>
      rooms.map(({ ring, floor, ceiling, light }) => ({ ring, floor: y + floor, ceiling: y + ceiling, light: new Color(...light) })),
    )
  }

  at(x: number, y: number, z: number): Room | undefined {
    return this.rooms.find(({ ring, floor, ceiling }) => y > floor - 0.3 && y < ceiling && isWithin(ring, x, z))
  }
}

function isWithin(ring: [x: number, z: number][], x: number, z: number): boolean {
  let isInside = false
  ring.forEach(([ax, az], i) => {
    const [bx, bz] = ring[(i + 1) % ring.length]
    if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) isInside = !isInside
  })
  return isInside
}
