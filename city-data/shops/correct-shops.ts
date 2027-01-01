import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { Trade } from '../../city-format/city.ts'
import { fromUtm } from '../geography/projection.ts'
import type { Shop } from './shops.ts'

/** What the lists get wrong, with the page that says so. Without `listed` it is a shop they don't have. */
interface Correction {
  listed?: string
  name?: string
  trade?: Trade
  utm?: [easting: number, northing: number]
  closed?: true
  source: string
}

export async function correctShops(shops: Shop[]): Promise<Shop[]> {
  const corrections: Correction[] = JSON.parse(await readFile(join(import.meta.dirname, 'corrections.json'), 'utf8'))
  const known = shops.flatMap((shop) => {
    const correction = corrections.find(({ listed }) => listed && shop.name.startsWith(listed))
    if (correction?.closed) return []
    return correction ? [{ ...shop, ...changesOf(correction) }] : [shop]
  })
  const added = corrections.flatMap(({ listed, name, trade, utm }) => (!listed && name && trade && utm ? [{ name, trade, ...fromUtm(...utm) }] : []))
  return [...known, ...added]
}

function changesOf({ name, trade, utm }: Correction): Partial<Shop> {
  return { ...(name && { name }), ...(trade && { trade }), ...(utm && fromUtm(...utm)) }
}
