import type { LandmarkRecord } from '../../city-format/city.ts'
import type { Loudness } from '../sound/bar-music.ts'
import type { LandmarkRooms } from './landmark-rooms.ts'

const HEARD_WITHIN = 24
const INSIDE = 0.3
const AT_THE_DOOR = 0.24

/** How loud the music of the closest bar is for the player. */
export function barLoudness(bars: LandmarkRecord[], rooms: LandmarkRooms, { x, y, z }: { x: number; y: number; z: number }): Loudness {
  if (rooms.at(x, y + 1, z)) return { volume: INSIDE, isInside: true }
  const distance = Math.min(...bars.map((bar) => Math.hypot(bar.x - x, bar.z - z)))
  return { volume: AT_THE_DOOR * Math.max(1 - distance / HEARD_WITHIN, 0), isInside: false }
}
