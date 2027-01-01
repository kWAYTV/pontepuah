import { expect, test } from 'vitest'
import { HeightGrid } from '../geography/height-grid.ts'
import { levelBridges } from './bridges.ts'
import type { Street } from '../streets/streets.ts'

/** A river 80 m wide between two banks 2 m high. */
const terrain = new HeightGrid(({ x }) => (Math.abs(x) < 40 ? -2 : 2))
const xs = (from: number, to: number) => Array.from({ length: 11 }, (_, i) => ({ x: from + ((to - from) * i) / 10, z: 0 }))
const street = (from: number, to: number, bridge: boolean, points: Street['points']): Street => ({
  from,
  to,
  bridge,
  points,
  kind: 'residential',
  width: 5,
  name: '',
  oneway: false, isRoundabout: false,
  isWidthGuessed: true,
  surface: 'asphalt',
  sidewalkTags: {},
  nodes: [],
})

test('a bridge in two halves starts on the banks and rises over the water without a step', () => {
  const halves = [street(1, 2, true, xs(-60, 0)), street(2, 3, true, xs(0, 60))]
  const decks = levelBridges([street(0, 1, false, xs(-90, -60)), ...halves, street(3, 4, false, xs(60, 90))], terrain, new Map([[1, 2], [3, 2]]))
  const deck = halves.flatMap((half) => decks.get(half)!)
  expect(deck[0]).toBeCloseTo(2, 1)
  expect(deck.at(-1)).toBeCloseTo(2, 1)
  expect(deck[10]).toBeCloseTo(3.4, 1)
  deck.slice(1).forEach((height, i) => expect(Math.abs(height - deck[i])).toBeLessThan(0.6))
})
