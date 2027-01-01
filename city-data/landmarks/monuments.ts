import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { LandmarkRecord } from '../../city-format/city.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import { fromLatLon, type LatLon, type Point } from '../geography/projection.ts'

const CATALOG = join(import.meta.dirname, '../../modeling/catalog/monuments.json')
const SIDES = 8

/** Statues, fountains and stone crosses made in Blender. */
export interface Monument extends Point {
  id: string
  /** Degrees: 0 is east and 90 is south. */
  heading: number
  radius: number
  height: number
  /** How high over the street it stands, when it is on a tower. */
  above: number
}

export async function readMonuments(): Promise<Monument[]> {
  const records: (Omit<Monument, 'x' | 'z'> & LatLon)[] = JSON.parse(await readFile(CATALOG, 'utf8'))
  return records.map(({ id, lat, lon, heading, radius, height, above }) => ({ id, heading, radius, height, above, ...fromLatLon({ lat, lon }) }))
}

export function settleMonuments(monuments: Monument[], terrain: HeightGrid): LandmarkRecord[] {
  return monuments.map((monument) => {
    const { id, x, z, heading, height, above } = monument
    return {
      id,
      x: round(x),
      z: round(z),
      y: round(terrain.at({ x, z }) + above),
      heading,
      height: round(height + above),
      walls: above > 0 ? [] : [outline(monument)],
    }
  })
}

function outline({ x, z, radius }: Monument): [x: number, z: number][] {
  return Array.from({ length: SIDES }, (_, i) => {
    const angle = (i / SIDES) * Math.PI * 2
    return [round(x + Math.cos(angle) * radius), round(z + Math.sin(angle) * radius)]
  })
}

function round(metres: number): number {
  return Math.round(metres * 100) / 100
}
