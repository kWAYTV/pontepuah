import { DataTexture, LinearFilter, LinearMipmapLinearFilter, RepeatWrapping } from 'three'
import { seededRandom } from './random.ts'

const SIZE = 128
const OCTAVES = [8, 32, 128]

let shared: DataTexture | undefined

/** One small repeating texture that gives every surface its grain: coarse, medium and fine in r, g and b. */
export function noiseTexture(): DataTexture {
  if (shared) return shared
  const pixels = new Uint8Array(SIZE * SIZE * 4).fill(255)
  OCTAVES.forEach((cells, channel) => {
    for (let i = 0; i < SIZE * SIZE; i++) {
      pixels[i * 4 + channel] = valueNoise((i % SIZE) / SIZE, Math.floor(i / SIZE) / SIZE, cells) * 255
    }
  })
  shared = new DataTexture(pixels, SIZE, SIZE)
  shared.wrapS = shared.wrapT = RepeatWrapping
  shared.magFilter = LinearFilter
  shared.minFilter = LinearMipmapLinearFilter
  shared.generateMipmaps = true
  shared.needsUpdate = true
  return shared
}

function valueNoise(u: number, v: number, cells: number): number {
  const x = u * cells
  const y = v * cells
  const [column, row] = [Math.floor(x), Math.floor(y)]
  const at = (c: number, r: number) => seededRandom(c % cells, (r % cells) + cells * 7)
  const [tx, ty] = [smooth(x - column), smooth(y - row)]
  const top = at(column, row) + (at(column + 1, row) - at(column, row)) * tx
  const bottom = at(column, row + 1) + (at(column + 1, row + 1) - at(column, row + 1)) * tx
  return top + (bottom - top) * ty
}

function smooth(t: number): number {
  return t * t * (3 - 2 * t)
}
