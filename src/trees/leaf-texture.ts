import { CanvasTexture, SRGBColorSpace } from 'three'
import { seededRandom } from '../geometry/random.ts'

const SIZE = 256
const LEAVES = 150
/** Share of the picture, in the corner, that is solid. Trunks use it. */
export const SOLID = 0.06

/** One spray of leaves. The color comes from the tree, so here they are only lighter or darker. */
export function leafTexture(): CanvasTexture {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = SIZE
  const context = canvas.getContext('2d')!
  for (let i = 0; i < LEAVES; i++) {
    const angle = seededRandom(i, 1) * Math.PI * 2
    const reach = Math.sqrt(seededRandom(i, 2)) * SIZE * 0.4
    const light = Math.round(130 + (i / LEAVES) * 90 + seededRandom(i, 3) * 35)
    context.save()
    context.translate(SIZE / 2 + Math.cos(angle) * reach, SIZE / 2 + Math.sin(angle) * reach)
    context.rotate(angle + (seededRandom(i, 4) - 0.5) * 2)
    context.fillStyle = `rgb(${light}, ${light}, ${Math.round(light * 0.92)})`
    context.beginPath()
    context.ellipse(0, 0, 15 + seededRandom(i, 5) * 6, 6 + seededRandom(i, 6) * 3, 0, 0, Math.PI * 2)
    context.fill()
    context.restore()
  }
  context.fillStyle = 'white'
  context.fillRect(0, 0, SIZE * SOLID, SIZE * SOLID)
  const texture = new CanvasTexture(canvas)
  texture.colorSpace = SRGBColorSpace
  texture.flipY = false
  return texture
}
