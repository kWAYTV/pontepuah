import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { LandmarkRecord } from '../../city-format/city.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import { contains } from '../geography/polygon.ts'
import { fromLatLon, type LatLon, type Point } from '../geography/projection.ts'
import type { Building } from '../buildings/buildings.ts'

const CATALOG = join(import.meta.dirname, '../../modeling/catalog/monuments.json')
const SIDES = 8
/** This one stands on the tower of a building. */
const ON_ROOFS = new Set(['teucro'])

/** Statues, fountains and stone crosses made in Blender. */
export interface Monument extends Point {
  id: string
  /** Degrees: 0 is east and 90 is south. */
  heading: number
  radius: number
  height: number
}

export async function readMonuments(): Promise<Monument[]> {
  const records: (Omit<Monument, 'x' | 'z'> & LatLon)[] = JSON.parse(await readFile(CATALOG, 'utf8'))
  return records.map(({ id, lat, lon, heading, radius, height }) => ({ id, heading, radius, height, ...fromLatLon({ lat, lon }) }))
}

export function settleMonuments(monuments: Monument[], terrain: HeightGrid, buildings: Building[]): LandmarkRecord[] {
  return monuments.map((monument) => {
    const { id, x, z, heading, height } = monument
    const roof = ON_ROOFS.has(id) ? roofAt(monument, buildings) : 0
    return {
      id,
      x: round(x),
      z: round(z),
      y: round(terrain.at({ x, z }) + roof),
      heading,
      height,
      walls: roof > 0 ? [] : [outline(monument)],
    }
  })
}

function roofAt(point: Point, buildings: Building[]): number {
  const below = buildings.filter(({ rings }) => contains(rings[0], point))
  return Math.max(0, ...below.map(({ height }) => height))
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
