import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { Opening } from '../buildings/open-ground-floors.ts'
import type { Point } from '../geography/projection.ts'
import type { LandmarkPlacement } from './landmarks.ts'

const CATALOG = join(import.meta.dirname, '../../modeling/catalog/bars.json')

/** A bar with an inside. Its model has its own front, so it must not get a drawn one. */
interface BarPlacement extends LandmarkPlacement {
  shop: string
  /** The parts of other people's buildings that it takes, as convex rings. */
  openings?: { ring: [x: number, z: number][]; top?: number }[]
  /** Ground beside the building where nothing may grow. */
  terrace?: [x: number, z: number][]
}

/** Where the ground floors of buildings are open for the bars. */
export function openingsOf(bars: BarPlacement[]): Opening[] {
  return bars.flatMap(({ openings = [] }) => openings.map(({ ring, top }) => ({ ring: pointsOf(ring), top })))
}

export function terracesOf(bars: BarPlacement[]): { rings: Point[][] }[] {
  return bars.flatMap(({ terrace }) => (terrace ? [{ rings: [pointsOf(terrace)] }] : []))
}

function pointsOf(ring: [x: number, z: number][]): Point[] {
  return ring.map(([x, z]) => ({ x, z }))
}

export async function readBars(): Promise<BarPlacement[]> {
  return JSON.parse(await readFile(CATALOG, 'utf8'))
}
