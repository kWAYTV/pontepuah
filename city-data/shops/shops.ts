import { isInsideArea } from '../../city-format/area.ts'
import type { Trade } from '../../city-format/city.ts'
import { area } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { DescribedFacade } from '../facades/described-facades.ts'
import type { Business } from '../sources/businesses.ts'
import type { MapElement, Tags } from '../sources/openstreetmap.ts'
import type { Building } from '../buildings/buildings.ts'
import { nameOf, positionOf } from './places.ts'
import { tradeOfBusiness, tradeOfTags } from './shop-trades.ts'

export interface Shop extends Point {
  name: string
  trade: Trade
  address?: string
  /** The building it is in, when its address says so. */
  home?: string
  /** How many metres of wall it takes to each side, when it is more than one window. */
  reach?: number
  background?: string
  letters?: string
}

/** The same shop is rarely farther apart than this in two lists. */
const SAME_SHOP = 90
/** Businesses without a known address are all piled on the same point. */
const LARGEST_PILE = 5
const LONGEST_NAME = 32
/** Shorter names are too alike for a few letters to be a misspelling. */
const LONG_NAME = 8
const MISSPELT_LETTERS = 2
const NOT_IN_NAMES = /\b(pontevedra|poio|galicia|tienda|restaurante|bar|cafeteria|cafe|supermercado|s\s?l|s\s?a)\b/g

/** Shops, bars and hotels from the map first, then the ones only the list of businesses knows. */
export function readShops(elements: MapElement[], businesses: Business[], described: Record<string, DescribedFacade>, buildings: Building[]): Shop[] {
  const shops: Shop[] = []
  const add = (shop: Shop) => {
    if (!isInsideArea(shop.x, shop.z)) return
    const known = shops.find((other) => isSame(other, shop))
    if (known) known.address ??= shop.address
    else shops.push(shop)
  }
  for (const element of elements) {
    const trade = element.tags && tradeOfTags(element.tags)
    const name = trade && nameOf(element.tags!)
    const position = name && positionOf(element)
    if (trade && name && position) add({ name, trade, address: addressOf(element.tags!), ...position })
  }
  const piles = Map.groupBy(businesses, ({ x, z }) => `${x.toFixed(1)},${z.toFixed(1)}`)
  for (const { name, category, address, x, z } of businesses) {
    const trade = tradeOfBusiness(category)
    if (!trade || piles.get(`${x.toFixed(1)},${z.toFixed(1)}`)!.length > LARGEST_PILE) continue
    add({ name: trade === 'pharmacy' ? 'Farmacia' : shortName(name), trade, address, x, z })
  }
  addSigns(shops, described, buildings)
  return shops
}

function addressOf(tags: Tags): string | undefined {
  const [street, number] = [tags['addr:street'] ?? tags['addr:place'], tags['addr:housenumber']]
  return street && number ? `${street} ${number}` : undefined
}

/** Signs read in the photos give known shops their colors, and add the ones nobody has listed. */
function addSigns(shops: Shop[], described: Record<string, DescribedFacade>, buildings: Building[]) {
  const largest = new Map<string, Building>()
  for (const building of buildings) {
    const known = largest.get(building.reference)
    if (!known || area(building.rings[0]) > area(known.rings[0])) largest.set(building.reference, building)
  }
  for (const [reference, { signs }] of Object.entries(described)) {
    const home = largest.get(reference)
    if (!home) continue
    for (const { text, background, letters } of signs) {
      const shop: Shop = { name: text, trade: 'other', ...home.center }
      const known = shops.find((other) => isSame(other, shop))
      if (known) Object.assign(known, { background, letters })
      else shops.push({ ...shop, background, letters })
    }
  }
}

/** Lists add the town or a slogan after the name. */
function shortName(name: string): string {
  const [first] = name.split(/\s+[-|–·•]\s+|,|\(/)
  const text = (first.length > 2 ? first : name).replace(/\s+pontevedra$/i, '').trim()
  return text.length > LONGEST_NAME ? `${text.slice(0, text.lastIndexOf(' ', LONGEST_NAME))}` : text
}

function isSame(a: Shop, b: Shop): boolean {
  const distance = Math.hypot(a.x - b.x, a.z - b.z)
  if (distance > SAME_SHOP) return false
  const [first, second] = [plain(a.name), plain(b.name)]
  if (first === second) return a.trade !== 'pharmacy' || distance < 35
  const shortest = Math.min(first.length, second.length)
  if (shortest > 3 && (first.includes(second) || second.includes(first))) return true
  return shortest >= LONG_NAME && lettersApart(first, second) <= MISSPELT_LETTERS
}

/** How many letters must be added, removed or changed to turn one name into the other. */
function lettersApart(a: string, b: string): number {
  let row = Array.from({ length: b.length + 1 }, (_, i) => i)
  for (let i = 1; i <= a.length; i++) {
    const next = [i]
    for (let k = 1; k <= b.length; k++) next.push(Math.min(row[k] + 1, next[k - 1] + 1, row[k - 1] + (a[i - 1] === b[k - 1] ? 0 : 1)))
    row = next
  }
  return row[b.length]
}

function plain(name: string): string {
  const letters = name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ')
  return letters.replace(NOT_IN_NAMES, '').replaceAll(' ', '') || letters.replaceAll(' ', '')
}
