import { expect, test } from 'vitest'
import type { Door } from '../sources/doors.ts'
import { homeOfAddress } from './home-of-address.ts'

const doors: Door[] = [
  { street: 'RU LICENCº F PAULA COUSIÑO', number: 12, reference: 'cousino-12', x: 0, z: 0 },
  { street: 'PZ CURROS ENRIQUEZ (DE)', number: 12, reference: 'curros-12', x: 5, z: 0 },
  { street: 'RU REAL', number: 29, reference: 'real-29', x: 500, z: 0 },
]

test('finds the door although the lists write the street in another way', () => {
  expect(homeOfAddress('Rúa Licenciado Francisco de Paula Cousiño, 12, 36002 Pontevedra', { x: 20, z: 0 }, doors)?.reference).toBe('cousino-12')
  expect(homeOfAddress('Praza de Curros Enríquez 12', { x: 20, z: 0 }, doors)?.reference).toBe('curros-12')
})

test('leaves out numbers far from where the shop is listed', () => {
  expect(homeOfAddress('Rúa Real 29', { x: 0, z: 0 }, doors)).toBeUndefined()
})

test('needs a street number', () => {
  expect(homeOfAddress('Praza de Curros Enríquez, 36002', { x: 0, z: 0 }, doors)).toBeUndefined()
})
