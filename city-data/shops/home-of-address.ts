import type { Point } from '../geography/projection.ts'
import type { Door } from '../sources/doors.ts'

/** Some streets were renumbered, so a number far from where the shop is listed is an old one. */
const FARTHEST = 60
const NOT_A_NAME = new Set(
  'r ru rua c cl calle av avda avenida pz pza praza plaza tr travesia po paseo cm camino estrada ctra lg lugar da do de das dos del la las el los a o as os y e dona don doutor doctor bajo baixo local pontevedra galicia espana'.split(' '),
)

/** The street number a shop gives as its address, if the Cadastre has it near where the shop is listed. */
export function homeOfAddress(address: string, listed: Point, doors: Door[]): Door | undefined {
  const number = Number(address.match(/(?<!\d)\d{1,3}(?!\d)/)?.[0])
  if (!number) return undefined
  const street = wordsOf(address)
  const distance = (door: Door) => Math.hypot(door.x - listed.x, door.z - listed.z)
  return doors
    .filter((door) => door.number === number && distance(door) < FARTHEST && isSameStreet(wordsOf(door.street), street))
    .sort((a, b) => distance(a) - distance(b))[0]
}

/** Lists shorten names and leave out titles, in Galician or in Spanish. */
function isSameStreet(a: string[], b: string[]): boolean {
  const shared = a.filter((word) => b.includes(word)).length
  return shared > 0 && shared >= Math.min(a.length, b.length) * 0.5
}

function wordsOf(street: string): string[] {
  const words = street.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().match(/[a-z]+/g) ?? []
  return words.filter((word) => word.length > 1 && !NOT_A_NAME.has(word))
}
