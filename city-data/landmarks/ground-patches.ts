import { readFile, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { HeightGrid } from '../geography/height-grid.ts'

interface Patch {
  x: number
  z: number
  step: number
  heights: number[][]
}

const FILE = join(import.meta.dirname, '../../modeling/sites/grounds.json')
/** Models built for a ground that is this much higher or lower have to be built again. */
const NOTICEABLE = 0.1

/** Gives the models the ground they stand on. Returns the landmarks whose ground has changed. */
export async function saveGroundPatches(terrain: HeightGrid): Promise<string[]> {
  const patches: Record<string, Patch> = JSON.parse(await readFile(FILE, 'utf8'))
  const changed: string[] = []
  for (const [landmark, patch] of Object.entries(patches)) {
    const heights = patch.heights.map((row, r) => row.map((_, c) => roundTo(terrain.at({ x: patch.x + c * patch.step, z: patch.z + r * patch.step }))))
    if (heights.some((row, r) => row.some((height, c) => Math.abs(height - patch.heights[r][c]) > NOTICEABLE))) changed.push(landmark)
    patch.heights = heights
  }
  if (changed.length > 0) await writeFile(FILE, `{\n${Object.entries(patches).map(([landmark, patch]) => ` ${JSON.stringify(landmark)}: ${JSON.stringify(patch)}`).join(',\n')}\n}\n`)
  return changed
}

function roundTo(height: number): number {
  return Math.round(height * 100) / 100
}
