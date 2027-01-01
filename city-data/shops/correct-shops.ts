import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import type { Trade } from '../../city-format/city.ts'
import { fromUtm } from '../geography/projection.ts'
import type { Shop } from './shops.ts'

/** What the lists get wrong, with the page that says so. Without `listed` it is a shop they don't have. */
interface Correction {
  listed?: string
  /** Part of the address in the lists, for names with more than one shop. */
  listedIn?: string
  name?: string
  trade?: Trade
  address?: string
  utm?: [easting: number, northing: number]
  reach?: number
  closed?: true
  source: string
}

export async function correctShops(shops: Shop[]): Promise<Shop[]> {
  const corrections: Correction[] = JSON.parse(await readFile(join(import.meta.dirname, 'corrections.json'), 'utf8'))
  const known = shops.flatMap((shop) => {
    const correction = corrections.find(({ listed, listedIn = '' }) => listed && shop.name.startsWith(listed) && (shop.address ?? '').includes(listedIn))
    if (correction?.closed) return []
    return correction ? [{ ...shop, ...changesOf(correction) }] : [shop]
  })
  const added = corrections.flatMap(({ listed, name, trade, utm }) => (!listed && name && trade && utm ? [{ name, trade, ...fromUtm(...utm) }] : []))
  return [...known, ...added]
}

/** An exact place says more than the address in the lists. */
function changesOf({ name, trade, address, utm, reach }: Correction): Partial<Shop> {
  return { ...(name && { name }), ...(trade && { trade }), ...(address && { address }), ...(reach && { reach }), ...(utm && { address: undefined, ...fromUtm(...utm) }) }
}
