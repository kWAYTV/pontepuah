import { pick } from '../geometry/random.ts'
import type { PersonModel } from './people-file.ts'

export interface Outfit {
  /** Index of the model. */
  person: number
  /** Color of the top and of what covers the legs, each followed by how light the cloth is. 0 keeps the original. */
  dye: [top: number, topTone: number, legs: number, legsTone: number]
}

const TOPS = [0xd8d5cc, 0x26262a, 0x8b8e94, 0x2b3651, 0x5c6849, 0x8a3234, 0x8fa6c2, 0xc9b58f, 0x31463a, 0x8f7253, 0xb0745c, 0x7a2630]
const LEGS = [0x2a2c33, 0x34435c, 0x51473d, 0x7c7160, 0x3c3c3e, 0x5f7088, 0x9b8c6f]
const KEEPS_COLORS = 0.3
/** There is little to see of the folds of darker clothes once they are dyed. */
const DARKEST = 0.045
/** The color of Pontevedra CF. */
const GARNET = 0x8c1530

export function randomOutfit(people: PersonModel[]): Outfit {
  const person = Math.floor(Math.random() * people.length)
  return Math.random() < KEEPS_COLORS ? { person, dye: [0, 0, 0, 0] } : dress(people, person, pick(TOPS), pick(LEGS))
}

export function playerOutfit(people: PersonModel[]): Outfit {
  const person = Math.max(people.findIndex(({ sex, tone }) => sex === 0 && tone[0] > 0.3), 0)
  return dress(people, person, GARNET, LEGS[0])
}

function dress(people: PersonModel[], person: number, top: number, legs: number): Outfit {
  const [topTone, legsTone] = people[person].tone.map((tone) => (tone > DARKEST ? tone : 0))
  return { person, dye: [top, topTone, legs, legsTone] }
}
