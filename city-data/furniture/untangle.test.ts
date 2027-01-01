import { expect, test } from 'vitest'
import { untangle } from './untangle.ts'

const ravachol = { id: 'ravachol', x: 0, z: 0, heading: 0, radius: 0.9, height: 2.85, above: 0 }

test('nothing stands in a monument, and terraces leave it in view', () => {
  const at = (kind: 'parasol' | 'cafe-table' | 'bench', x: number) => ({ kind, x, z: 0, heading: 0 })
  const pieces = [at('parasol', 2), at('cafe-table', 3), at('bench', 0.5), at('bench', 2), at('parasol', 6)]
  expect(untangle([], pieces, [], [ravachol]).furniture).toEqual([at('bench', 2), at('parasol', 6)])
})
