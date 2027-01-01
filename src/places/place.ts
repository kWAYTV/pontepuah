import { UNITS_PER_METRE } from '../../city-format/area.ts'
import type { PlaceKind, PlaceRecord } from '../../city-format/city.ts'

export interface Place {
  name: string
  kind: PlaceKind
  x: number
  z: number
}

export function decodePlaces(records: PlaceRecord[]): Place[] {
  return records.map(({ name, kind, x, z }) => ({ name, kind, x: x / UNITS_PER_METRE, z: z / UNITS_PER_METRE }))
}
