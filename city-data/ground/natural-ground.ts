import { type Point, toLatLon } from '../geography/projection.ts'
import type { HeightLookup } from '../sources/elevation.ts'

const SMOOTHING = 1.6

/** The surveyed ground, without its smallest bumps. */
export function naturalGround(elevation: HeightLookup): (point: Point) => number {
  const height = (x: number, z: number) => elevation(toLatLon({ x, z }))
  return ({ x, z }) => {
    const around = height(x - SMOOTHING, z) + height(x + SMOOTHING, z) + height(x, z - SMOOTHING) + height(x, z + SMOOTHING)
    return (around + height(x, z) * 2) / 6
  }
}
