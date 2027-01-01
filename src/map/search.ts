import type { Place } from '../places/place.ts'
import type { Street } from '../streets/street.ts'
import { positionAt } from '../streets/walk-along.ts'
import { mistakesIn } from './resemblance.ts'

export interface SearchResult {
  name: string
  x: number
  z: number
}

const MOST_RESULTS = 8
/** Squares are both a street and a place. */
const SAME_PLACE = 200

/** Finds streets and places by name, with or without accents. */
export class Search {
  private readonly entries: (SearchResult & { key: string })[]

  constructor(streets: Street[], places: Place[]) {
    const longest = new Map<string, Street>()
    for (const street of streets) {
      if (street.name && street.length > (longest.get(street.name)?.length ?? 0)) longest.set(street.name, street)
    }
    const middles = [...longest.values()].map(({ name, path, length }) => ({ name, ...positionAt(path, length / 2) }))
    const byName = new Map<string, (SearchResult & { key: string })[]>()
    for (const { name, x, z } of [...places, ...middles]) {
      const key = plain(name)
      const known = byName.get(key) ?? []
      if (known.every((other) => Math.hypot(other.x - x, other.z - z) > SAME_PLACE)) byName.set(key, [...known, { name, x, z, key }])
    }
    this.entries = [...byName.values()].flat()
  }

  find(query: string): SearchResult[] {
    const words = plain(query).split(/\s+/).filter(Boolean)
    if (words.length === 0) return []
    const isExact = ({ key }: { key: string }) => words.every((word) => key.includes(word))
    const exact = this.entries
      .filter(isExact)
      .sort((a, b) => rank(a.key, words[0]) - rank(b.key, words[0]) || a.key.length - b.key.length)
      .slice(0, MOST_RESULTS)
    if (exact.length === MOST_RESULTS) return exact
    const similar = this.entries
      .filter((entry) => !isExact(entry))
      .map((entry) => ({ entry, mistakes: mistakesIn(entry.key, words) ?? Infinity }))
      .filter(({ mistakes }) => mistakes < Infinity)
      .sort((a, b) => a.mistakes - b.mistakes || a.entry.key.length - b.entry.key.length)
      .map(({ entry }) => entry)
    return [...exact, ...similar].slice(0, MOST_RESULTS)
  }
}

function rank(key: string, word: string): number {
  if (key.startsWith(word)) return 0
  return key.includes(` ${word}`) ? 1 : 2
}

function plain(name: string): string {
  return name.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase()
}
