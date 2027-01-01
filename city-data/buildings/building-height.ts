import type { Point } from '../geography/projection.ts'
import { sampleInside } from '../geography/sample-inside.ts'
import type { SurfaceLookup } from '../sources/surface-heights.ts'

const SPACING = 1.25
const FEWEST_SAMPLES = 6
const LOWEST_BUILDING = 2.2
const TYPICAL_FLOOR = 3.1
const LOWEST_FLOOR = 2.5
const TALLEST_FLOOR = 5
/** Which measurement, from lowest to highest, is the top of the walls. Sloping roofs rise above it. */
const EAVES = 0.35
const FLAT_TOP = 0.6

/** The laser measurement of a building, or an estimate from its floors if it is newer or too small. */
export function measureHeight(rings: Point[][], floors: number, tiled: boolean, heightAt: SurfaceLookup) {
  const samples = sampleInside(rings, SPACING).map(heightAt)
  const measured = samples.filter((height) => height > LOWEST_BUILDING).sort((a, b) => a - b)
  if (measured.length < Math.max(FEWEST_SAMPLES, samples.length * 0.4)) return { floors, height: floors * TYPICAL_FLOOR }
  const height = measured[Math.floor(measured.length * (tiled ? EAVES : FLAT_TOP))]
  const floorHeight = height / floors
  const fits = floorHeight >= LOWEST_FLOOR && floorHeight <= TALLEST_FLOOR
  return { height, floors: fits ? floors : Math.max(1, Math.round(height / TYPICAL_FLOOR)) }
}
