import { UNITS_PER_METRE } from '../../city-format/area.ts'

export interface Crossing {
  x: number
  z: number
  /** Radians, along the street. */
  heading: number
  width: number
}

const VALUES_PER_CROSSING = 4

export function decodeCrossings(values: number[]): Crossing[] {
  return Array.from({ length: values.length / VALUES_PER_CROSSING }, (_, i) => {
    const [x, z, degrees, width] = values.slice(i * VALUES_PER_CROSSING, (i + 1) * VALUES_PER_CROSSING)
    return {
      x: x / UNITS_PER_METRE,
      z: z / UNITS_PER_METRE,
      heading: (degrees * Math.PI) / 180,
      width: width / UNITS_PER_METRE,
    }
  })
}
