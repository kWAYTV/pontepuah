import { expect, test } from 'vitest'
import type { Place } from '../places/place.ts'
import { Search } from './search.ts'

const place = (name: string): Place => ({ name, kind: 'square', x: 0, z: 0 })
const search = new Search([], ['Praza da Ferraría', 'Praza da Leña', 'Café Ferro', 'Real Basílica de Santa María a Maior', 'Mercería Sole', 'Praza da Leña'].map(place))

test('ignores accents and capitals', () => {
  expect(search.find('ferraria').map(({ name }) => name)).toEqual(['Praza da Ferraría'])
  expect(search.find('LENA praza').map(({ name }) => name)).toEqual(['Praza da Leña'])
})

test('understands Spanish names and small mistakes', () => {
  for (const query of ['ferreria', 'plaza de la herrería']) expect(search.find(query)[0].name).toBe('Praza da Ferraría')
  expect(search.find('iglesia santa maria').map(({ name }) => name)).toEqual(['Real Basílica de Santa María a Maior'])
  expect(search.find('zapateria')).toEqual([])
})

test('finds nothing for an empty search', () => {
  expect(search.find('  ')).toEqual([])
})
