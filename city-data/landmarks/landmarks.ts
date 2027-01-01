import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { HeightGrid } from '../geography/height-grid.ts'
import type { LandmarkRecord } from '../../city-format/city.ts'

const PLACEMENTS = join(import.meta.dirname, '../../modeling/catalog/placements.json')

/** Where each Blender model goes, and which Cadastre buildings it takes the place of. */
export interface LandmarkPlacement extends Pick<LandmarkRecord, 'floors' | 'rails' | 'partitions' | 'rooms' | 'cellar' | 'patrons'> {
  id: string
  x: number
  z: number
  references: string[]
  collision: [x: number, z: number][][]
  absoluteHeight?: boolean
}

export async function readLandmarks(): Promise<LandmarkPlacement[]> {
  return JSON.parse(await readFile(PLACEMENTS, 'utf8'))
}

export function settleLandmarks(placements: LandmarkPlacement[], terrain: HeightGrid): LandmarkRecord[] {
  return placements.map(({ id, x, z, collision, floors, rails, partitions, rooms, cellar, patrons, absoluteHeight }) => ({
    id,
    x,
    z,
    y: absoluteHeight ? 0 : Math.round(terrain.at({ x, z }) * 100) / 100,
    walls: collision,
    ...(floors && { floors }),
    ...(rails && { rails }),
    ...(partitions && { partitions }),
    ...(rooms && { rooms }),
    ...(cellar && { cellar }),
    ...(patrons && { patrons }),
  }))
}
