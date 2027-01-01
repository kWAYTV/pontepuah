import { UNITS_PER_METRE } from '../../city-format/area.ts'
import { PARKED_KINDS, type TileFile } from '../../city-format/city.ts'
import { type HeightPatch, heightInPatch } from '../ground/height-patch.ts'

/** x, y, z from the tile's corner, heading, and the position in PARKED_KINDS, of each parked car. */
export type ParkedPlacements = Float32Array
export const NUMBERS_PER_PARKED = 5

export function placeParkedCars(parked: TileFile['parked'], heights: HeightPatch): ParkedPlacements {
  const placements: number[] = []
  PARKED_KINDS.forEach((kind, whose) => {
    const places = parked[kind] ?? []
    for (let i = 0; i < places.length; i += 3) {
      const [x, z] = [places[i] / UNITS_PER_METRE, places[i + 1] / UNITS_PER_METRE]
      placements.push(x, heightInPatch(heights, x, z), z, (places[i + 2] * Math.PI) / 180, whose)
    }
  })
  return Float32Array.from(placements)
}
