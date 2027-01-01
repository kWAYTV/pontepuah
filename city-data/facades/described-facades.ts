import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { FacadeRecord } from '../../city-format/city.ts'

/** What someone saw in the facade photo of a building. The photo itself is never kept. */
export interface DescribedFacade extends FacadeRecord {
  wall: string
  signs: { text: string; background: string; letters: string }[]
}

const FILE = join(import.meta.dirname, 'described.json')

export async function readDescribedFacades(): Promise<Record<string, DescribedFacade>> {
  return JSON.parse(await readFile(FILE, 'utf8'))
}
