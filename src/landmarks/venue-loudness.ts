import type { LandmarkRecord } from '../../city-format/city.ts'
import type { Loudness } from '../sound/venue-music.ts'
import type { LandmarkRooms } from './landmark-rooms.ts'

const HEARD_WITHIN = 24
const INSIDE = 0.3
const AT_THE_DOOR = 0.24

/** How loud the music of the closest venue is for the player. */
export function venueLoudness(venues: LandmarkRecord[], rooms: LandmarkRooms, { x, y, z }: { x: number; y: number; z: number }): Loudness {
  if (rooms.at(x, y + 1, z)) return { volume: INSIDE, isInside: true }
  const distance = Math.min(...venues.map((venue) => Math.hypot(venue.x - x, venue.z - z)))
  return { volume: AT_THE_DOOR * Math.max(1 - distance / HEARD_WITHIN, 0), isInside: false }
}
